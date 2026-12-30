# 헤이영어 홈페이지

정적 HTML 여덟 페이지입니다. 브라우저에서 도는 자바스크립트는 없고, 페이지는 `build.py`가 만듭니다.

## 정보를 바꿀 때 (시간표, 수강료, 전화, 주소, 질문과 답)

1. `build.py` 윗부분 "사실" 구역만 고칩니다. `MODIFIED`와 `MODIFIED_KO` 날짜도 함께 바꿉니다.
2. `python3 build.py`를 실행합니다.

모든 페이지의 본문, 구조화 데이터(JSON-LD), `llms.txt`, `llms-full.txt`, `sitemap.xml`이 같은 사실로 다시 만들어집니다. 서로 어긋나면 AI와 검색엔진이 어느 쪽도 믿지 않으므로, 생성된 HTML을 직접 고치지 않습니다.

## 블로그 글 목록

`python3 build.py`를 실행할 때마다 네이버 블로그(`build.py`의 `BLOG_ID`) RSS에서 최근 글 목록을 읽어 블로그 페이지, 홈의 최근 글, 반 페이지의 관련 글, `llms.txt`를 다시 만듭니다. 읽은 목록은 `blog.json`에 저장되고, 인터넷이 안 될 때는 저장된 목록을 씁니다. `.github/workflows/refresh-blog.yml`이 매일 오전 5시(한국 시간)에 이 명령을 대신 실행하고, 새 글이 있으면 커밋합니다. 바로 반영하려면 GitHub의 Actions 탭에서 "블로그 글 갱신"을 직접 실행하거나 `python3 build.py`를 돌린 뒤 올립니다.

## 미리 보기

    cd .. && python3 -m http.server 4173

페이지 안의 주소가 `/jason.github.io/`로 시작하므로, 저장소 폴더 이름이 `jason.github.io`일 때 그 윗폴더에서 서버를 열고 http://localhost:4173/jason.github.io/ 를 봅니다. 폴더 이름이 다르면 `build.py`의 `BASE`를 잠시 빈 문자열로 두고 만들어서 확인합니다.

## 주소와 도메인

지금은 도메인 없이 https://imjoonhyung.github.io/jason.github.io/ 에서 엽니다. 도메인(www.heynow.kr)을 연결할 때는 `build.py`의 `BASE`를 빈 문자열로, `SITE`를 `https://www.heynow.kr`로 바꾸고, 저장소 최상위에 `www.heynow.kr` 한 줄짜리 `CNAME` 파일을 만든 뒤 `python3 build.py`를 실행합니다.

## 파일

- `build.py`: 사실과 페이지 틀 (여기를 고칩니다)
- `site.css`: 공통 스타일
- `index.html`, `elementary/`, `middle/`, `high/`, `tuition/`, `about/`, `blog/`, `faq/`, `location/`: 생성된 페이지
- `llms.txt`, `llms-full.txt`: AI 모델용 요약과 전체 텍스트 (생성됨)
- `blog.json`: 블로그 글 목록 (생성됨)
- `robots.txt`, `sitemap.xml`: 크롤러 안내 (생성됨)
- `classroom.jpg`, `logo-192.png`: 페이지에서 쓰는 이미지
- 나머지 `.png`: 원본 이미지 (페이지에서 쓰지 않음)
- `PRODUCT.md`, `DESIGN.md`, `.impeccable/`: 디자인 작업 기록
