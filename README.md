# 클린 코드를 위한 테스트 주도 개발 for Django 5.0

"클린 코드를 위한 테스트 주도 개발"을 Django 5.0으로 진행하는 저장소.
책의 흐름을 따라가며 코드는 직접 작성했다.

## 실행

Python 3.11 또는 3.12가 필요하다.

```bash
cd superlists
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

로그인 메일은 실제로 보내지 않고 `runserver` 콘솔에 출력한다. 출력된 링크를 브라우저에서 열면 로그인된다.

아이템에 중복 금지 제약이 생겼으므로, 예전 `db.sqlite3`의 한 리스트에 같은 아이템이 여러 개 있으면 `migrate`가 실패한다. 중복을 지우고 다시 실행한다.

## 테스트

```bash
python manage.py test lists accounts api   # 단위 테스트
python manage.py test functional_tests     # 기능 테스트 (헤드리스 크롬)
```

크롬과 드라이버가 없으면 Selenium Manager가 처음 실행할 때 내려받는다. 창을 보면서 실행하려면 환경 변수 `HEADED=1`을 준다.

## 구조

| 경로 | 내용 |
|------|------|
| `superlists/lists` | 리스트와 아이템, 입력 검증, 내 리스트 |
| `superlists/accounts` | 비밀번호 없는 이메일 로그인 |
| `superlists/api` | REST API |
| `superlists/functional_tests` | Selenium 기능 테스트 |
| `superlists/superlists` | 프로젝트 설정 |

<!-- API -->

## 진행 상황

- [x] 기초: 단위·기능 테스트, 폼 저장, 리스트별 URL
- [x] 템플릿 상속과 간단한 CSS
- [x] 입력 검증과 폼: 빈 아이템, 중복 아이템
- [x] 이메일 링크 로그인, 커스텀 인증 백엔드
- [x] mock을 이용한 메일 발송 테스트
- [x] 내 리스트와 소유자 접근 제한 (outside-in)
- [x] GitHub Actions로 단위·기능 테스트 실행

다루지 않은 내용: 서버 배포(Docker, Ansible), 스테이징 서버 테스트, JavaScript 단위 테스트, 리스트 공유.

## 블로그

[네트리파이](https://nirvana-article.netlify.app/post/2022-05-30/tdd-django/)에 개발과 공부 진행중에 정리된 내용을 블로그에 적고 있다.

1. 기초 편(1장 ~ 6장) 리뷰
  - [클린 코드를 위한 테스트 주도 개발 기초편](https://nirvana-article.netlify.app/post/2022-05-30/tdd-django/)
2. 웹 개발 핵심편(7장 ~ 14장) 리뷰
  - 진행중
3. 고급편(15장 ~ 20장) 리뷰
  - 진행중

---
- 4.0 버전으로 개발하며 생긴 일
  - [클린 코드를 위한 테스트 주도 개발 오류편](https://nirvana-article.netlify.app/post/2022-06-26/tdd-django-error/)
