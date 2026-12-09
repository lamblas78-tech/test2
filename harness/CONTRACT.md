# 검증 기준 — bakerydemo를 Wagtail 8.1 · Django 6 · Python 3.12로 올린다

- 검증 기준 = 올리기 전에 정한 「무엇을 지키고, 언제 됐다고 보고, 어디까지 고치나」의 목록이다. 올린 뒤에도 이 문서를 고치지 않는다(고칠 일이 생기면 사람이 정한다).
- 요청 원문: `bakerydemo/notes/request.md` · 지킬 기능 전체: `bakerydemo/notes/keep.md` · 문제 목록: `bakerydemo/notes/problems.md`(#01~#13) · 결함 처리 결정: `bakerydemo/notes/problem.md`
- 기대값은 업무 규칙으로 계산한 값이 아니라 **2022년 원본(`main`의 `e6ce35a`)이 실제로 낸 출력**이다. 올린 코드가 낸 값을 베끼지 않는다.
- 이 문서의 줄 번호와 근거는 `problems.md` · `gap.md`에서 옮긴 것이다. 코드와 대조하지 않았다(추측).

## 목표

| 항목 | 지금 | 목표 |
|---|---|---|
| Python | 3.10.11 (`.venv`) | 3.12 이상 |
| Django | 4.0 대 (`Django<4.1`) | 6.x |
| Wagtail | 2.16 (`wagtail<2.17`) | 8.1.x |

- 목표 판으로 한 번에 올린다. 중간 판에 멈춰 세우지 않는다(`CLAUDE.md`). 중간 판이 필요한지는 `gap.md` 4항의 열린 질문이고 이 문서가 답하지 않는다.
- 업그레이드 중에는 동작을 바꾸지 않는다. 결함처럼 보여도 현재 동작이 기준선이다(`problem.md` 결정 원칙).

## 유지할 기능

올린 뒤에도 같아야 한다. 세부 항목과 근거는 `keep.md`(A1~C)다. 여기에는 `request.md`가 직접 요구한 것과 그 짝만 둔다.

| 기능 | 기대값 (2022 원본이 낸 출력) | `keep.md` |
|---|---|---|
| 메뉴 | 홈과 위 메뉴로 모든 화면에 간다. 좁은 화면에서 ☰ 단추가 메뉴를 연다 | A1 |
| 블로그 | 글 목록 순서가 그대로이고, 태그를 누르면 그 태그의 글만 남는다. 태그 화면의 빈 헤더는 현재 그대로 둔다(P1) | A4 |
| 빵 | 빵마다 원산지와 종류가 보인다. 목록 순서 · 12개씩 쪽 나눔이 그대로다 | A3 |
| 매장 | 영업시간과 영업 상태 문구(정확히 두 가지)가 보인다. 시각을 고정해 비교한다(P4) | A5 |
| 검색 | 검색하면 맞는 글 · 빵 · 매장이 나온다. 접두어 · 10개씩 쪽 나눔 · 안내 문구가 그대로다 | A8 |
| 문의 | 문의를 보내면 감사 화면이 뜨고, 제출이 저장되고, 메일이 나간다 | A9 |
| 외부 연동 API | `/api/v2/pages/` 응답의 항목 이름과 값이 그대로다(목록 · 상세 · 필터 · 정렬 · `limit`/`offset` · `search`) | B |
| 데이터 | DB의 페이지와 이미지가 그대로다(개수 · 제목 · 경로 · 이미지 파일). 샘플 적재 뒤 페이지 31 · 이미지 37 · 컬렉션 4 · 사용자 1 · 그룹 2, 그룹별 페이지 권한 6건 | C |

- 지킬 기능에서 뺀 것(`keep.md` D): 언어별 주소 · 쓰이지 않는 템플릿 · 개발 전용 주소 · 하드코딩 키.
- 비교 기준: API는 JSON 통째로(`html_url` · `detail_url`은 같은 호스트로 맞춘다), 화면은 핵심 문구 · 순서 · 개수, 문의는 저장 + 메일 + 감사 화면(`keep.md` E).

## 완료 기준

「됐다」는 아래가 모두 사실일 때만 말한다. 근거는 명령 출력과 직접 열어 본 파일이다.

| # | 기준 | 확인하는 것 |
|---|---|---|
| 1 | 목표 버전이 설치돼 있다 | 가상환경의 Python이 3.12 이상, `pip list`에서 Django 6.x · wagtail 8.1.x, `pip check`가 「No broken requirements found.」 |
| 2 | 앱이 뜬다 | `manage.py check` → 「System check identified no issues」 |
| 3 | 마이그레이션이 모델과 맞다 | `manage.py makemigrations --check --dry-run` → 변경 없음 |
| 4 | 지킬 기능 테스트가 통과한다 | `manage.py test`가 **0개가 아닌 테스트**를 돌리고 전부 통과한다. 기능마다 테스트가 하나 이상 있다 |
| 5 | 테스트와 기대값이 그대로다 | `tests/expected/`와 테스트 파일이 기준 커밋 뒤로 바뀌지 않았다(`git diff <기준 커밋> -- <경로>`) |
| 6 | 코드에 옛 경로가 없다 | 저장소에서 `wagtail.core` 검색 결과 0건(`problems.md` #04) |
| 7 | 실제 데이터가 그대로 올라간다 | **업그레이드 전 DB 복사본**에 새 코드로 `migrate`한 뒤, 모든 StreamField 본문의 블록 종류 · 순서 · 값과 페이지 · 이미지 개수 · 제목 · 경로가 전과 같다(`#11` · `keep.md` C). 테스트 DB만으로는 확인되지 않는다 |
| 8 | 검색 · API가 전과 같다 | 색인을 만든 뒤 검색 결과와 `/api/v2/pages/` 응답을 올리기 **전**에 저장한 것과 비교한다(`#12` · `#13`). 올리기 전 저장본이 없으면 확인하지 못한 것이다 |
| 9 | 원본이 그대로 남았다 | 원본 `.venv`와 실제 DB `bakerydemodb`를 올리는 작업이 바꾸지 않았다(아래 「변경 범위」) |

- 4~5는 명령 출력으로, 7~8은 사람이 직접 보는 확인이 섞여 있다. 직접 확인하지 못한 항목은 「추측」으로 쓰고 됐다고 쓰지 않는다.
- 테스트가 실패하면 테스트와 기대값은 두고 멈춘다. 고쳐서 통과시키지 않는다.
- 커밋과 태그는 사용자가 한다.

## 변경 범위

고칠 파일은 `problems.md`의 근거에서 옮겼다. 분석 뒤 `bakerydemo/notes/analysis-NN.md`가 확정한다. 이 목록에 없는 앱 파일은 읽기만 한다.

### 고칠 파일

| 파일 | 이유 (`problems.md`) |
|---|---|
| `runtime.txt` · `Dockerfile` | Python 버전 (#01) |
| `requirements/base.txt` | Django · Wagtail · debug-toolbar 핀 (#02). `requirements/`는 고치기 전에 묻는다 |
| `bakerydemo/urls.py` · `bakerydemo/settings/base.py` | `debug_toolbar` 임포트 · `wagtail.core` 앱 이름 · 설정 (#03 · #04) |
| `bakerydemo/base/blocks.py` · `base/models.py` · `base/templatetags/navigation_tags.py` · `base/management/commands/load_initial_data.py` | `wagtail.core` 경로 · 패널 · StreamField (#04 · #06 · #11) |
| `bakerydemo/blog/models.py` · `breads/models.py` · `locations/models.py` · `search/views.py` | `wagtail.core` 경로 · StreamField · `Query` 이동 (#04 · #08 · #11) |
| `bakerydemo/*/migrations/` | 과거 마이그레이션의 임포트 · StreamField 변환 (#05 · #11) |
| `bakerydemo/base/wagtail_hooks.py` | `modeladmin` 제거와 관리자 메뉴 (#07, 추측 — #07 본문을 읽지 못했다) |
| `bakerydemo/base/fixtures/bakerydemo.json` | 샘플 데이터 모델 라벨 (#10). 기준선의 근원이라 고칠지 사람이 정한다 |

### 고치지 않을 파일

| 파일 · 폴더 | 이유 |
|---|---|
| `tests/expected/` · 만들어진 테스트 파일 | 기대값은 2022 원본의 출력이다. 고치지 않는다 |
| `harness/CONTRACT.md` | 이 문서. 사람이 정한 기준이다 |
| `.venv/` | 원본 가상환경. 새 가상환경을 만들어 쓰고 원본은 두고 읽기만 한다 |
| `bakerydemodb` | 실제 DB. 업그레이드 시험은 복사본으로만 한다 |
| `bakerydemo/media/` · `bakerydemo/base/fixtures/media/` | 업로드 · 샘플 이미지 |
| `bakerydemo/templates/` · `static/` | 화면이 그대로여야 한다. 바꿔야 하면 멈추고 사람에게 묻는다 |
| `bakerydemo/api.py` | 임포트 경로가 8.1에도 있다(#13). 응답이 달라지면 멈추고 묻는다 |
| `bakerydemo/settings/production.py` · `requirements/production.txt` · 운영 설정 | 운영은 별도 단계다(`problems.md`의 「올리지 않은 줄」) |
| `.claude/` · `CLAUDE.md` | 사용자가 정한다 |

- `bakerydemo/notes/`는 묻지 않고 쓴다(`CLAUDE.md`).
- 범위 밖을 고쳐야 할 것 같으면 고치지 말고 멈춰 사람에게 먼저 묻는다.

## 하지 말 것

- 기준 커밋 뒤에 테스트 · 기대값 · 이 문서를 고치는 것
- 원본 `.venv`에 패키지를 설치하거나 지우는 것, `bakerydemodb`에 `migrate` · `load_initial_data` · `flush`를 하는 것
- 테스트 데이터의 값에 맞춘 분기나 상수를 코드에 넣는 것
- `git commit` · `tag` · `push` · `reset --hard` · `clean`
