"""기능 중심 테스트의 공통 도구.

원칙
- 기대값은 2022년 원본(legacy-start 와 .venv)이 실제로 낸 출력이다. 이 파일도, 테스트도 값을 만들어 넣지 않는다.
- 테스트는 「관찰한 값」을 만들어 tests/expected/*.json 과 비교하기만 한다.
- 관찰은 사용자가 보는 글 · 순서 · 링크 · 이미지 크기로 한다. 클래스명이나 요소 구조는 보지 않는다.
  (예외: 메뉴의 active 표시와 ☰ 단추가 여는 대상은 요소가 곧 기능이라 해당 속성을 본다.)
- BAKERY_CAPTURE_DIR 환경변수가 있으면 비교 대신 관찰값을 그 폴더에 쓴다. 원본에서 기대값을 뽑는 데만 쓴다.
  tests/expected/ 에는 이 코드가 아무것도 쓰지 않는다.
"""
import contextlib
import copy
import datetime
import io
import json
import os
import re
import shutil
import tempfile
from pathlib import Path
from unittest import mock

from bs4 import BeautifulSoup
from django.apps import apps
from django.contrib.auth import get_user_model
from django.core.management import call_command
from django.test import Client, TestCase, override_settings
from wagtail.embeds.finders.base import EmbedFinder

# 원본 서버의 예제 데이터(fixture)가 가진 사이트 주소. API 의 html_url / detail_url 을 같은 호스트로 맞춘다.
HOST = '127.0.0.1:8000'
EXPECTED_DIR = Path(__file__).resolve().parent / 'expected'
CAPTURE_ENV = 'BAKERY_CAPTURE_DIR'


# ---------------------------------------------------------------- 모델 (판에 따라 위치가 바뀌는 것은 라벨로 찾는다)

def model(label):
    return apps.get_model(label)


def search_model(name):
    """검색 기록 모델(Query, QueryDailyHits). 앱 라벨이 판마다 달라 둘 다 찾는다."""
    for label in ('wagtailsearch', 'wagtailsearchpromotions'):
        try:
            return apps.get_model(label, name)
        except LookupError:
            continue
    raise LookupError(name)


# ---------------------------------------------------------------- 시각 고정

@contextlib.contextmanager
def frozen_clock(year, month, day, hour=0, minute=0, second=0):
    """원본이 시각을 읽는 두 곳을 고정한다.
    - locations.models 의 datetime.now()  (영업 중 판단, 시간대 없는 현재 시각)
    - django.utils.timezone.now()         (검색 기록의 일별 hit 날짜)
    """
    naive = datetime.datetime(year, month, day, hour, minute, second)
    aware = naive.replace(tzinfo=datetime.timezone.utc)

    class Frozen(datetime.datetime):
        @classmethod
        def now(cls, tz=None):
            return naive if tz is None else aware.astimezone(tz)

    with mock.patch('bakerydemo.locations.models.datetime', Frozen), \
            mock.patch('django.utils.timezone.now', return_value=aware):
        yield


# ---------------------------------------------------------------- 가짜 임베드 파인더 (네트워크 없이)

class FakeEmbedFinder(EmbedFinder):
    def accept(self, url):
        return True

    def find_embed(self, url, max_width=None):
        return {
            'title': 'Fake video',
            'author_name': 'Fake author',
            'provider_name': 'Fake provider',
            'type': 'video',
            'thumbnail_url': '',
            'width': 480,
            'height': 270,
            'html': '<iframe src="%s" width="480" height="270"></iframe>' % url,
        }


# ---------------------------------------------------------------- 화면에서 읽어 내는 것

def soup_of(response):
    return BeautifulSoup(response.content.decode('utf-8'), 'html.parser')


def squash(text):
    return ' '.join(text.split())


def text_of(node):
    """사용자가 읽는 글. script · style · template 은 뺀다."""
    if node is None:
        return None
    node = copy.copy(node)
    for hidden in node.find_all(['script', 'style', 'template']):
        hidden.decompose()
    return squash(node.get_text(' '))


def links_of(node):
    """[[글, 주소], ...] 문서 순서대로."""
    if node is None:
        return None
    return [[text_of(a), a.get('href')] for a in node.find_all('a') if a.get('href') is not None]


