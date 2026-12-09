"""A4. 블로그 — keep.md A4 의 한 줄이 테스트 하나다."""
import datetime

from django.contrib.auth.models import AnonymousUser
from django.test import RequestFactory

from bakerydemo.base.models import People
from bakerydemo.blog.models import BlogIndexPage, BlogPage, BlogPeopleRelationship

from .support import (
    HOST, BakeryTestCase, add_child, breadcrumb_of, links_of, menu_of, original_bug, page_by_slug, page_title, screen,
    soup_of, text_of,
)

UTC = datetime.timezone.utc


def _dt(month, day):
    return datetime.datetime(2019, month, day, tzinfo=UTC)


def _main(response):
    return soup_of(response).find('main')


def _cards(response):
    """글 카드: 링크 주소와 카드에 보이는 글(제목 · 소개 · 발행일 · 저자)."""
    return [{'href': href, 'text': text} for text, href in links_of(_main(response)) if '/tags/' not in href]


def _tag_links(response):
    return [[text, href] for text, href in links_of(_main(response)) if '/tags/' in href]


class BlogTests(BakeryTestCase):
    expected_file = 'a4_blog'

    @classmethod
    def add_data(cls):
        olivia = People.objects.get(first_name='Olivia')
        # 날짜가 없는 글, 소개가 15단어보다 짧다
        undated = add_child('blog', BlogPage(
            title='Undated post', slug='undated-post', introduction='Short intro here.', first_published_at=_dt(5, 1)))
        BlogPeopleRelationship.objects.create(page=undated, people=olivia)
        # 저자가 없는 글
        add_child('blog', BlogPage(
            title='Authorless post', slug='authorless-post', introduction='No author here.',
            date_published=datetime.date(2019, 1, 5), first_published_at=_dt(5, 2)))
        # 비공개 글: 가장 최근 날짜 + 태그. 보였다면 목록 맨 앞과 태그 화면에 나왔을 것이다.
        draft = add_child('blog', BlogPage(
            title='Draft post', slug='draft-post', live=False, introduction='Draft intro.',
            date_published=datetime.date(2019, 12, 31), first_published_at=_dt(5, 3)))
        draft.tags.add('pineapple', 'yeast')
        draft.save()
        # 글이 없는 블로그 목록
        add_child('home', BlogIndexPage(title='Empty blog', slug='empty-blog', introduction='No posts here'))

    # --- A4-01
    def test_A4_01_list_is_newest_published_first(self):
        response = self.client.get('/blog/')
        self.check('A4-01', {'hrefs': [c['href'] for c in _cards(response)]})

    # --- A4-02
    def test_A4_02_card_title_intro_date_and_authors(self):
        response = self.client.get('/blog/')
        self.check('A4-02', {'cards': _cards(response), 'images': screen(response)['images']})

    # --- A4-03
    def test_A4_03_tag_cloud_above_the_list(self):
        self.check('A4-03', {
            'blog': _tag_links(self.client.get('/blog/')),
            'empty_blog': _tag_links(self.client.get('/empty-blog/')),
        })

    # --- A4-04
    @original_bug('태그 화면은 page 없이 그려져 머리 제목 · 태그 모음 · 브레드크럼이 비고, 글은 날짜순이 아니라 경로순으로 나온다(problem.md P1).')
    def test_A4_04_tag_shows_only_its_posts(self):
        observed = {}
        for slug in ('yeast', 'fermentation', 'grain', 'soda', 'dessert', 'baking', 'sandwich', 'fire'):
            response = self.client.get('/blog/tags/%s/' % slug)
            observed[slug] = [c['href'] for c in _cards(response)]
        response = self.client.get('/blog/tags/yeast/')
        observed['yeast_screen'] = {
            'title': page_title(response),
            'h1': [text_of(h) for h in _main(response).find_all('h1')],
            'tag_cloud': _tag_links(response),
            'breadcrumb': breadcrumb_of(response),
            'active_menu': [m['text'] for m in menu_of(response) if m['active']],
            'images': screen(response)['images'],
        }
        self.check('A4-04', observed)

    # --- A4-05
    def test_A4_05_unknown_tag_redirects_with_message(self):
        unknown = self.client.get('/blog/tags/no-such-tag/')
        followed = self.client.get('/blog/tags/no-such-tag/', follow=True)
        bare = self.client.get('/blog/tags/')
        bare_followed = self.client.get('/blog/tags/', follow=True)
        self.check('A4-05', {
            'unknown_tag': [unknown.status_code, unknown.get('Location')],
            'unknown_tag_message': [m for m in soup_text_list(followed)],
            'no_tag': [bare.status_code, bare.get('Location')],
            'no_tag_message': [m for m in soup_text_list(bare_followed)],
        })

    # --- A4-06
    def test_A4_06_viewing_all_posts_by_tag(self):
        observed = {}
        for slug in ('yeast', 'pineapple', 'dessert'):
            main = _main(self.client.get('/blog/tags/%s/' % slug))
            observed[slug] = [text_of(p) for p in main.find_all('p') if text_of(p).startswith('Viewing')]
        observed['plain_list'] = [text_of(p) for p in _main(self.client.get('/blog/')).find_all('p') if text_of(p).startswith('Viewing')]
        self.check('A4-06', observed)

    # --- A4-07
    def test_A4_07_empty_message_when_no_posts(self):
        self.check('A4-07', {
            'empty_blog': screen(self.client.get('/empty-blog/'))['text'],
            'tag_without_posts': screen(self.client.get('/blog/tags/pineapple/'))['text'],
            'tag_in_empty_blog': screen(self.client.get('/empty-blog/tags/yeast/'))['text'],
            'blog_with_posts_has_message': 'Oh, snap' in screen(self.client.get('/blog/'))['text'],
        })

    # --- A4-08
    def test_A4_08_detail(self):
        observed = {}
        for slug in ('wild-yeast', 'joy-baking-soda', 'sliced-bread', 'undated-post', 'authorless-post'):
            response = self.client.get('/blog/%s/' % slug)
            observed[slug] = screen(response)
        self.check('A4-08', observed)

    # --- A4-09
    def test_A4_09_tagged_with_buttons(self):
        observed = {}
        for slug in ('wild-yeast', 'joy-baking-soda', 'desserts-benefits', 'undated-post'):
            response = self.client.get('/blog/%s/' % slug)
            observed[slug] = {'tags': _tag_links(response), 'tagged_with_label': 'Tagged with' in screen(response)['text']}
        # 태그 주소는 맨 끝 슬래시가 없다. 그대로 열면 어떻게 되는지도 본다.
        link = self.client.get('/blog/tags/yeast')
        observed['link_as_written'] = [link.status_code, link.get('Location'), [c['href'] for c in _cards(link)]]
        self.check('A4-09', observed)

    # --- A4-10
    def test_A4_10_serve_preview(self):
        index = BlogIndexPage.objects.get(slug='blog')
        request = RequestFactory().get('/blog/', HTTP_HOST=HOST)
        request.user = AnonymousUser()
        response = index.serve_preview(request, 'default')
        response.render()
        normal = self.client.get('/blog/')
        self.check('A4-10', {
            'preview': {'status': response.status_code, 'hrefs': [c['href'] for c in _cards(response)]},
            'same_cards_as_normal_view': _cards(response) == _cards(normal),
        })


def soup_text_list(response):
    from .support import messages_of
    return messages_of(response)
