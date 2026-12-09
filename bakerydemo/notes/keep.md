# 지킬 기능 체크리스트 — Wagtail 8.1 · Django 6 · Python 3.12 업그레이드

기준: 현재(Wagtail 2.16 / Django 4.0) 동작이 정답이다. 업그레이드 뒤 같아야 한다.
범위: 사용자 화면, 외부 연동 API, 화면에 바로 안 보이는 결과(문의 · 검색 기록).
근거는 `bakerydemo/` 아래 파일:줄. 현재 결함 같은 동작의 처리 결정은 `problem.md`(원칙: 업그레이드 중 동작을 바꾸지 않는다).
요청 원문: `request.md`.

## A. 화면

### A1. 메뉴 · 공통 틀
- [ ] 로고(`/`)와 헤더 검색창이 모든 화면에 있다. 검색은 Enter로 제출되고, 돋보기 아이콘은 `href="#"`라 클릭해도 제출되지 않는다(JS 없음) — `templates/includes/header.html:7`, `:15-20`, `static/css/main.css:274`
- [ ] 위 메뉴로 모든 화면에 간다. 공개 + "메뉴에 표시" 페이지만 나온다 — `base/templatetags/navigation_tags.py:42`
- [ ] 현재 위치의 메뉴 항목에 active 표시가 붙는다 — `templates/tags/top_menu.html:5`
- [ ] 하위 메뉴(드롭다운)가 열린다. 메뉴에 노출된 하위 페이지가 있을 때만 — `top_menu.html:5-8`, `navigation_tags.py:20-24`, `:62`
- [ ] 좁은 화면에서 ☰ 단추가 `#main-navigation`을 연다 — `header.html:8`, `request.md:6`
- [ ] 브레드크럼이 나온다. 홈(depth ≤ 2)에서는 없다 — `navigation_tags.py:79-91`
- [ ] 푸터에 아이콘 링크 3개와 푸터 문구(첫 `FooterText`)가 나온다 — `templates/includes/footer.html:8-32`, `navigation_tags.py:96-98`
- [ ] 메시지 알림이 나온다 — `templates/includes/messages.html`
- [ ] 페이지 `<title>`은 SEO 제목, 없으면 제목. `<meta description>`은 `search_description` — `templates/includes/head.html:11-23`
- [ ] 로그인한 편집자에게 `wagtailuserbar`가 보인다 — `templates/base.html:8`
- [ ] 404, 500 화면이 나온다 — `templates/404.html`, `500.html`
- [ ] 정적 파일(CSS · 폰트 · JS · 이미지)과 `/media/` 업로드가 제공된다 — `settings/base.py:164-173`

### A2. 홈 (`/`)
- [ ] 히어로 이미지 · 제목 · 문구가 나온다 — `templates/base/home_page.html:7-14`
- [ ] CTA는 연결 페이지가 있으면 링크, 없으면 문구만 — `home_page.html:15-21`
- [ ] 프로모션(이미지 · 제목 · 리치텍스트)이 나온다. `|safe` 출력 — `home_page.html:30-36`
- [ ] 추천 섹션 3개가 각각 최대 4 / 3 / 6개의 하위 페이지를 이미지와 함께 보인다 — `home_page.html:43`, `:83`, `:108`
- [ ] 본문 StreamField가 렌더링된다 — `home_page.html:65-75`

### A3. 빵
- [ ] 목록은 `first_published_at` 최신순, 12개씩, `?page=N` — `breads/models.py`(`get_breads`, `paginate`)
- [ ] 잘못된 `page`: 숫자가 아니면 1쪽, 범위 밖이면 마지막 쪽
- [ ] 목록 카드마다 원산지(Origin)와 종류(Type)가 보인다. 값이 있을 때만 — `templates/breads/breads_index_page.html:27-32`, `request.md:8`
- [ ] 목록이 2쪽 이상일 때만 페이지 번호가 나온다 — `breads_index_page.html:41`
- [ ] 상세에 이미지 · 소개 · 본문 · 원산지 · 종류 · 재료 목록이 나온다 — `templates/breads/bread_page.html:44-57`
- [ ] 비공개 빵은 목록에 없다

