---
name: 헤이영어
description: 송파구 거여동 영어 교습소 홈페이지. 익숙한 학원 홈페이지 구성을 정돈해서 쓴다.
colors:
  logo-blue: "#1a5fd4"
  logo-blue-deep: "#1249ad"
  navy: "#0c1330"
  mint: "#63e0c5"
  muted: "#48557a"
  on-blue: "#e6eeff"
  line: "#dbe3f3"
  tint: "#f1f5fd"
  paper: "#ffffff"
typography:
  display:
    fontFamily: "Pretendard Variable, Pretendard, Apple SD Gothic Neo, Malgun Gothic, sans-serif"
    fontSize: "clamp(2.05rem, 7.4vw, 3.5rem)"
    fontWeight: 800
    lineHeight: 1.22
    letterSpacing: "-0.03em"
  heading:
    fontFamily: "Pretendard Variable, Pretendard, sans-serif"
    fontSize: "clamp(1.55rem, 4.6vw, 2.2rem)"
    fontWeight: 800
    lineHeight: 1.25
    letterSpacing: "-0.03em"
  body:
    fontFamily: "Pretendard Variable, Pretendard, sans-serif"
    fontSize: "17px"
    fontWeight: 400
    lineHeight: 1.7
rounded:
  button: "12px"
  card: "14px"
  photo: "18px"
  pill: "999px"
spacing:
  gutter: "20px"
  gutter-wide: "32px"
  section: "64px"
  section-wide: "96px"
components:
  button-primary:
    backgroundColor: "{colors.logo-blue}"
    textColor: "{colors.paper}"
    rounded: "{rounded.button}"
    height: "54px"
    padding: "0 24px"
  button-primary-hover:
    backgroundColor: "{colors.logo-blue-deep}"
  button-on-blue:
    backgroundColor: "{colors.paper}"
    textColor: "{colors.logo-blue}"
    rounded: "{rounded.button}"
  button-call:
    backgroundColor: "{colors.mint}"
    textColor: "{colors.navy}"
    rounded: "{rounded.button}"
  class-tile:
    backgroundColor: "{colors.paper}"
    textColor: "{colors.navy}"
    rounded: "{rounded.card}"
    padding: "16px"
---

## Overview

사용자가 선택 페이지에서 '보통 학원 홈페이지'를 직접 골랐다. 학부모가 이미 아는 구성(머리줄, 파란 머리 영역, 교실 사진, 수강료, 질문과 답, 상담 띠)을 그대로 쓰고, 대형 어학원 사이트 수준으로 정돈한다. 휴대폰이 기준 화면이다. 스타일은 `site.css` 한 파일, 페이지는 `build.py`가 만든다.

## Colors

색은 로고에서 왔다. 파랑(logo-blue)이 홈 첫 화면과 하위 페이지 머리 영역 전체를 덮는다. 남색(navy)은 본문 글자와 맨 아래 상담 띠, 민트(mint)는 파란 면 위 제목 강조와 남색 띠의 전화번호·전화 버튼에만 쓴다. 본문은 흰 면과 옅은 파랑(tint) 면이 번갈아 온다. 보조 글자는 회색이 아니라 파랑 기운의 muted, 파란 면 위 보조 글자는 on-blue. 민트 글자는 큰 제목 크기에서만 파란 면에 올린다(대비 3.6:1).

## Typography

Pretendard 한 가지. 제목 800, 소제목 700, 본문 400, 강조 600~700. 숫자(수강료, 시간, 전화)는 tabular-nums. 한글 줄바꿈은 `word-break: keep-all`. 본문 폭은 44em 이내.

## Layout

폭 1120px, 옆 여백 20px(960px 이상 32px). 구획 세로 여백 64px(넓은 화면 96px). 중단점은 960px 하나와 표 전용 640px. 홈은 머리 영역, 반별 수강료 네 칸, 한눈에 보기, 수업 방식, 원장 인사말, 질문과 답, 상담 띠 순서. 하위 페이지는 파란 머리(경로, 제목, 답 한 문단) 뒤에 표, 사실 목록, 설명, 질문과 답, 관련 링크. 960px 미만에서는 위쪽 메뉴를 숨기고 화면 아래에 고정 메뉴(홈, 수업, 질문, 오시는 길, 전화)를 둔다. 반 페이지와 수강료 페이지 머리에는 반 선택 알약(초등, 중등, 고등, 전체 수강료)이 있다. 누를 수 있는 것은 모두 높이 44px 이상이고, 휴대폰의 주요 버튼은 화면 폭을 채운다. 반 표는 640px 미만에서 행마다 쌓인다.

## Elevation & Depth

그림자는 세 곳뿐이다: 교실 사진, 휴대폰 고정 전화 버튼, 반 타일의 hover. 모두 아래로 떨어지는 부드러운 그림자. 나머지 구분은 1px 선과 면 색으로 한다.

## Shapes

버튼 12px, 타일 14px, 사진 18px, 머리줄 전화 버튼과 상태 표시는 알약 모양. 로고의 둥근 스티커 인상과 맞춘다.

## Components

- 머리줄: 로고와 이름, 전화 버튼, 메뉴 일곱 개. 현재 페이지는 tint 바탕.
- 반 타일: 반 이름(파랑), 요일·시간, 월 수강료. 해당 반 안내로 가는 링크.
- 사실 목록(`dl.facts`): 항목 이름과 값, 가는 선으로 구분. 넓은 화면은 두 열.
- 반 표(`table.classes`): 반, 요일·시간, 수업 내용, 월 수강료. caption 필수.
- 질문과 답(`.faq-list`): 질문은 제목 태그, 답은 한 문단. 본문과 FAQPage 데이터가 같은 문장을 쓴다.
- 상담 띠(`.cta`): 모든 페이지 끝. 큰 전화번호, 상담 시간, 주소, 전화 걸기와 네이버 지도 버튼.

## Do's and Don'ts

- 각 페이지 첫 문단은 이름, 위치, 숫자를 담은 완결된 답으로 쓴다.
- 사실은 `build.py`에서만 고친다. 생성된 HTML을 직접 고치지 않는다.
- 아이콘, 그라데이션, 장식 배지를 더하지 않는다. 제목 위에 작은 꼬리표를 올리지 않는다.
- 후기, 실적, 경력을 받기 전에는 쓰지 않는다.
- 다음 행동은 전화 하나다. 버튼 이름은 "전화 상담", "전화 걸기"처럼 동작을 말한다.
