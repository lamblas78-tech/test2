# bakerydemo 현행화

## 목표
- Wagtail 8.1 · Django 6 · Python 3.12로 올린다. 올린 뒤에도 지킬 기능과 범위는 `bakerydemo/notes/request.md` 대로다.
- 문제 목록은 `bakerydemo/notes/problems.md`다. 읽기 전에 먼저 이 두 파일을 연다.

## 실행 명령
명령은 이 저장소 루트에서 실행한다. 가상환경을 켜지 않고 앱 Python을 직접 부른다.

| 하는 일 | 명령 (Windows PowerShell) |
|---|---|
| 앱 Python | `.\.venv\Scripts\python.exe` |
| 서버 | `.\.venv\Scripts\python.exe manage.py runserver 8040` |
| 테스트 | `.\.venv\Scripts\python.exe manage.py test` |

- 명령은 한 줄에 하나씩 실행한다. `cd`나 `;` · `&&`로 잇지 않는다.

## 폴더 규칙

| 폴더 | 규칙 |
|---|---|
| `bakerydemo/notes/` | 묻지 않고 쓴다 |
| `tests/expected/` | 고치지 않는다 |
| `requirements/` · `.claude/` | 고치기 전에 묻는다 |

## 공통 규칙
- 목표 판으로 한 번에 올린다. 중간 판에 멈춰 세우지 않는다.
- 테스트가 실패하면 테스트와 기대값은 그대로 두고 멈춘다. 고쳐서 통과시키지 않는다.
- 커밋과 태그는 사용자가 한다. 요청받지 않으면 `git commit` · `git tag`를 하지 않는다.
- 답과 보고는 한국어로 쓴다.

## 보고 형식
1. 결론 한 줄
2. 표: 구분 | 항목 | 결과 | 근거(파일:줄 또는 명령 출력)
3. 사용자가 판단할 것
- 직접 확인하지 못한 것은 「추측」이라고 쓴다.