def _spec_of(url):
    """렌디션 파일 이름에서 필터 이름(예: fill-180x140-c100)을 읽는다. 해시 등 나머지는 판마다 달라질 수 있어 보지 않는다."""
    parts = url.rsplit('/', 1)[-1].split('.')
    if len(parts) < 3:
        return None
    # 같은 파일 이름이 이미 있으면 장고가 이름 뒤에 _무작위7자 를 붙인다. 이 접미사는 앱 동작이 아니라 파일 저장의 부산물이다.
    return re.sub(r'_[A-Za-z0-9]{7}$', '', parts[-2])


def images_of(node):
    """화면에 나온 그림. [가로, 세로, 필터 이름] 문서 순서대로.
    <img>는 [width, height, 필터], CSS 배경 그림은 ['bg', None, 필터]."""
    if node is None:
        return None
    found = []
    for el in node.find_all(True):
        if el.name == 'img':
            found.append([el.get('width'), el.get('height'), _spec_of(el.get('src') or '')])
        style = el.get('style') or ''
        if 'url(' in style:
            url = style.split('url(', 1)[1].split(')', 1)[0].strip('\'"')
            found.append(['bg', None, _spec_of(url)])
    return found


def screen(response):
    """본문(main)의 글 · 링크 · 이미지 크기와 응답 상태."""
    soup = soup_of(response)
    main = soup.find('main')
    return {
        'status': response.status_code,
        'text': text_of(main),
        'links': links_of(main),
        'images': images_of(main),
    }


def page_title(response):
    title = soup_of(response).find('title')
    return text_of(title)


def menu_of(response):
    """위 메뉴. 항목별 글 · 주소 · active 여부 · 하위 메뉴."""
    nav = soup_of(response).find(id='main-navigation')
    items = []
    for li in nav.find('ul').find_all('li', recursive=False):
        a = li.find('a', recursive=False)
        sub = li.find('ul')
        items.append({
            'text': text_of(a),
            'href': a.get('href'),
            'active': 'active' in (li.get('class') or []),
            'submenu': links_of(sub) if sub is not None else None,
        })
    return items


def breadcrumb_of(response):
    nav = soup_of(response).find('nav', attrs={'aria-label': 'breadcrumb'})
    ol = nav.find('ol') if nav is not None else None
    if ol is None:
        return []
    return [[text_of(li), (li.find('a').get('href') if li.find('a') else None)] for li in ol.find_all('li')]


def messages_of(response):
    soup = soup_of(response)
    return [text_of(li) for ul in soup.find_all('ul', class_='messages') for li in ul.find_all('li')]


def pagination_of(response):
    """쪽 번호 영역. 항목 글과 링크 주소."""
    nav = soup_of(response).find('nav', attrs={'aria-label': 'Pagination'})
    if nav is None:
        return None
    return {
        'items': [text_of(li) for li in nav.find_all('li')],
        'links': links_of(nav),
    }


def header_of(response):
    """모든 화면 머리: 로고와 검색창."""
    soup = soup_of(response)
    banner = soup.find(attrs={'role': 'banner'})
    form = banner.find('form', attrs={'role': 'search'})
    return {
        'logo': [text_of(banner.find('a')), banner.find('a').get('href')],
        'search_form': {
            'action': form.get('action'),
            'method': form.get('method'),
            'controls': [[c.name, c.get('type'), c.get('name')] for c in form.find_all(['input', 'button', 'select', 'textarea'])],
        },
        'search_icon_href': next((a.get('href') for a in form.find_all('a')), None),
    }


def footer_of(response):
    footer = soup_of(response).find('footer')
    return {'text': text_of(footer), 'links': links_of(footer)}


def block_sequence(node):
    """본문 블록이 화면에 나온 순서. 제목 · 문단 · 인용 · 그림 설명 · 그림 크기 · 임베드 주소."""
    seq = []
    for el in node.find_all(['h1', 'h2', 'h3', 'h4', 'p', 'blockquote', 'figcaption', 'img', 'iframe']):
        if el.name == 'img':
            seq.append(['img', el.get('width'), el.get('height')])
        elif el.name == 'iframe':
            seq.append(['iframe', el.get('src')])
        elif el.name == 'p' and el.find_parent('blockquote') is not None:
            continue
        else:
            seq.append([el.name, text_of(el)])
    return seq


