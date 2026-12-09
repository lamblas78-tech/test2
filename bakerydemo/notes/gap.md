# 업그레이드 격차 — Wagtail 2.16 / Django 4.0 / Python 3.10 → Wagtail 8.1 / Django 6 / Python 3.12

방법: PyPI 메타데이터와 Wagtail 8.1.1 휠의 모듈 구조를 읽어 대조했다. 설치·실행은 하지 않았다.
그래서 "추정" · "미확인"으로 표시한 항목은 실행해 봐야 확정된다. 파일은 아무것도 고치지 않았다.
지킬 기능은 `keep.md`, 결정은 `problem.md`.

## 대상 버전의 요구사항 (PyPI)
- Wagtail 8.1은 Python 3.11 이상, Django 5.2 이상이 필요하다 (최신 8.1.1)
- Django 6은 Python 3.12 이상이 필요하다. 목표 조합 자체는 서로 맞는다
- Wagtail 8.1 휠에는 `wagtail/core/`, `edit_handlers`(패널 클래스), `contrib/modeladmin/`이 없다

## 1. 올리기를 막는 것 (설치 · 기동 · 마이그레이션이 안 됨)

| # | 막는 것 | 근거 | 이유 |
|---|---|---|---|
| B1 | Python 버전 | `runtime.txt:1` (3.10.2), `Dockerfile:1`, `:33` (3.9), 로컬 `.venv` (3.10.11) | 모두 Wagtail 8.1(3.11 이상), Django 6(3.12 이상)보다 낮음 |
| B2 | 핵심 패키지 핀 | `requirements/base.txt:1` (`Django<4.1`), `:3` (`wagtail<2.17`) | Wagtail 8.1이 `Django>=5.2`를 요구해서 설치 충돌 |
| B3 | `debug-toolbar` 핀 | `requirements/base.txt:5` (`<4`). 최신 9.0.0은 `django>=5.2` 요구 | 구버전 핀이 Django 5.2/6과 충돌 |
| B4 | `debug_toolbar` 무조건 사용 | `urls.py:5`, `:24`, `settings/base.py:66`, `:78` | 패키지나 호환 버전이 없으면 URLconf 임포트가 실패해 앱이 안 뜸 |
| B5 | `wagtail.core` 경로 제거 | 임포트 11곳: `base/blocks.py:3`, `base/models.py:16-17`, `base/management/commands/load_initial_data.py:8`, `base/templatetags/navigation_tags.py:3`, `blog/models.py:14-15`, `breads/models.py:10-11`, `locations/models.py:9`, `:11`, `search/views.py:5`, `urls.py:9`. 앱 등록은 `settings/base.py:60` (`'wagtail.core'`) | 8.1 휠에 `wagtail/core/`가 없음. 앱 이름은 `wagtail`(label `wagtailcore`) |
| B6 | 패널 클래스 제거 | `base/models.py:8-19`, `blog/models.py:13`, `:16`, `:18`, `breads/models.py:7-8`, `:14`, `locations/models.py:10`, `:13`. 사용처는 `StreamFieldPanel`, `ImageChooserPanel` 등 (`base/models.py:60`, `:129-130` 외 다수) | `wagtail.admin.edit_handlers`가 없음. `wagtail/images/edit_handlers.py`에는 비교용 클래스만 있고, `StreamFieldPanel`·`ImageChooserPanel`·`SnippetChooserPanel` 클래스는 8.1에 없음. `PageChooserPanel`만 `wagtail.admin.panels`에 있음 |
| B7 | `modeladmin` 제거 | `settings/base.py:57`, `base/wagtail_hooks.py:1-2`, `:71-72` | 8.1 휠에 `contrib/modeladmin/`이 없어 앱 로드 실패 |
| B8 | 과거 마이그레이션이 `wagtail.core.*` 임포트 | `base/migrations/0001_initial.py:8-9`, `:58`, `0002_auto_20170329_0055.py:6-7`, `blog/0001`, `blog/0003`, `breads/0001`, `breads/0003`, `locations/0001`, `locations/0003` (8개 파일 29곳) | `migrate`, `makemigrations`, 테스트가 모두 임포트 오류. 마이그레이션 파일 수정이 필요 |
| B9 | `Query` 모델 이동 | `search/views.py:6` (`from wagtail.search.models import Query`). 8.1에서는 `wagtail.contrib.search_promotions.models` (label `wagtailsearchpromotions`) | `urls.py:10`이 이 뷰를 임포트해서 URLconf 전체가 실패 → 모든 화면이 500 |
| B10 | 운영 검색 백엔드 | `settings/production.py:51` (`RequestsHttpConnection`), `:54` (`elasticsearch5`). 8.1 휠에는 `elasticsearch7/8/9`, `opensearch2/3`만 있음 | 운영 설정이 로드되지 않음 (개발은 DB 백엔드라 해당 없음) |
| B11 | 운영 의존성 핀 | `requirements/production.txt:2`, `:4`, `:7-10`, `:12-14` (`elasticsearch==5.5.3`, `whitenoise<5.1`, `boto3==1.9.189`, `django-storages<1.9` 등) | 핀이 오래됨. 최신은 대체로 Python 3.10 이상 요구. 각 핀 버전의 Python 3.12/Django 6 지원은 확인 못함 |

