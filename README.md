# 헤이영어 홈페이지

정적 HTML 한 페이지입니다. 빌드 과정과 자바스크립트가 없습니다.

## 정보를 바꿀 때 (시간표, 수강료, 전화, 주소)

같은 사실이 세 군데에 있습니다. 서로 어긋나면 AI와 검색엔진이 어느 쪽도 믿지 않으므로 반드시 함께 고칩니다.

1. `index.html` 본문: 표, 자주 묻는 질문, 상단 요약
2. `index.html` 상단의 `<script type="application/ld+json">` 구조화 데이터
3. `llms.txt`

고친 뒤에는 날짜도 함께 바꿉니다: `index.html`의 `dateModified`와 푸터 "최종 수정", `llms.txt`의 "최종 수정", `sitemap.xml`의 `lastmod`.

## 도메인을 바꿀 때

모든 절대 주소가 `https://www.heynow.kr`로 되어 있습니다. 다른 주소로 배포하면 `index.html`, `llms.txt`, `robots.txt`, `sitemap.xml`, `CNAME`에서 한꺼번에 바꿉니다.

## 파일

- `index.html`: 페이지 전체
- `llms.txt`: AI 모델용 요약
- `robots.txt`, `sitemap.xml`: 크롤러 안내
- `classroom.jpg`, `logo-192.png`: 페이지에서 쓰는 이미지
- 나머지 `.png`: 원본 이미지 (페이지에서 쓰지 않음)
