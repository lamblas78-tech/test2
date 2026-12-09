# 문제 · 결정 기록 — 업그레이드 전에 정리한 점

`keep.md`(지킬 기능)와 짝이다. 현재 결함 같은 동작을 어떻게 다룰지, 업그레이드에서 깨질 곳,
확인한 것과 못 한 것을 둔다. 근거는 `bakerydemo/` 아래 파일:줄.

## 결정 원칙
1. **업그레이드 중에는 동작을 바꾸지 않는다.** 결함처럼 보여도 현재 동작이 기준선이다. 기준선이 흔들리면 업그레이드 회귀와 의도한 수정을 구분할 수 없다.
2. 고칠 것은 **업그레이드가 끝나 기준선이 통과한 뒤 별도 커밋**으로 한다.
3. 요청(`request.md`)이 요구하지 않는 것은 지킬 기능에 넣지 않는다.

## 1. 현재 결함 — 결정

| # | 현상 | 결정 | 근거 |
|---|---|---|---|
| P1 | 블로그 태그 화면이 `page` 없이 렌더링돼 헤더 제목 · 태그 목록 · 브레드크럼이 빈다 — `blog/models.py:194-198`, `blog_index_page.html:16` | **유지** | 요청은 "태그를 누르면 그 태그의 글만 남는다"(`request.md:7`)만 요구하고 그 기능은 정상이다. 고치면 화면 비교가 달라져 회귀 판별이 어렵다 |
| P2 | 문의 폼이 필드별 오류를 출력하지 않는다 — `form_page.html:29-35`, `:37-48` | **유지** | Django 폼의 `required` 속성(`use_required_attribute = True`, `django/forms/forms.py:67`)으로 브라우저가 막는다. 서버 오류 문구는 요청에 없다 |
| P3 | 페이지 번호 링크가 `?page=&page=N` — `includes/pagination.html:18` | **유지** | Django가 마지막 값을 읽어 이동은 된다. 링크 모양만 어색하다 |
| P4 | `is_open`이 `datetime.now()` 사용 — `locations/models.py:186` | **유지 + 테스트에서 시각 고정** | Django는 `tzset`이 있는 OS(Linux)에서만 프로세스 시간대를 `TIME_ZONE='UTC'`로 맞춘다(`django/conf/__init__.py:216-226`). Linux에서는 UTC, Windows에서는 PC 시간대로 판정한다. 그래서 **기준선은 Linux(Dockerfile)나 `TZ=UTC`로 고정**하고, 영업 상태 테스트는 `datetime`을 mock한다 |
| P5 | `SECRET_KEY`, `DEBUG=True`, Google 지도 키 하드코딩 — `settings/base.py:23`, `:26`, `:176` | **업그레이드 범위 밖. 값은 그대로 둔다** | 지도 화면 비교에 키가 필요하다. 환경변수화는 업그레이드 뒤 별도 작업. 아래 "확인 필요 1" 참고 |
| P6 | `search_description` · `promo_text` · 폼 `help_text`를 `|safe`로 출력 — `search_results.html:29`, `home_page.html:34`, `form_page.html:46` | **유지** | 관리자가 입력하는 값이다. 출력 모양이 바뀌면 안 된다 |
| P7 | 안 쓰는 코드: `search/search_box.html`(include 없음), `form_page.html:10`의 `page.intro`(`FormPage`에 없는 필드), `tags/sidebar_menu.html` · `table_of_contents_menu.html` | **업그레이드 중 건드리지 않음. `keep.md` 대상에서 제외** | 지우면 diff만 커진다. 지우기는 업그레이드 뒤에 한다 |
| P8 | 오래된 의존성 — `requirements/base.txt`, `production.txt` | **업그레이드의 본 작업. 검증 범위는 `base.txt`** | `production.txt`(uwsgi · psycopg2 · elasticsearch · boto3 · whitenoise 등)는 Windows에서 빌드되지 않고, 개발 검색 백엔드는 DB(`settings/base.py:179-184`)라 요청 기능과 무관하다. 운영 의존성은 별도 단계로 올린다 |