## 2. 올리면 깨질 수 있는 기능

| # | 기능 (`keep.md` 기준) | 근거 | 무엇이 깨질 수 있나 | 확인 수준 |
|---|---|---|---|---|
| F1 | 모든 본문 StreamField (A2~A7) | `base/models.py:124`, `:174`, `:306`, `:350`, `blog/models.py:70`, `breads/models.py:101`, `locations/models.py:142` (총 7개). 기존 컬럼 정의는 `base/migrations/0001_initial.py:58`, `:72`, `:87`, `:118` | 8.1의 StreamField는 JSON 기반이고 `use_json_field`는 무시됨. 기존 DB 컬럼 변환 마이그레이션이 필요하고, 변환 중 데이터 손실 위험이 가장 큼 | 휠 코드 확인. 실제 변환은 미실행 |
| F2 | 검색 (A8) | `settings/base.py:179-184`, `search/views.py:23-36` | 8.1은 검색 색인이 별도 `IndexEntry` 테이블이라 기존 DB는 `update_index` 전까지 결과가 비어 있을 수 있음 | **추정** |
| F3 | 검색 기록 쌓기 (A8) | `search/views.py:38`, `:41`. 휠의 `search_promotions` 마이그레이션 `0004_copy_queries` | `Query`·hit 데이터가 새 테이블로 복사되는지 확인 필요 | 휠 구조 확인 |
| F4 | 샘플 데이터 적재 (C, 테스트 기준선 도구) | `base/fixtures/bakerydemo.json:1142` (`wagtailsearch.query`, `querydailyhits`), `load_initial_data.py:8`. 호출처는 `.travis.yml:25`, `vagrant/provision.sh:62` | 모델 라벨이 `wagtailsearchpromotions`로 바뀌어 `loaddata`가 실패할 가능성 | 휠 라벨 확인 |
| F5 | 이미지 대체 텍스트 (A1, A3~A5) | `templates/base/include/header.html:9`, `templates/blog/blog_index_page.html:31`, `templates/breads/breads_index_page.html:22`, `templates/locations/locations_index_page.html:22` (`.alt` 사용). 8.1의 `alt`는 `image.default_alt_text` | `alt` 값이 현재와 달라질 수 있음 | 휠 코드 확인. 현재 값과의 비교는 미실행 |
| F6 | `/api/v2/pages/` 응답 (B) | `api.py:1-4`, 기본 필드만 노출 | 임포트 경로는 8.1에도 있음. 응답 JSON의 항목·값 변화는 코드로 판단 못 함. 스냅샷 비교 필수 | **미확인** |
| F7 | 관리자 "Bread Categories", "Bakery Misc" 메뉴 | `base/wagtail_hooks.py:24-72` | `modeladmin` 제거(B7)로 대체 구현 필요. 사용자 화면은 아님 | 휠 확인 |
| F8 | 운영 정적 · 미디어 저장 | `settings/production.py:92` (`STATICFILES_STORAGE`), `:101`, `:110` (`DEFAULT_FILE_STORAGE`) | Django 5.1에서 제거된 설정이라 조용히 무시되고, S3/GCS 미디어와 whitenoise 해시가 기본 저장소로 바뀜 | 제 지식 기준 (설치 확인 안 함) |
| F9 | CI의 `makemigrations --check` | `.travis.yml:24` | 필드와 모델 상태가 바뀌어 새 마이그레이션이 생기면 실패 | 추정 |
| F10 | `USE_L10N` 잔재 | `settings/base.py:152` | Django 5.0에서 제거돼 무시됨. 영향 낮음 | 지식 기준 |

## 3. 확인했고 문제 없어 보이는 것
- 휠에 있는 모듈: `contrib.forms`, `routable_page`, `sitemaps`, `redirects`, `simple_translation`, `search_promotions`, `locales`, `embeds`, `documents`/`images`/`api.v2`, 임포트 경로 `wagtail.search.index`
- `wagtail.search.backends.database`도 있어 `settings/base.py:181` 설정은 유지된다
- 템플릿의 `self` 변수는 8.1 `wagtail/models/pages.py`에서 여전히 컨텍스트로 제공된다
- 저장소 코드에서 Django 6에서 제거된 API(`ugettext`, `force_text`, `url()`, `distutils` 등)는 검색에 나오지 않았다

## 4. 확인이 필요한 점
- 2.16에서 8.1로 한 번에 올리는 것이 데이터 마이그레이션 측면에서 안전한지 확인하지 못했다. 중간 버전을 거치는 단계적 업그레이드가 필요한지는 Wagtail 업그레이드 문서와 실제 DB 복사본 시험으로 정해야 한다. 이 판단이 F1의 위험 수준을 가른다
