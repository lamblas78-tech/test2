"""A3. 빵 — keep.md A3 의 한 줄이 테스트 하나다."""
import datetime

from bakerydemo.breads.models import BreadIngredient, BreadPage, BreadsIndexPage, BreadType, Country

from .support import (
    BakeryTestCase, add_child, block_sequence, original_bug, page_by_slug, pagination_of, screen, soup_of, stream,
    text_of,
)

UTC = datetime.timezone.utc


def _dt(month, day):
    return datetime.datetime(2019, month, day, tzinfo=UTC)


def _cards(response):
    """목록의 카드마다 제목과 보조 줄(원산지 · 종류)."""
    main = soup_of(response).find('main')
    cards = []
    for a in main.find_all('a'):
        h2 = a.find('h2')
        if h2 is None:
            continue
        cards.append({
            'title': text_of(h2),
            'href': a.get('href'),
            'meta': [text_of(li) for li in a.find_all('li')],
        })
    return cards


class BreadTests(BakeryTestCase):
    expected_file = 'a3_breads'

    @classmethod
    def add_data(cls):
        italy = Country.objects.create(title='Italy')
        france = Country.objects.get(title='France')
        yeast_bread = BreadType.objects.get(title='Yeast bread')
        ingredients = list(BreadIngredient.objects.order_by('id')[:2])

        # 예제 데이터의 빵은 11개라 12개씩 쪽 나눔이 드러나지 않는다. 3개를 더해 14개(12 + 2)로 만든다.
        ciabatta = add_child('breads', BreadPage(
            title='Ciabatta', slug='ciabatta', introduction='Crusty Italian loaf.', origin=italy, bread_type=yeast_bread,
            first_published_at=_dt(3, 3),
            body=stream(('paragraph_block', '<p>Ciabatta body text.</p>')),
        ))
        ciabatta.ingredients.set(ingredients)
        ciabatta.save()
        # 원산지와 종류가 모두 없는 빵 / 원산지만 있는 빵
        add_child('breads', BreadPage(title='Focaccia', slug='focaccia', first_published_at=_dt(3, 2)))
        add_child('breads', BreadPage(title='Brioche', slug='brioche', origin=france, first_published_at=_dt(3, 1)))
        # 비공개 빵 (가장 최근이라 보였다면 맨 앞에 왔을 것이다)
        add_child('breads', BreadPage(title='Draft loaf', slug='draft-loaf', live=False, first_published_at=_dt(4, 1)))

        # 빵이 2개 / 1개 / 0개인 목록 페이지 (쪽 번호가 나오는 조건을 본다)
        home = page_by_slug('home')
        for slug, count in (('pair-breads', 2), ('solo-breads', 1), ('empty-breads', 0)):
            index = add_child(home, BreadsIndexPage(title=slug.replace('-', ' ').title(), slug=slug, introduction='Test index'))
            for n in range(count):
                add_child(index, BreadPage(title='%s item %d' % (slug, n + 1), slug='item-%d' % (n + 1), first_published_at=_dt(2, n + 1)))

    # --- A3-01
    def test_A3_01_list_is_newest_first_and_12_per_page(self):
        page1 = self.client.get('/breads/')
        page2 = self.client.get('/breads/', {'page': 2})
        self.check('A3-01', {
            'page1': {'count': len(_cards(page1)), 'hrefs': [c['href'] for c in _cards(page1)], 'images': screen(page1)['images']},
            'page2': {'count': len(_cards(page2)), 'hrefs': [c['href'] for c in _cards(page2)], 'images': screen(page2)['images']},
        })

    # --- A3-02
    def test_A3_02_invalid_page_numbers(self):
        observed = {}
        for value in ['abc', '', '0', '-1', '2.5', '99', '2', '1']:
            response = self.client.get('/breads/', {'page': value})
            observed[repr(value)] = {
                'status': response.status_code,
                'hrefs': [c['href'] for c in _cards(response)],
                'pagination': (pagination_of(response) or {}).get('items'),
            }
        self.check('A3-02', observed)

    # --- A3-03
    def test_A3_03_cards_show_origin_and_type_only_when_present(self):
        observed = {}
        for page in (1, 2):
            observed['page%d' % page] = _cards(self.client.get('/breads/', {'page': page}))
        self.check('A3-03', observed)

    # --- A3-04
    @original_bug('쪽 번호는 「2쪽 이상」이 아니라 「빵이 2개를 넘을 때」(paginator.count > 1) 나온다. 빵 11개(1쪽)인 목록에도 번호가 나온다. keep.md 의 설명과 다르지만 지금 동작이 기준이다. 번호 링크는 ?page=&page=N 모양이다(problem.md P3).')
    def test_A3_04_pagination_numbers(self):
        observed = {}
        for url in ('/breads/', '/breads/?page=2', '/pair-breads/', '/solo-breads/', '/empty-breads/'):
            observed[url] = pagination_of(self.client.get(url))
        self.check('A3-04', observed)

    # --- A3-05
    def test_A3_05_detail(self):
        observed = {}
        for slug in ('ciabatta', 'anadama-bread', 'focaccia', 'brioche'):
            response = self.client.get('/breads/%s/' % slug)
            main = soup_of(response).find('main')
            observed[slug] = {
                'status': response.status_code,
                'text': text_of(main),
                'images': screen(response)['images'],
                'headings': [text_of(h) for h in main.find_all(['h1', 'h4'])],
                'list_items': [text_of(li) for li in main.find_all('li')],
                'blocks': block_sequence(main),
            }
        self.check('A3-05', observed)

    # --- A3-06
    def test_A3_06_draft_bread_is_hidden(self):
        listing = self.client.get('/breads/')
        listing2 = self.client.get('/breads/', {'page': 2})
        detail = self.client.get('/breads/draft-loaf/')
        self.check('A3-06', {
            'in_list': 'Draft loaf' in text_of(soup_of(listing).find('main')) + text_of(soup_of(listing2).find('main')),
            'detail_status': detail.status_code,
            'list_total': len(_cards(listing)) + len(_cards(listing2)),
        })