# ---------------------------------------------------------------- 데이터

def load_sample_data():
    """원본 서버와 같은 예제 데이터. 서버 준비가 쓰는 load_initial_data 명령 그대로."""
    with contextlib.redirect_stdout(io.StringIO()):
        call_command('load_initial_data')


def Page():
    return model('wagtailcore.Page')


def page_by_slug(slug):
    return Page().objects.get(slug=slug)


def add_child(parent, instance):
    """parent(Page 또는 slug) 아래에 instance 를 붙이고 저장한다."""
    if isinstance(parent, str):
        parent = page_by_slug(parent)
    parent.add_child(instance=instance)
    return instance


def stream(*blocks):
    """StreamField 값(JSON 글). 모든 판이 읽는 형태."""
    return json.dumps([{'type': t, 'value': v} for t, v in blocks])


@contextlib.contextmanager
def debug_urls():
    """DEBUG=True 로 URL 을 다시 읽는다. 정적 · 업로드 파일은 DEBUG 일 때만 urls.py 가 연결한다(원본 서버와 같은 상태)."""
    import importlib

    from django.urls import clear_url_caches

    import bakerydemo.urls as urls_module

    try:
        with override_settings(DEBUG=True):
            clear_url_caches()
            importlib.reload(urls_module)
            yield
    finally:
        clear_url_caches()
        importlib.reload(urls_module)


def rebuild_search_index():
    with contextlib.redirect_stdout(io.StringIO()):
        call_command('update_index', verbosity=0)


def login_admin(client):
    client.force_login(get_user_model().objects.get(username='admin'))


# ---------------------------------------------------------------- 기대값 비교

def _expected_path(name):
    return EXPECTED_DIR / (name + '.json')


def _record(directory, name, key, observed):
    path = Path(directory) / (name + '.json')
    data = json.loads(path.read_text(encoding='utf-8')) if path.exists() else {}
    data[key] = observed
    path.parent.mkdir(parents=True, exist_ok=True)
    ordered = {k: data[k] for k in sorted(data)}
    path.write_text(json.dumps(ordered, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')


def original_bug(text):
    """원본의 결함이지만 지금 동작이라 지킨다. 표시만 한다."""
    def mark(fn):
        fn.__doc__ = '[원본 결함 보존] ' + text
        return fn
    return mark


class BakeryTestCase(TestCase):
    """예제 데이터를 올린 테스트 DB 위에서 도는 기능 테스트의 바탕."""

    expected_file = None  # tests/expected/<이름>.json
    maxDiff = None

    @classmethod
    def setUpClass(cls):
        media = tempfile.mkdtemp(prefix='bakery-test-media-')
        patched = override_settings(
            MEDIA_ROOT=media,
            WAGTAILEMBEDS_FINDERS=[{'class': 'tests.support.FakeEmbedFinder'}],
        )
        patched.enable()
        cls.addClassCleanup(shutil.rmtree, media, True)
        cls.addClassCleanup(patched.disable)
        super().setUpClass()

    @classmethod
    def setUpTestData(cls):
        load_sample_data()
        cls.add_data()

    @classmethod
    def add_data(cls):
        """예제 데이터 위에 더할 데이터. 클래스가 덮어쓴다."""

    def setUp(self):
        self.client = Client(HTTP_HOST=HOST)

    def check(self, key, observed):
        observed = json.loads(json.dumps(observed, ensure_ascii=False, default=str))
        capture_dir = os.environ.get(CAPTURE_ENV)
        if capture_dir:
            _record(capture_dir, self.expected_file, key, observed)
            return
        path = _expected_path(self.expected_file)
        if not path.exists():
            self.fail('기대값 파일이 없다: tests/expected/%s.json' % self.expected_file)
        expected = json.loads(path.read_text(encoding='utf-8'))
        if key not in expected:
            self.fail('기대값에 %s 가 없다: tests/expected/%s.json' % (key, self.expected_file))
        self.assertEqual(observed, expected[key])
