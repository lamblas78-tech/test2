# 문제 기록 (초안) — Wagtail 8.1 · Django 6 · Python 3.12 업그레이드

초안이다. 무엇을 올릴지는 사용자가 고른다. 이 파일만 새로 썼고 코드는 고치지 않았다.

## 읽는 법
- 출처: `gap.md`의 B(올리기를 막는 줄)와 F(체크리스트 기능을 깨뜨릴 수 있는 줄). `keep.md`의 항목 번호(A1~C)는 체크리스트 기준이다.
- 올린 기준: **올리기를 막는 줄**(설치 · 기동 · 마이그레이션이 안 됨) 또는 **`keep.md`/`request.md`의 기능을 깨뜨릴 수 있는 줄**. 둘 다 아니면 「올리지 않은 줄」로 뺐다.
- 같은 뜻으로 묶을 수 있는 줄은 한 문제로 합쳤다. 문제 번호(#01~)는 `gap.md`의 B·F, `problem.md`의 P와 다른 번호이다.
- 근거의 파일:줄은 `gap.md`에서 옮겨 적었다. 코드를 다시 열어 대조하지는 않았다.
- `gap.md`는 설치·실행 없이 PyPI 메타데이터와 휠 구조로 쓴 글이다. 그래서 **「확인 방법」은 사용자가 직접 해 보는 단계**이고, 그 결과가 `gap.md`의 추정을 확정한다.
- 명령은 모두 저장소 루트에서, 현재 상태(업그레이드 전)가 아니라 **고친 뒤**에 돌리는 것을 전제로 한다. 고치기 전에 돌리면 문제가 재현되는지 보는 용도가 된다.

## 한눈에 보기

| # | 문제 | 종류 | gap.md | 얽힘 |
|---|---|---|---|---|
| 01 | Python 버전이 낮다 | 막음 | B1 | 선행 조건 |
| 02 | Django · Wagtail · debug-toolbar 핀 | 막음 | B2, B3 | 01 다음, 03 |
| 03 | `debug_toolbar`를 무조건 임포트 | 막음 | B4 | 02 |
| 04 | `wagtail.core` 임포트 경로 | 막음 | B5 | 05 |
| 05 | 과거 마이그레이션의 `wagtail.core` 임포트 | 막음 | B8 | 04, 11 |
| 06 | 패널 클래스 제거 | 막음 | B6 | 04 |
| 07 | `modeladmin` 제거와 관리자 메뉴 | 막음 + 기능 | B7, F7 | 04 |
| 08 | `Query` 모델 이동 (전 화면 500) | 막음 | B9 | 04, 09, 10 |
| 09 | 검색 기록 데이터 이전 | 기능 | F3 | 08 |
| 10 | 샘플 데이터 적재(`loaddata`) 라벨 | 기능 | F4 | 08, 11 |
| 11 | StreamField 데이터 변환 | 기능 | F1 | 05, 12, 13 |
| 12 | 검색 색인이 비어 있을 수 있음 | 기능 | F2 | 11 |
| 13 | `/api/v2/pages/` 응답 변화 | 기능 | F6 | 11 |

권장 순서(제안일 뿐이다): 01 → 02 → 03 → 04·05·06·07·08(함께) → 10 → 11 → 12·13 → 09.
01~08은 앞이 풀려야 뒤를 실행해 볼 수 있다. 09~13은 기동이 된 뒤에야 확인할 수 있다.

---

## 올린 문제

### #01 Python 버전이 목표보다 낮다
- **종류**: 올리기를 막음 (gap B1)
- **근거**: `runtime.txt:1`(3.10.2), `Dockerfile:1`·`:33`(3.9), 로컬 `.venv`(3.10.11). Wagtail 8.1은 3.11 이상, Django 6은 3.12 이상을 요구한다(PyPI 메타데이터).
- **완료 상태**: 개발 · 빌드에 쓰는 모든 Python이 3.12 이상이다. `runtime.txt`, `Dockerfile` 두 곳, 로컬 가상환경이 같은 버전을 가리킨다.
- **직접 확인**:
  1. 가상환경을 켠 뒤 `python --version` → `3.12.x` 이상.
  2. `runtime.txt`와 `Dockerfile`에서 Python 버전을 적은 줄을 열어 모두 3.12 계열인지 본다.
  3. `docker build .`가 끝까지 되는지 본다(운영 이미지까지 볼 때).
- **얽힘**: 02의 설치 확인이 먼저 이 문제를 풀어야 의미가 있다.

### #02 Django · Wagtail · debug-toolbar 버전 핀이 서로 충돌한다
- **종류**: 올리기를 막음 (gap B2 + B3)
- **근거**: `requirements/base.txt:1`(`Django<4.1`), `:3`(`wagtail<2.17`), `:5`(debug-toolbar `<4`). Wagtail 8.1은 `Django>=5.2`를 요구하고, 최신 debug-toolbar 9.0.0도 `django>=5.2`를 요구한다.
- **완료 상태**: `requirements/base.txt`의 핀이 Wagtail 8.1 · Django 6 · 호환 debug-toolbar를 허용하고, 새 가상환경에 충돌 없이 설치된다. 설치된 버전이 목표와 같다.
- **직접 확인**:
  1. 새 3.12 가상환경에서 `pip install -r requirements/base.txt` → 오류 없이 끝난다.
  2. `pip list`에서 `Django`가 6.x, `wagtail`이 8.1.x인지 본다.
  3. `pip check` → `No broken requirements found.`
- **얽힘**: 01이 먼저. debug-toolbar 핀은 03(무조건 임포트)과 같이 정해야 한다. 핀만 올리고 임포트를 그대로 두면 설치는 되지만 호환이 안 되는 버전이 들어가 앱이 뜨지 않을 수 있다.

### #03 `debug_toolbar`를 조건 없이 임포트한다
- **종류**: 올리기를 막음 (gap B4)
- **근거**: `urls.py:5`·`:24`, `settings/base.py:66`·`:78`. 패키지나 호환 버전이 없으면 URLconf 임포트가 실패해 앱이 뜨지 않는다. (`problem.md` 3항은 `urls.py:11`로 적었다. 줄 번호가 두 기록에서 다르다. 열어서 어느 쪽이 맞는지 확인이 필요하다.)
- **완료 상태**: 호환되는 `debug_toolbar` 버전이 설치돼 있어 URLconf가 임포트되거나, 설치돼 있지 않아도 앱이 뜬다. 어느 쪽으로 풀지는 사용자가 정한다. `/__debug__/`는 `keep.md` D에서 개발 전용으로 제외돼 있어 동작 여부는 기능 기준이 아니다.
- **직접 확인**:
  1. `python manage.py check` → `System check identified no issues`.
  2. `python manage.py runserver` 후 `/`가 200으로 열린다.
- **얽힘**: 02와 같이 풀어야 한다. 08(`search/views.py` 임포트로 URLconf 전체가 실패)과는 원인이 다르지만 증상이 같다(앱이 안 뜸). 하나를 고쳐도 다른 하나 때문에 계속 실패할 수 있다.

### #04 `wagtail.core.*` 임포트 경로가 없다
- **종류**: 올리기를 막음 (gap B5)
- **근거**: 임포트 11곳 — `base/blocks.py:3`, `base/models.py:16-17`, `base/management/commands/load_initial_data.py:8`, `base/templatetags/navigation_tags.py:3`, `blog/models.py:14-15`, `breads/models.py:10-11`, `locations/models.py:9`·`:11`, `search/views.py:5`, `urls.py:9`. 앱 등록 `settings/base.py:60`(`'wagtail.core'`). 8.1 휠에 `wagtail/core/`가 없다. 앱 이름은 `wagtail`(label `wagtailcore`).
- **완료 상태**: 저장소 코드와 설정에 `wagtail.core`가 남아 있지 않고, 새 경로로 임포트되며, `INSTALLED_APPS`에 올바른 앱 이름이 있다.
- **직접 확인**:
  1. 저장소 전체에서 `wagtail.core` 검색 → 0건. 단 05의 마이그레이션 파일은 별도 문제라 이 검색에서는 남아 있을 수 있다.
  2. `python manage.py check` → 임포트 오류 없음.
  3. `python -c "import django, os; os.environ['DJANGO_SETTINGS_MODULE']='bakerydemo.settings.dev'; django.setup()"` → 오류 없음.
- **얽힘**: 05(마이그레이션), 06, 07, 08이 모두 `wagtail.core` 또는 같은 계열의 제거를 만난다. 한 파일(`base/models.py`, `search/views.py`)에 여러 문제가 겹치므로 같이 보는 편이 편하다.

### #05 과거 마이그레이션이 `wagtail.core.*`를 임포트한다
- **종류**: 올리기를 막음 (gap B8)
- **근거**: `base/migrations/0001_initial.py:8-9`·`:58`, `0002_auto_20170329_0055.py:6-7`, `blog/0001`·`0003`, `breads/0001`·`0003`, `locations/0001`·`0003` (8개 파일 29곳). `migrate`, `makemigrations`, 테스트가 모두 임포트 오류가 된다.
- **완료 상태**: 빈 DB에서 처음부터 `migrate`가 끝까지 된다. 기존 DB에 이미 적용된 마이그레이션 기록과 이름이 어긋나지 않는다.
- **직접 확인**:
  1. 빈 DB(테스트용 새 파일)로 `python manage.py migrate` → 오류 없음.
  2. `python manage.py showmigrations` → 모두 `[X]`.
  3. 기존 DB 복사본에서도 `migrate`가 끝난다.
- **얽힘**: 04와 같은 계열이다. 마이그레이션 파일을 고치면 11(StreamField 변환 마이그레이션)을 어디에 둘지와 맞물린다. 적용된 마이그레이션을 고칠 때의 영향은 11과 같이 판단해야 한다.

### #06 패널 클래스(`StreamFieldPanel` 등)가 없다
- **종류**: 올리기를 막음 (gap B6)
- **근거**: `base/models.py:8-19`, `blog/models.py:13`·`:16`·`:18`, `breads/models.py:7-8`·`:14`, `locations/models.py:10`·`:13`. 사용처는 `base/models.py:60`·`:129-130` 외 다수. `wagtail.admin.edit_handlers`가 없고, `StreamFieldPanel` · `ImageChooserPanel` · `SnippetChooserPanel` 클래스도 8.1에 없다. `PageChooserPanel`만 `wagtail.admin.panels`에 있다.
- **완료 상태**: 모든 모델의 `content_panels`와 `settings_panels`가 8.1에 있는 클래스로 정의돼 있고, 관리자에서 각 페이지 유형의 편집 화면이 열려 필드가 모두 보이고 저장된다.
- **직접 확인**:
  1. `python manage.py check` → 임포트 오류 없음.
  2. `/admin/`에서 홈 · 블로그 글 · 빵 · 매장 · 문의 폼 · 갤러리 · 일반 페이지를 각각 하나씩 편집 화면으로 연다 → 모든 필드가 보인다.
  3. 값 하나를 바꿔 저장 → 저장되고 사이트 화면에 반영된다.
- **얽힘**: 04와 같은 파일을 건드린다. 이 문제는 화면 기능이 아니라 편집 화면의 문제이지만, 저장이 안 되면 11의 데이터 변환 결과도 확인할 수 없다.

### #07 `modeladmin` 제거 — 관리자 "Wagtail Bakery" 메뉴
- **종류**: 올리기를 막음 + 기능(체크리스트 B 항목) (gap B7 + F7)
- **근거**: `settings/base.py:57`, `base/wagtail_hooks.py:1-2`·`:71-72`, 메뉴 정의 `:24-72`. 8.1 휠에 `contrib/modeladmin/`이 없어 앱 로드가 실패한다. `keep.md`의 관리자 메뉴 항목(빵 종류 · 원산지 · 재료 · People · 푸터 문구 관리)이 이 코드에 달려 있다.
- **완료 상태**: `modeladmin` 없이 앱이 뜨고, 관리자 "Wagtail Bakery" 메뉴에서 빵 종류 · 원산지 · 재료 · People · 푸터 문구를 만들고 고치고 지울 수 있다. 대체 방식(별도 패키지 또는 Snippet 뷰셋)은 사용자가 정한다.
- **직접 확인**:
  1. `python manage.py check` → 오류 없음.
  2. `/admin/` 로그인 → 사이드바에 "Wagtail Bakery" 메뉴가 있다.
  3. 항목마다 목록이 열리고, 새로 만들기 · 수정 · 삭제가 된다.
  4. 푸터 문구를 고치면 사이트 푸터에 반영된다(`keep.md` A1).
- **얽힘**: 04(임포트 경로)와 같은 파일에서 걸린다. 설정(`settings/base.py:57`)과 hooks(`base/wagtail_hooks.py`)를 같이 바꿔야 한다.

### #08 `Query` 모델이 옮겨져 URLconf가 실패한다 (전 화면 500)
- **종류**: 올리기를 막음 (gap B9)
- **근거**: `search/views.py:6`(`from wagtail.search.models import Query`). 8.1에서는 `wagtail.contrib.search_promotions.models`(label `wagtailsearchpromotions`)에 있다. `urls.py:10`이 이 뷰를 임포트하므로 URLconf 전체가 실패해 모든 화면이 500이 된다.
- **완료 상태**: `search/views.py`가 새 위치의 `Query`를 임포트하고, 앱이 뜨고, 검색 외의 화면도 모두 열린다. 새 앱이 `INSTALLED_APPS`에 들어 있다.
- **직접 확인**:
  1. `python manage.py check` → 오류 없음.
  2. `/`, `/blog/`, `/breads/`, `/locations/`, `/search/`가 모두 200이다.
- **얽힘**: 09(기록 데이터 이전), 10(픽스처 라벨)이 같은 이동에서 나온 문제이므로 **같이 풀어야 한다**. 임포트만 고치면 기동은 되지만 검색 기록과 `loaddata`가 새 라벨을 가정하는지 확인하지 않은 채 남는다.

### #09 검색 기록(`Query` · 일별 hit) 데이터가 새 테이블로 옮겨지는지 확인되지 않았다
- **종류**: 기능을 깨뜨릴 수 있음 — `keep.md` A8 마지막 줄 (gap F3)
- **근거**: `search/views.py:38`·`:41`. 휠의 `search_promotions` 마이그레이션 `0004_copy_queries`가 데이터를 복사한다는 것만 구조로 확인했고, 실제 복사는 실행해 보지 않았다.
- **완료 상태**: 업그레이드 전 DB의 검색어와 일별 hit 수가 업그레이드 뒤에도 같고, 새로 검색하면 `Query`와 일별 hit이 쌓인다.
- **직접 확인**:
  1. 업그레이드 **전** DB 복사본에서 `Query`와 일별 hit 개수를 센다(장고 셸의 `Query.objects.count()` 등).
  2. 업그레이드 후 같은 복사본에서 새 모델로 같은 개수가 나오는지 본다.
  3. 사이트에서 새 검색어로 검색한 뒤 개수가 하나 늘었는지 본다.
- **얽힘**: 08과 같이 푼다. DB 이전이 11과 같은 마이그레이션 단계에서 일어나므로 순서는 11과 같이 계획한다.

### #10 샘플 데이터 적재(`loaddata`)의 모델 라벨이 바뀐다
- **종류**: 기능(체크리스트 C, 테스트 기준선 도구)을 깨뜨릴 수 있음 (gap F4)
- **근거**: `base/fixtures/bakerydemo.json:1142`(`wagtailsearch.query`, `querydailyhits`), `load_initial_data.py:8`. 호출처는 `.travis.yml:25`, `vagrant/provision.sh:62`. 라벨이 `wagtailsearchpromotions`로 바뀌어 `loaddata`가 실패할 수 있다(휠 라벨만 확인).
- **완료 상태**: 빈 DB에서 `load_initial_data`(또는 `loaddata`)가 오류 없이 끝나고, `keep.md` C의 개수(페이지 31 · 이미지 37 · 컬렉션 4 · 사용자 1 · 그룹 2)와 일치한다. 그룹별 페이지 권한 6건도 유지된다.
- **직접 확인**:
  1. 빈 DB에서 `python manage.py migrate` 후 `python manage.py load_initial_data`.
  2. 장고 셸에서 `Page.objects.count()` 등으로 `keep.md` C의 숫자와 대조한다.
- **얽힘**: 08과 같은 이동에서 나온다. 11(StreamField)과도 얽힌다. 픽스처의 본문 JSON이 새 StreamField 형식으로 읽혀야 하기 때문이다. `problem.md` 4항에서 이 픽스처를 **테스트 기준선의 근원**으로 삼기로 했으므로, 이 문제가 풀려야 다른 기능의 기준선을 뽑을 수 있다.

### #11 모든 본문 StreamField의 기존 데이터 변환
- **종류**: 기능을 깨뜨릴 수 있음 — 데이터 손실 위험이 가장 큼 (gap F1)
- **근거**: StreamField 7개 — `base/models.py:124`·`:174`·`:306`·`:350`, `blog/models.py:70`, `breads/models.py:101`, `locations/models.py:142`. 기존 컬럼 정의는 `base/migrations/0001_initial.py:58`·`:72`·`:87`·`:118`. 8.1의 StreamField는 JSON 기반이고 `use_json_field`는 무시된다. 기존 DB 컬럼 변환 마이그레이션이 필요하다(휠 코드 확인, 실제 변환은 미실행).
- **완료 상태**: 업그레이드 전 DB 복사본을 새 코드로 `migrate`한 뒤, 모든 StreamField 본문이 블록 종류 · 순서 · 내용까지 같은 모습으로 읽히고 화면에 같게 나온다(`keep.md` A7 마지막 줄, C 데이터 항목). 페이지 · 이미지 개수와 제목 · 경로가 같다.
- **직접 확인**:
  1. **업그레이드 전에** DB를 복사하고, 모든 페이지의 본문을 JSON으로 덤프해 둔다(장고 셸 또는 `dumpdata`).
  2. 복사본에 새 코드로 `migrate` → 오류 없음.
  3. 같은 덤프를 다시 떠서 비교한다. 블록 종류 · 순서 · 값이 같아야 한다.
  4. 화면(홈 · 빵 · 블로그 · 매장 · 일반 페이지)이 5종 블록(제목 · 리치텍스트 · 이미지 · 인용 · 임베드)을 같게 출력하는지 본다.
- **얽힘**: 가장 많이 얽힌 문제다. 05(마이그레이션 파일), 10(픽스처), 12(검색 색인이 StreamField 내용을 읽음), 13(API 응답)과 **같이 풀어야 한다**. `gap.md` 4항의 열린 질문 — 2.16에서 8.1로 한 번에 올려도 안전한가, 중간 버전이 필요한가 — 이 이 문제의 위험도를 가른다. 그 질문의 답은 Wagtail 업그레이드 문서와 위의 복사본 시험으로 정해야 하고, 이 문서에서는 답하지 않았다.

### #12 업그레이드 뒤 검색 색인이 비어 있을 수 있다
- **종류**: 기능을 깨뜨릴 수 있음 — `keep.md` A8 (gap F2, **추정**)
- **근거**: `settings/base.py:179-184`, `search/views.py:23-36`. 8.1은 검색 색인을 별도 `IndexEntry` 테이블에 둬서, 기존 DB는 색인을 다시 만들기 전까지 결과가 비어 있을 수 있다. 실행해 본 것이 아니다.
- **완료 상태**: 업그레이드한 DB에서 색인을 만든 뒤(절차는 사용자가 정한다), 검색하면 업그레이드 전과 같은 글 · 빵 · 매장이 나온다. 종류 접두어("Blog post:" / "Location:" / "Bread")와 10개씩 쪽 나눔도 같다.
- **직접 확인**:
  1. **업그레이드 전** 몇 개 검색어(글 · 빵 · 매장에 각각 맞는 것)의 결과 제목 목록을 적어 둔다.
  2. 업그레이드한 복사본에서 색인 갱신 전에 같은 검색어를 검색 → 결과가 비는지 확인(추정을 확정한다).
  3. `python manage.py update_index` 후 다시 검색 → 1번과 같다.
- **얽힘**: 11이 풀린 뒤에야 의미 있는 확인이 된다. 색인이 본문 StreamField를 읽기 때문이다.

### #13 `/api/v2/pages/` 응답의 항목 · 값 변화
- **종류**: 기능을 깨뜨릴 수 있음 — `request.md`가 직접 요구 (gap F6, **미확인**)
- **근거**: `api.py:1-4`, `:14-16`. 임포트 경로는 8.1에도 있어 막히지는 않는다. 응답 JSON의 항목 · 값이 바뀌는지는 코드로 판단하지 못했다. 현재는 `api_fields`가 없어 기본 항목(`id`, `meta`, `title`)만 나온다(`keep.md` B).
- **완료 상태**: 목록 · 상세(`/<id>/`) · 필터(`type`, `child_of`, `slug`) · 정렬 · `limit`/`offset` · `search`의 응답 JSON이 업그레이드 전과 항목 이름과 값이 같다(같은 호스트 기준). 공개된 페이지만 나온다.
- **직접 확인**:
  1. **업그레이드 전에** 같은 데이터에서 위 호출들의 응답을 파일로 저장한다(예: `curl http://localhost:8000/api/v2/pages/ -o before_pages.json`).
  2. 업그레이드 후 같은 호출을 `after_*.json`으로 저장하고 `diff`로 비교한다.
  3. 차이가 있으면 항목 이름 / 값 / 순서 중 무엇인지 적는다. 호스트가 들어가는 `html_url`, `detail_url`은 같은 호스트로 맞춘 뒤 비교한다.
- **얽힘**: 11이 풀려야 데이터가 같다. 기준선(전)을 반드시 **업그레이드 전에** 뽑아야 한다. 뽑지 않고 올리면 이 문제는 확인할 수 없다.

---

## 올리지 않은 줄

| gap.md | 뺀 이유 (한 줄) |
|---|---|
| B10 운영 검색 백엔드 (`production.py:51`, `:54`, `elasticsearch5`) | 운영 설정에서만 로드가 실패하고 개발은 DB 백엔드를 쓴다. `problem.md` P8이 운영 의존성을 별도 단계로 정했다. |
| B11 운영 의존성 핀 (`production.txt`) | 운영 의존성은 별도 단계이고, `keep.md` E가 검증 범위를 `base.txt`로 정했으며, 요청한 기능과 무관하다. |
| F5 이미지 대체 텍스트 (`.alt` → `default_alt_text`) | `keep.md`에 대체 텍스트 항목이 없고 `request.md`도 요구하지 않는다. 화면에 안 보이는 속성이다. 체크리스트에 넣을지는 사용자가 정할 일이다. |
| F8 운영 정적 · 미디어 저장 설정 (`STATICFILES_STORAGE`, `DEFAULT_FILE_STORAGE`) | 운영 설정에만 해당하고 개발 · 검증 범위 밖이다. 단 운영 배포 때 조용히 무시되는 설정이라 그 단계에서 반드시 다시 본다. |
| F9 CI의 `makemigrations --check` (`.travis.yml:24`) | 기능이 아니라 CI 점검이다. 11이 새 마이그레이션을 만들면 따라서 결과가 정해진다. 별도 문제로 보지 않았다. |
| F10 `USE_L10N` 잔재 (`settings/base.py:152`) | Django 5.0에서 제거되어 무시될 뿐이고 영향이 낮다고 `gap.md`가 적었다. |
| `gap.md` 3항 "확인했고 문제 없어 보이는 것" 전부 | 문제가 아니다. 휠에 모듈이 있고 `self` 컨텍스트가 유지된다는 확인 결과다. |
| `gap.md` 4항 단계적 업그레이드 질문 | 독립된 문제가 아니라 11의 위험도를 가르는 열린 질문이라 11에 넣었다. |

## 참고
- 이미 있는 `notes/problem.md`는 건드리지 않았다. 그 파일은 현재 결함의 처리 결정(P1~P8)을 담고 있어 이 문서의 올릴 문제와 용도가 다르다.
- 「올리지 않은 줄」 중 운영 쪽(B10, B11, F8)은 사용자가 운영 배포까지 범위에 넣기로 하면 다시 올릴 줄이다.
