"""A1. 메뉴 · 공통 틀 — keep.md A1 의 한 줄이 테스트 하나다."""
from django.contrib.auth.models import AnonymousUser
from django.test import RequestFactory
from django.views.defaults import server_error

from bakerydemo.base.models import FooterText, StandardPage

from .support import (
    BakeryTestCase, add_child, breadcrumb_of, debug_urls, footer_of, header_of, login_admin, menu_of,
    messages_of, model, original_bug, page_by_slug, page_title, screen, soup_of, text_of,
)

SAMPLE_URLS = ['/', '/breads/', '/blog/', '/blog/wild-yeast/', '/blog/tags/yeast/', '/search/', '/nonexistent/']


class CommonScreenTests(BakeryTestCase):
    expected_file = 'a1_common'

    @classmethod
    def add_data(cls):
        home = page_by_slug('home')
        # 공개 + 메뉴 표시 / 공개 + 메뉴 숨김 / 비공개 + 메뉴 표시
        add_child(home, StandardPage(title='Plain page', slug='plain-page', live=True, show_in_menus=False))
        add_child(home, StandardPage(title='Hidden draft', slug='hidden-draft', live=False, show_in_menus=True))
        # 하위 메뉴: 메뉴에 노출된 하위 페이지가 있는 About
        about = page_by_slug('about')
        add_child(about, StandardPage(title='Team', slug='team', live=True, show_in_menus=True))
        add_child(about, StandardPage(title='Quiet child', slug='quiet-child', live=True, show_in_menus=False))
        # 하위 페이지가 있어도 메뉴에 노출된 것이 없으면 하위 메뉴가 없다 (비공개 + 메뉴 표시, 공개 + 메뉴 숨김)
        contact = page_by_slug('contact-us')
        add_child(contact, StandardPage(title='Draft sub', slug='draft-sub', live=False, show_in_menus=True))
        add_child(contact, StandardPage(title='Plain sub', slug='plain-sub', live=True, show_in_menus=False))
        # 푸터 문구는 첫 번째만 쓴다
        FooterText.objects.create(body='<p>Second footer text</p>')
        # 설명이 있는 페이지
        about_page = StandardPage.objects.get(slug='about')
        about_page.search_description = 'About page description'
        about_page.save()

    # --- A1-01
    @original_bug('돋보기 아이콘은 href="#"이고 JS가 없어 눌러도 제출되지 않는다. 검색은 입력 뒤 Enter 로만 제출된다(problem.md 2항).')
    def test_A1_01_logo_and_search_box(self):
        headers = {url: header_of(self.client.get(url)) for url in SAMPLE_URLS}
        self.check('A1-01', {
            'header': headers['/'],
            'identical_on': [url for url in SAMPLE_URLS if headers[url] == headers['/']],
        })

    # --- A1-02
    def test_A1_02_top_menu_reaches_every_screen(self):
        home_menu = [[m['text'], m['href']] for m in menu_of(self.client.get('/'))]
        same_on = []
        for url in SAMPLE_URLS:
            menu = [[m['text'], m['href']] for m in menu_of(self.client.get(url))]
            if menu == home_menu:
                same_on.append(url)
        reachable = {href: self.client.get(href).status_code for _, href in home_menu}
        self.check('A1-02', {'items': home_menu, 'same_on': same_on, 'reachable': reachable})

    # --- A1-03
    def test_A1_03_active_item(self):
        urls = ['/', '/breads/', '/breads/anadama-bread/', '/blog/wild-yeast/', '/blog/tags/yeast/',
                '/about/', '/about/team/', '/search/']
        observed = {url: [m['text'] for m in menu_of(self.client.get(url)) if m['active']] for url in urls}
        self.check('A1-03', observed)

    # --- A1-04
    def test_A1_04_dropdown_only_with_menu_children(self):
        observed = {m['text']: m['submenu'] for m in menu_of(self.client.get('/'))}
        self.check('A1-04', observed)

    # --- A1-05
    def test_A1_05_mobile_menu_button_opens_navigation(self):
        soup = soup_of(self.client.get('/'))
        buttons = [
            {'target': b.get('data-target'), 'toggle': b.get('data-toggle'), 'label': b.get('aria-label'), 'text': text_of(b)}
            for b in soup.find_all('button') if b.get('data-target')
        ]
        nav = soup.find(id='main-navigation')
        self.check('A1-05', {
            'buttons': buttons,
            'target_exists': nav is not None,
            'target_links': [a.get('href') for a in nav.find_all('a') if a.get('href')],
        })

    # --- A1-06
    @original_bug('블로그 태그 화면은 page 없이 그려져 브레드크럼이 비어 있다(problem.md P1).')
    def test_A1_06_breadcrumbs(self):
        urls = ['/', '/breads/', '/breads/anadama-bread/', '/blog/wild-yeast/', '/about/team/', '/blog/tags/yeast/', '/search/']
        self.check('A1-06', {url: breadcrumb_of(self.client.get(url)) for url in urls})

    # --- A1-07
    def test_A1_07_footer_icons_and_first_footer_text(self):
        with_texts = footer_of(self.client.get('/'))
        FooterText.objects.all().delete()
        without_text = footer_of(self.client.get('/'))
        self.check('A1-07', {'with_footer_texts': with_texts, 'without_footer_text': without_text})

    # --- A1-08
    def test_A1_08_messages(self):
        first = self.client.get('/blog/tags/no-such-tag/', follow=True)
        second = self.client.get('/blog/')
        self.check('A1-08', {
            'redirect_chain': first.redirect_chain,
            'messages_after_redirect': messages_of(first),
            'messages_on_next_request': messages_of(second),
        })

    # --- A1-09
    def test_A1_09_title_and_description(self):
        urls = ['/', '/breads/', '/blog/', '/about/', '/locations/new-york/', '/nonexistent/']
        observed = {}
        for url in urls:
            response = self.client.get(url)
            meta = soup_of(response).find('meta', attrs={'name': 'description'})
            observed[url] = {
                'status': response.status_code,
                'title': page_title(response),
                'description': meta.get('content') if meta is not None else None,
            }
        self.check('A1-09', observed)

    # --- A1-10
    def test_A1_10_userbar_for_logged_in_editor(self):
        def admin_links(response):
            return [[text_of(a), a.get('href')] for a in soup_of(response).find_all('a')
                    if (a.get('href') or '').startswith('/admin')]

        anonymous = admin_links(self.client.get('/'))
        login_admin(self.client)
        observed = {
            'anonymous': anonymous,
            'editor_home': admin_links(self.client.get('/')),
            'editor_blog_post': admin_links(self.client.get('/blog/wild-yeast/')),
        }
        self.check('A1-10', observed)

    # --- A1-11
    def test_A1_11_404_and_500_screens(self):
        not_found = self.client.get('/no-such-page/')
        deep_not_found = self.client.get('/breads/no-such-bread/')
        request = RequestFactory().get('/')
        request.user = AnonymousUser()
        error = server_error(request)
        error_soup = soup_of(error)
        self.check('A1-11', {
            'not_found': {'status': not_found.status_code, 'title': page_title(not_found), 'main': screen(not_found)['text']},
            'deep_not_found': {'status': deep_not_found.status_code, 'main': screen(deep_not_found)['text']},
            'server_error': {
                'status': error.status_code,
                'title': text_of(error_soup.find('title')),
                'text': text_of(error_soup.find('body')),
            },
        })

    # --- A1-12
    def test_A1_12_static_and_media_files_are_served(self):
        image = model('wagtailimages.Image').objects.get(title='Breads 1')
        rendition_url = image.get_rendition('fill-285x200-c100').url

        def fetched(url):
            # 파일 종류(Content-Type)는 파이썬 판에 따라 이름이 달라지고 404 본문은 장고 판마다 달라 보지 않는다.
            # 상태와 (있을 때) 파일 크기만 본다.
            response = self.client.get(url)
            if response.status_code != 200:
                return {'status': response.status_code}
            body = b''.join(response.streaming_content) if response.streaming else response.content
            return {'status': response.status_code, 'bytes': len(body)}

        with debug_urls():
            static = {url: fetched(url) for url in [
                '/static/css/main.css',
                '/static/js/jquery-1.12.4.min.js',
                '/static/fonts/lato-v16-latin_latin-ext-300.woff',
                '/static/img/bread-favicon.ico',
                '/static/css/no-such-file.css',
            ]}
            media = {'original': fetched(image.file.url), 'missing': fetched('/media/original_images/no-such-file.jpg')}
            # 렌디션 파일은 크기가 이미지 라이브러리에 따라 달라질 수 있어 상태만 본다
            rendition = fetched(rendition_url)
            favicon = self.client.get('/favicon.ico')
        self.check('A1-12', {
            'static': static,
            'media': media,
            'rendition_file_status': rendition['status'],
            'favicon_redirect': [favicon.status_code, favicon.get('Location')],
        })