### A4. 블로그
- [ ] 글 목록은 `date_published` 내림차순이다 — `blog/models.py`(`get_context`)
- [ ] 목록 카드에 제목 · 소개(15단어) · 발행일 · 저자(쉼표 구분)가 나온다 — `templates/blog/blog_index_page.html:27-46`
- [ ] 목록 위 태그 모음이 나온다 — `blog_index_page.html:16-22`, `blog/models.py:213`
- [ ] 태그를 누르면 그 태그의 글만 남는다. 이 화면은 헤더 제목 · 태그 목록 · 브레드크럼이 비는 현재 상태 그대로 둔다(`problem.md` P1) — `blog/models.py:181-198`
- [ ] 없는 태그 주소면 안내 메시지와 함께 목록으로 리다이렉트된다 — `blog/models.py:183-191`
- [ ] 태그 화면에 "Viewing all blog posts by …"가 나온다 — `blog_index_page.html:8-12`
- [ ] 글이 없으면 "Oh, snap…" 안내가 나온다 — `blog_index_page.html:49-51`
- [ ] 상세에 소개 · 저자 아바타(50×50)와 이름 · 발행일 · 본문이 나온다 — `templates/blog/blog_page.html:17-35`
- [ ] 상세 하단에 "Tagged with"와 태그 버튼이 나온다. 태그 URL은 부모 URL + `tags/<slug>` — `blog_page.html:35-40`, `blog/models.py:118`
- [ ] 미리보기(`serve_preview`)가 동작한다 — `blog/models.py`

### A5. 매장
- [ ] 목록은 제목순이다 — `locations/models.py`(`get_context`)
- [ ] 목록 카드에 이미지 · 제목 · 주소 · "Map" 버튼(`google.com/maps/?q=위경도`)이 나온다 — `templates/locations/locations_index_page.html:27-28`
- [ ] 상세에 요일별 영업시간이 나오고, 휴무 요일은 "Closed" — `templates/locations/location_page.html:41-61`, `:48-50`
- [ ] 영업 상태 문구는 정확히 두 가지: "This location is currently open" / "Sorry, this location is currently closed" — `location_page.html:22-26`, `request.md:9`
- [ ] 영업 중 판단(`is_open`)이 요일 약어와 현재 시각으로 같은 결과를 낸다. 테스트는 시각을 고정하고, 기준 환경은 Linux 또는 `TZ=UTC`(`problem.md` P4) — `locations/models.py:185-197`
- [ ] 주소, 본문, Google 지도(위경도 + API 키)가 나온다 — `location_page.html:68-109`, `locations/models.py:201-205`
- [ ] 위경도 형식 검증(저장 시)이 유지된다 — `locations/models.py`(`RegexValidator`)

### A6. 일반 · 갤러리
- [ ] 일반 페이지(About)에 이미지 · 제목 · 본문이 나온다 — `templates/base/standard_page.html`
- [ ] 갤러리는 "Root"를 뺀 선택 컬렉션의 이미지를 `fill-285x200-c100` 썸네일 + 제목으로 보인다 — `templates/base/gallery_page.html:16`, `templates/tags/gallery.html`, `base/templatetags/gallery_tags.py:10`
- [ ] 갤러리 페이지 아래에는 하위 페이지를 만들 수 없다 — `base/models.py:327`

### A7. 본문 블록 (모든 페이지의 StreamField)
- [ ] 제목(h2~h4, 크기 미선택 시 아무것도 안 나옴) — `templates/blocks/heading_block.html`
- [ ] 리치텍스트 — `templates/blocks/paragraph_block.html`
- [ ] 이미지(`fill-600x600`, `캡션 - 출처` 한 줄) — `templates/blocks/image_block.html:5`
- [ ] 인용(BlockQuote) — `base/blocks.py:63`, `templates/blocks/blockquote.html`
- [ ] 임베드 — `templates/blocks/embed_block.html`
- [ ] 이미 저장된 StreamField 데이터가 마이그레이션 뒤에도 같은 모습으로 읽힌다

### A8. 검색 (`/search/`)
- [ ] 헤더 검색창이 `q`를 `/search`로 보내고 301로 `/search/`에 이동해도 검색어가 유지된다(리다이렉트 301은 로컬에서 확인) — `header.html:15`, `urls.py:17`
- [ ] 맞는 글 · 빵 · 매장이 나온다. 공개 페이지만 — `search/views.py:21-36`, `request.md:10`
- [ ] 10개씩, `?page=`. 숫자가 아니면 1쪽, 범위 밖이면 마지막 쪽 — `search/views.py:48-55`
- [ ] 결과 줄에 종류 접두어: "Blog post:" / "Location:" / 그 외 "Bread"(콜론 없음) — `templates/search/search_results.html:20-26`
- [ ] 안내 문구: "You searched for …" / "No results found" / "You didn't search for anything!" — `search_results.html:15`, `:33-37`
- [ ] `search_description`이 `|safe`로 나온다 — `search_results.html:29`
- [ ] 검색하면 `Query`와 일별 hit이 쌓인다 — `search/views.py:38`, `:41`