## 2. 확인해서 정리한 것
- [x] **번역 주소는 없다.** 로컬 서버에서 `/de/`, `/ar/`가 404다. `LocaleMiddleware` · `i18n_patterns` 없음(`settings/base.py:75-87`), `<html>`에 `lang`/`dir` 없음(`head.html:7`). **`keep.md`에서 제외.** 관리자의 로케일 설정(`WAGTAIL_I18N_ENABLED`, `settings/base.py:189`)은 화면 기능이 아니므로 업그레이드 시 켜진 채 유지하는 것으로만 본다
- [x] **헤더 검색 아이콘은 JS가 없다.** `static/js`에는 라이브러리뿐이고 `.search-icon`은 CSS만 있다(`static/css/main.css:274`, `:283`). 아이콘은 `href="#"`라 클릭해도 제출되지 않는다. 검색은 입력 뒤 Enter로 제출된다. **현재 동작이 기준선**이다
- [x] **`/search?q=…`는 301**로 `/search/`로 이동한다(로컬 확인). 쿼리 문자열이 유지되는지는 결과 화면으로 `keep.md` A8에서 확인한다

## 3. 업그레이드에서 먼저 깨질 곳
- [ ] `wagtail.core.*` 임포트 전부 → `wagtail.*` (`urls.py`, `api.py`, 각 `models.py`, `search/views.py`, `navigation_tags.py`)
- [ ] `StreamFieldPanel` · `ImageChooserPanel` · `SnippetChooserPanel` · `PageChooserPanel`, `wagtail.admin.edit_handlers` → `FieldPanel` 등
- [ ] `StreamField(BaseStreamBlock())` 선언 방식과 기존 데이터 변환 — 데이터 손실 위험이 가장 크다 (`keep.md` A7, C)
- [ ] `wagtail.contrib.modeladmin` 제거 → 별도 패키지 또는 Snippet 뷰셋 (`base/wagtail_hooks.py`, `settings/base.py:56`)
- [ ] `wagtail.search.models.Query` / `add_hit()` 존속 여부 (`search/views.py:38-41`)
- [ ] `urls.py:11`이 `debug_toolbar`를 무조건 임포트한다. 호환 버전이 없으면 앱 전체가 안 뜬다
- [ ] 템플릿 태그 라이브러리 호환: `wagtailfontawesome`(`head.html:30`), `wagtailuserbar`, `wagtailimages_tags`
- [ ] `django-taggit` · `modelcluster` · `ClusterTaggableManager` 호환 (`blog/models.py`)
- [ ] Django 6의 제거 항목과 Python 3.12(`distutils` 제거) 점검

## 4. 진행 방식 — 결정
- **특성 테스트를 먼저 만든다.** 저장소에 테스트가 없다. `keep.md`를 기준으로 Django `TestCase`에 `base/fixtures/bakerydemo.json`을 로드해 (a) `/api/v2/pages/` JSON 스냅샷 (b) 화면별 핵심 문구 · 순서 · 개수 (c) 문의 제출 결과(저장 + 메일 + 감사 화면)를 고정한다. 이유: 이 체크리스트는 사람이 눈으로 보는 방식이라, 업그레이드를 여러 단계로 나누면 매번 재확인하기 어렵다
- **기준선은 테스트 DB에서 뽑는다.** 현재 로컬 DB(`bakerydemodb`)는 `migrate`만 했고 비어 있다. 테스트 DB에 픽스처를 올리므로 로컬 DB는 건드리지 않는다
- **기준선 환경은 Linux 또는 `TZ=UTC`**(P4)

## 5. 확인 필요 (사용자 결정 · 확인이 필요한 것)
1. **Google 지도 키(`settings/base.py:176`)를 확인해 주세요.** `AIza…` 형식의 실제 키이고 코드 주석은 "데모 키"라고 한다. 이 키가 Wagtail 데모 공용 키인지 본인 소유인지 저는 확인하지 못했다. 본인 소유라면 레포가 공개이므로 Google Cloud에서 HTTP 리퍼러 · API 제한을 걸거나 교체해야 한다. (지난번 보안 점검에서 "실제 자격증명 없음"이라고 한 것은 이 키를 놓친 결과라 정정한다)
2. 업그레이드 뒤 고칠 결함(P1 · P2 · P6 · P7) 중 무엇을 고칠지 정해야 한다. 지금은 모두 유지로 둔다

## 6. 지난 체크리스트에서 바로잡은 오류 (기록)
- [x] BlockQuote는 StreamField에 포함돼 있다(본문 블록 5종) — `base/blocks.py:63`
- [x] 필수값 오류는 필드별로 표시되지 않는다 → P2
- [x] 검색 입력 이름 `query` 문제는 없다. 헤더 검색창은 `q`를 쓴다 → P7
- [x] "언어별 URL · 아랍어 RTL"은 근거가 없다 → 2항에서 404로 확인
- [x] 보안 점검에서 지도 키(`AIza…`)를 놓쳤다 → 5항
