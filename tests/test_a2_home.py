"""A2. 홈(/) — keep.md A2 의 한 줄이 테스트 하나다."""
import datetime

from bakerydemo.base.models import HomePage
from bakerydemo.blog.models import BlogPage

from .support import BakeryTestCase, add_child, block_sequence, images_of, links_of, screen, soup_of, text_of

UTC = datetime.timezone.utc


def _main(response):
    return soup_of(response).find('main')


class HomeTests(BakeryTestCase):
    expected_file = 'a2_home'

    @classmethod
    def add_data(cls):
        # 세 번째 추천 섹션은 최대 6개만 보인다. 예제 데이터의 블로그 글은 정확히 6개라 7번째 글을 더해 잘림이 드러나게 한다.
        add_child('blog', BlogPage(
            title='Seventh post', slug='seventh-post', introduction='Seventh intro',
            first_published_at=datetime.datetime(2019, 4, 1, tzinfo=UTC), date_published=datetime.date(2019, 4, 1),
        ))

    # --- A2-01
    def test_A2_01_hero_image_title_and_text(self):
        main = _main(self.client.get('/'))
        self.check('A2-01', {
            'title': text_of(main.find('h1')),
            'hero_text': text_of(main.find('p')),
            'first_image': images_of(main)[0],
        })

    # --- A2-02
    def test_A2_02_cta_is_link_only_when_a_page_is_chosen(self):
        home = HomePage.objects.get()
        cta = home.hero_cta

        def observe():
            main = _main(self.client.get('/'))
            return {
                'cta_links': [link for link in links_of(main) if link[0] == cta],
                'cta_text_shown': cta in text_of(main),
            }

        with_link = observe()
        home.hero_cta_link = None
        home.save()
        self.check('A2-02', {'with_link': with_link, 'without_link': observe()})

    # --- A2-03
    def test_A2_03_promo(self):
        def observe():
            main = _main(self.client.get('/'))
            h3 = main.find('h3')
            return {
                'first_h3': text_of(h3),
                'text': text_of(main)[:400],
                'em_texts': [text_of(em) for em in main.find_all('em')],
                'images_first': images_of(main)[:2],
            }

        home = HomePage.objects.get()
        default = observe()
        # promo_text 는 |safe 로 그대로 나온다(problem.md P6)
        home.promo_text = '<p>Promo with <em>emphasis</em></p>'
        home.save()
        safe_html = observe()
        home.promo_image = None
        home.promo_title = ''
        home.promo_text = ''
        home.save()
        cleared = observe()
        self.check('A2-03', {'default': default, 'safe_html': safe_html, 'all_blank': cleared})

    # --- A2-04
    def test_A2_04_featured_sections_show_up_to_4_3_and_6_children(self):
        response = self.client.get('/')
        main = _main(response)
        links = links_of(main)
        counts = {
            'breads': len({href for _, href in links if href.startswith('/breads/') and href != '/breads/'}),
            'locations': len({href for _, href in links if href.startswith('/locations/')}),
            'blog': len({href for _, href in links if href.startswith('/blog/')}),
        }
        home = HomePage.objects.get()
        home.featured_section_2 = None
        home.save()
        without_second = _main(self.client.get('/'))
        self.check('A2-04', {
            'headings': [text_of(h) for h in main.find_all('h2')],
            'counts': counts,
            'links': links,
            'images': images_of(main),
            'headings_without_second_section': [text_of(h) for h in without_second.find_all('h2')],
        })

    # --- A2-05
    def test_A2_05_body_stream_field(self):
        main = _main(self.client.get('/'))
        with_body = block_sequence(main)
        home = HomePage.objects.get()
        home.body = '[]'
        home.save()
        without_body = block_sequence(_main(self.client.get('/')))
        self.check('A2-05', {'with_body': with_body, 'without_body': without_body, 'status': screen(self.client.get('/'))['status']})