### A9. 문의 (`FormPage`)
- [ ] 관리자가 정한 필드 5개가 순서와 필수 여부대로 폼으로 나온다 — `base/models.py:330-340`, `templates/base/form_page.html:37-48`
- [ ] POST + CSRF로 제출된다 — `form_page.html:28`
- [ ] 필수값 오류는 서버가 아니라 브라우저의 `required` 속성이 막는다(서버 쪽 필드 오류 출력 없음, `problem.md` P2)
- [ ] 제출하면 감사 화면이 뜬다. `thank_you_text`를 리치텍스트로 — `templates/base/form_page_landing.html:10`, `request.md:11`
- [ ] 제출이 `FormSubmission`으로 DB에 저장되고 관리자에서 목록 · 내보내기가 된다 — `base/models.py:342`
- [ ] 제출 시 `from_address` · `to_address` · `subject` 메일이 발송된다(개발은 콘솔) — `base/models.py:342-359`

## B. 외부 연동 API · URL
- [ ] `/api/v2/pages/` 응답의 항목 이름과 값이 그대로다 — `api.py:14`, `request.md:12`
  - `api_fields`가 없어 기본 항목(`id`, `meta`, `title`)만 나온다. 전후 JSON을 통째로 비교한다
  - `meta.html_url` / `detail_url` 값은 호스트에 따라 달라지므로 같은 호스트로 비교한다
  - 목록 · 상세(`/<id>/`) · 필터(`type`, `child_of`, `slug`) · 정렬 · `limit` / `offset` · `search`
  - 공개된 페이지만 노출된다
- [ ] `/api/v2/images/`, `/api/v2/documents/`가 열려 있다 — `api.py:15-16`
- [ ] `/sitemap.xml`이 공개 페이지로 생성된다 — `urls.py:22`
- [ ] `/documents/<id>/<파일명>` 다운로드가 된다 — `urls.py:18`
- [ ] `/admin/`(Wagtail 관리자)과 `/django-admin/`에 로그인하고 페이지 · 이미지 · 문서 · 폼 제출 · 컬렉션 메뉴가 동작한다 — `urls.py:14-16`
- [ ] 관리자 "Wagtail Bakery" 메뉴로 빵 종류 · 원산지 · 재료 · People · 푸터 문구를 관리할 수 있다 — `base/wagtail_hooks.py`
- [ ] 관리자가 만든 리다이렉트가 동작한다 — `settings/base.py:87`

## C. 데이터 (`request.md:13`)
- [ ] 샘플 데이터 적재(`load_initial_data`) 후 페이지 31 · 이미지 37 · 컬렉션 4 · 사용자 1 · 그룹 2 — `base/fixtures/bakerydemo.json`
- [ ] 그룹별 페이지 권한 6건이 유지된다
- [ ] 기존 DB의 페이지와 이미지가 업그레이드 뒤에도 그대로다(개수 · 제목 · 경로 · 이미지 파일)
- [ ] 이미지 렌디션이 같은 크기로 다시 만들어진다: `fill-1920x600`, `180x140`, `430x210`, `430x254`, `850x450-c50`, `660x270-c75`, `50x50-c100`, `200x200-c100`, `width-500`

## D. 지킬 기능에서 제외한 것 (결정 근거는 `problem.md`)
- 언어별 주소(`/de/`, `/ar/`)와 RTL — 현재도 404이고 `lang`/`dir`이 없다. 관리자 로케일 설정만 켜 둔 채 유지
- `search_box.html`, `sidebar_menu.html`, `table_of_contents_menu.html`, `form_page.html`의 `page.intro` — 쓰이지 않는 코드
- `/__debug__/`, `/test404/`, `/test500/` — 개발 전용
- 하드코딩된 키(`SECRET_KEY`, 지도 키) — 값은 그대로 두되 업그레이드 뒤 별도 작업

## E. 검증 방식
- 기준선은 테스트 DB에 `base/fixtures/bakerydemo.json`을 올려 뽑는다. 로컬 DB는 건드리지 않는다
- API는 JSON 스냅샷, 화면은 핵심 문구 · 순서 · 개수, 문의는 저장 + 메일 + 감사 화면을 고정한다
- 검증 범위 의존성은 `requirements/base.txt`. 운영 의존성(`production.txt`)은 별도 단계
