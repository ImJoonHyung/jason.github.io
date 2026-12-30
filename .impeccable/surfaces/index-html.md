---
version: 1
slug: "index-html"
primary_target: "index.html"
related_targets: ["elementary/index.html","middle/index.html","high/index.html","tuition/index.html","about/index.html","faq/index.html","location/index.html","site.css","build.py"]
---

# 헤이영어 사이트 (홈과 하위 일곱 페이지)

- Scope: 사이트 전체. 홈, 초등, 중등, 고등, 수강료·시간표, 소개, 자주 묻는 질문, 오시는 길. Mode: Persuade.
- Audience and job: 거여동·마천동·송파구 신규 학부모가 휴대폰으로 수강료, 시간표, 정원을 확인하고 전화한다. AI 검색이 같은 사실을 인용한다.
- Proof: 공개된 반별 수강료와 시간표, 원장 직강, 한 반 최대 6명, 실제 교실 사진, 원장 인사말. 후기와 실적은 없으며 지어내지 않는다.
- Constraints: 정적 HTML, 자바스크립트 없음. 사실은 build.py 한 곳에서 나온다.
- Open: 원장 경력·학력, 성적·합격 사례(받으면 소개 페이지에 추가). 도메인 연결.

## Direction contract

- **THESIS:** 학부모가 이미 아는 학원 홈페이지 구성을 그대로, 정돈된 수준으로 만든다. 이 방향은 표준 그 자체이며, 거부하는 것은 사실을 숨기는 학원 홈페이지(수강료 비공개, 상담 유도 배너)다.
- **OWN-WORLD:** 로고에서 온 파랑(#1a5fd4)이 머리 영역을 덮고, 남색(#0c1330) 상담 띠와 민트(#63e0c5) 강조가 받친다. 본문은 흰 바탕과 옅은 파랑(#f1f5fd) 면이 번갈아 온다. Pretendard 한 가지 글꼴, 둥근 모서리 12~18px, 가는 구분선으로 나눈 목록과 표.
- **STORY:** 학부모는 첫 화면에서 정원 6명, 원장 직강, 위치, 수강료 범위를 읽고, 반별 수강료를 본 뒤 전화한다.
- **FIRST VIEWPORT:** 흰 머리줄(로고, 전화 버튼, 메뉴) 아래 파란 면에 세 줄 제목("최대 6명"만 민트), 한 문단 소개, 흰 전화 버튼. 그 아래 교실 사진이 파란 면 끝에 걸쳐 있고, 이어서 반별 수강료 네 칸.
- **FORM:** 선택 페이지의 '보통 학원 홈페이지'(category standard)를 사용자가 직접 골랐다. 기준은 대형 어학원 사이트. seed:be9f756a55fb1624
- **FINISH:** "unreviewed and undocumented is unfinished; this build ends with the finish review, the verdict, DESIGN.md, and every shipping raster carrying its provenance"
