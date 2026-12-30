#!/usr/bin/env python3
"""헤이영어 사이트 생성기.

사실(수강료, 시간표, 전화, 주소 등)은 이 파일 윗부분 한 곳에만 있습니다.
고친 뒤 `python3 build.py`를 실행하면 모든 페이지의 본문, 구조화 데이터(JSON-LD),
llms.txt, llms-full.txt, sitemap.xml이 한꺼번에 다시 만들어집니다.
외부 패키지는 쓰지 않습니다.
"""
import json
import re
import urllib.request
import xml.etree.ElementTree as ET
from email.utils import parsedate_to_datetime
from html import escape, unescape
from pathlib import Path

ROOT = Path(__file__).resolve().parent

# ───────────────────────── 사실 (여기만 고칩니다) ─────────────────────────
# 주소. 지금은 도메인 없이 GitHub Pages 기본 주소(github.io)를 씁니다.
# 도메인(www.heynow.kr)을 연결할 때: BASE = "", SITE = "https://www.heynow.kr" 로 바꾸고
# 저장소 최상위에 www.heynow.kr 한 줄짜리 CNAME 파일을 다시 만든 뒤 python3 build.py 를 실행합니다.
BASE = "/jason.github.io"        # 사이트가 놓인 경로. 도메인 최상위면 빈 문자열
SITE = "https://imjoonhyung.github.io" + BASE
MODIFIED = "2026-12-30"          # 사실을 고친 날짜
MODIFIED_KO = "2026년 12월 30일"
NAME = "헤이영어"
NAME_EN = "HeyEnglish"
TEL = "010-2490-0532"
TEL_HREF = "tel:01024900532"
CONTACT_HREF = "sms:01024900532"   # "상담 문의" 버튼이 여는 것. 전화로 바꾸려면 TEL_HREF와 같게 둡니다
TEL_INTL = "+82-10-2490-0532"
ADDRESS = "서울특별시 송파구 거여동 290-1 거여세신종합상가 610호"
ADDRESS_SHORT = "서울 송파구 거여동 290-1 거여세신종합상가 610호"
MAP = "https://map.naver.com/p/entry/place/1478910981"
BLOG_ID = "heyenglish_"            # 네이버 블로그 아이디
BLOG = f"https://blog.naver.com/{BLOG_ID}"
BLOG_RSS = f"https://rss.blog.naver.com/{BLOG_ID}.xml"
DIRECTOR = "Erika Im"
BIZ_NO = "348-97-01842"
CAPACITY = 6
AREAS = ["서울특별시 송파구 거여동", "서울특별시 송파구 마천동", "서울특별시 송파구"]
HOURS = [("평일", "10:00", "22:00"), ("토요일", "10:00", "18:00")]
DAYS = "월·수"
QUOTE = "원장으로서 가장 중요하게 생각한 것은 ‘정말 도움이 되는 영어인가’였습니다. 형식보다 결과를 만드는 수업, 그 방향으로 운영하고 있습니다."

CLASSES = [
    dict(id="elementary-a", page="/elementary/", name="초등 A반", level="초등학생", start="14:10", end="15:40", mins=90, price=210000,
         content=["개별 맞춤 교재", "5-Skills 통합 수업", "개인별 진도 관리"],
         desc="초등학생 대상 정규반. 개별 맞춤 교재로 읽기·듣기·쓰기·말하기·문법을 함께 배우며 개인별로 진도를 관리한다."),
    dict(id="elementary-b", page="/elementary/", name="초등 B반", level="초등학생", start="15:00", end="16:40", mins=100, price=230000,
         content=["개별 맞춤 교재", "5-Skills 통합 수업", "개인별 진도 관리"],
         desc="초등학생 대상 정규반. 개별 맞춤 교재로 읽기·듣기·쓰기·말하기·문법을 함께 배우며 개인별로 진도를 관리한다."),
    dict(id="middle", page="/middle/", name="중등부", level="중학생", start="17:00", end="19:20", mins=140, price=270000,
         content=["개별 맞춤 교재", "내신·수능 대비", "고급 과정"],
         desc="중학생 대상 정규반. 개별 맞춤 교재로 내신과 수능을 대비하는 고급 과정."),
    dict(id="high", page="/high/", name="고등부", level="고등학생", start="19:30", end="22:00", mins=150, price=330000,
         content=["내신·수능 대비", "개별 심화 관리", "입시 준비"],
         desc="고등학생 대상 정규반. 내신과 수능을 대비하며 학생별로 심화 관리를 한다."),
]

METHOD = [
    ("원장 직강", f"모든 수업을 원장 {DIRECTOR}이 직접 가르칩니다."),
    ("한 반 최대 6명", "한 반 정원이 최대 6명이어서 수업 중에 학생 한 명 한 명을 직접 봐줄 수 있습니다."),
    ("개별 맞춤 커리큘럼", "학생의 현재 수준과 목표에 맞춰 교재와 학습 계획을 따로 짭니다. 같은 반이어도 학생마다 교재와 진도가 다릅니다."),
    ("5-Skills 통합 교육", "읽기(Reading), 듣기(Listening), 쓰기(Writing), 말하기(Speaking), 문법(Grammar)을 따로 떼지 않고 연결해서 가르칩니다."),
    ("학생별 개별 관리", "학생마다 진도와 약점을 분석하고, 그에 맞는 피드백을 줍니다."),
]

SPECIAL = dict(
    label="2026년 겨울방학 특강", start="2026-01-12", end="2026-02-27", period="2026년 1월 12일부터 2월 27일까지", status="마감",
    groups=[
        dict(name="초등부 집중반", meta="월·수·금 오전 · 총 17회", rows=[
            ("9:00~9:50", "파닉스 마스터 (정확한 발음·읽기)"),
            ("10:00~10:50", "패턴 라이팅 (문장 구조·영작)"),
            ("11:00~11:50", "단어 Master (필수 어휘 암기)")]),
        dict(name="중등부 실력반", meta="화·목 오전 · 총 12회", rows=[
            ("9:00~10:20", "중등 필수 문법 (핵심 개념 정리)"),
            ("10:30~11:50", "중등 심화 문법 (서술형·고등 대비)")]),
    ])


def load_blog():
    """네이버 블로그 RSS에서 글 목록을 읽습니다. 읽은 결과는 blog.json에 저장하고,
    RSS를 읽지 못하면(오프라인 등) 저장해 둔 blog.json을 그대로 씁니다."""
    cache = ROOT / "blog.json"
    try:
        req = urllib.request.Request(BLOG_RSS, headers={"User-Agent": "Mozilla/5.0"})
        root = ET.fromstring(urllib.request.urlopen(req, timeout=15).read())
        posts = []
        for it in root.iter("item"):
            when = parsedate_to_datetime(it.findtext("pubDate"))
            text = unescape(re.sub(r"<[^>]+>", " ", it.findtext("description") or ""))
            text = re.sub(r"\s+", " ", text).strip().rstrip(". ")
            if len(text) > 120:
                text = text[:120].rsplit(" ", 1)[0] + "…"
            posts.append(dict(title=(it.findtext("title") or "").strip(), url=(it.findtext("link") or "").split("?")[0],
                              date=when.strftime("%Y-%m-%d"), category=(it.findtext("category") or "").strip(), summary=text))
        if posts:
            posts.sort(key=lambda x: x["date"], reverse=True)
            cache.write_text(json.dumps(posts, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
            return posts
    except Exception as e:  # 네트워크가 없어도 빌드는 계속합니다
        print(f"블로그 RSS를 읽지 못해 저장된 목록을 씁니다: {e}")
    return json.loads(cache.read_text(encoding="utf-8")) if cache.exists() else []


POSTS = load_blog()


def ko_date(d):
    y, m, dd = d.split("-")
    return f"{y}년 {int(m)}월 {int(dd)}일"


def man(price):
    return f"{price // 10000}만원"


def won(price):
    return f"{price:,}원"


def cls(cid):
    return next(c for c in CLASSES if c["id"] == cid)


PRICE_MIN = man(min(c["price"] for c in CLASSES))
PRICE_MAX = man(max(c["price"] for c in CLASSES))
PRICE_RANGE = f"{PRICE_MIN[:-2]}만~{PRICE_MAX}"
TIMES = ", ".join(f"{c['name']} {c['start']}~{c['end']}" for c in CLASSES)
PRICES = ", ".join(f"{c['name']} {man(c['price'])}" for c in CLASSES)
HOURS_TEXT = ", ".join(f"{d} {o}~{c}" for d, o, c in HOURS)

# 질문과 답. 본문과 FAQPage 구조화 데이터가 같은 문장을 씁니다. (id, 질문, 답)
FAQ = [
    ("where", f"{NAME}는 어디에 있나요?", f"{NAME}는 {ADDRESS_SHORT}에 있습니다. 네이버 지도에서 ‘{NAME}’로 검색하면 위치를 확인할 수 있습니다."),
    ("tuition", f"{NAME} 수강료는 얼마인가요?", f"정규반 월 수강료는 {PRICES}입니다. 모두 주 2회({DAYS}) 수업 기준입니다."),
    ("capacity", "한 반에 몇 명이 수업하나요?", f"한 반 정원은 최대 {CAPACITY}명입니다. 소수정예로 운영해 학생마다 진도와 약점을 따로 확인하고 피드백합니다."),
    ("teacher", "누가 가르치나요?", f"모든 수업을 원장 {DIRECTOR}이 직접 가르칩니다. {NAME}는 원장 직강으로 운영하는 교습소입니다."),
    ("grades", "몇 학년부터 다닐 수 있나요?", "초등학생, 중학생, 고등학생 반을 운영합니다. 초등은 A반과 B반으로 나뉘고 중등부와 고등부가 따로 있습니다."),
    ("schedule", "수업은 무슨 요일, 몇 시에 하나요?", f"정규반은 모두 월요일과 수요일에 수업합니다. {TIMES}입니다."),
    ("length", "수업은 한 번에 얼마나 하나요?", "1회 수업 시간은 " + ", ".join(f"{c['name']} {c['mins']}분" for c in CLASSES) + "입니다."),
    ("ab", "초등 A반과 B반은 무엇이 다른가요?", f"수업 시간과 수강료가 다릅니다. 초등 A반은 {DAYS} {cls('elementary-a')['start']}~{cls('elementary-a')['end']}(1회 90분)에 월 {man(cls('elementary-a')['price'])}, 초등 B반은 {DAYS} {cls('elementary-b')['start']}~{cls('elementary-b')['end']}(1회 100분)에 월 {man(cls('elementary-b')['price'])}입니다. 수업 내용은 두 반 모두 개별 맞춤 교재와 5-Skills 통합 수업입니다."),
    ("what", f"{NAME}는 무엇을 가르치나요?", "읽기, 듣기, 쓰기, 말하기, 문법 다섯 영역을 연결해서 가르치는 5-Skills 통합 수업을 합니다. 교재와 진도는 학생 수준과 목표에 맞춰 개별로 정하고, 중등부와 고등부는 내신과 수능을 대비합니다."),
    ("special", "방학 특강도 있나요?", "방학 기간에 특강을 엽니다. 2026년 겨울방학 특강은 1월 12일부터 2월 27일까지 초등부(월·수·금, 총 17회)와 중등부(화·목, 총 12회)로 진행했고 마감되었습니다. 다음 특강 일정은 문의해 주세요."),
    ("consult", "상담은 어떻게 받나요?", f"상담 문의는 {TEL}로 받습니다. 방문 상담도 가능하며, 상담 시간은 {HOURS_TEXT}입니다."),
    ("online", "온라인으로 신청할 수 있나요?", f"온라인 신청 양식은 없습니다. 상담과 등록 문의는 {TEL}로 받고, 방문 상담도 가능합니다."),
]
FAQ_BY_ID = {f[0]: f for f in FAQ}

NAV = [("/elementary/", "초등"), ("/middle/", "중등"), ("/high/", "고등"), ("/tuition/", "수강료·시간표"),
       ("/about/", "소개"), ("/blog/", "블로그"), ("/faq/", "자주 묻는 질문"), ("/location/", "오시는 길")]

# ───────────────────────── 구조화 데이터 ─────────────────────────
ORG_ID = f"{SITE}/#academy"
PERSON_ID = f"{SITE}/#director"


def ld_org():
    return {
        "@type": ["EducationalOrganization", "LocalBusiness"], "@id": ORG_ID,
        "name": NAME, "alternateName": [NAME_EN, "Hey English", "헤이 영어"],
        "description": f"서울 송파구 거여동에 있는 소수정예 영어 교습소. 원장이 모든 수업을 직접 가르치고 한 반 최대 {CAPACITY}명으로 초등·중등·고등 정규반을 운영하며 읽기·듣기·쓰기·말하기·문법을 함께 가르친다.",
        "url": f"{SITE}/", "logo": f"{SITE}/logo-192.png", "image": f"{SITE}/classroom.jpg",
        "telephone": TEL_INTL, "priceRange": f"월 {PRICE_MIN}~{PRICE_MAX}", "currenciesAccepted": "KRW",
        "address": {"@type": "PostalAddress", "streetAddress": "거여동 290-1 거여세신종합상가 610호",
                    "addressLocality": "송파구", "addressRegion": "서울특별시", "addressCountry": "KR"},
        "areaServed": AREAS, "hasMap": MAP, "sameAs": [MAP, BLOG],
        "openingHoursSpecification": [
            {"@type": "OpeningHoursSpecification", "dayOfWeek": ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"], "opens": HOURS[0][1], "closes": HOURS[0][2]},
            {"@type": "OpeningHoursSpecification", "dayOfWeek": "Saturday", "opens": HOURS[1][1], "closes": HOURS[1][2]}],
        "founder": {"@id": PERSON_ID}, "employee": {"@id": PERSON_ID},
        "knowsLanguage": ["ko", "en"],
        "hasOfferCatalog": {"@type": "OfferCatalog", "name": f"{NAME} 정규반",
                            "itemListElement": [{"@id": f"{SITE}{c['page']}#course-{c['id']}"} for c in CLASSES]},
    }


def ld_person():
    return {"@type": "Person", "@id": PERSON_ID, "name": DIRECTOR, "jobTitle": "원장",
            "worksFor": {"@id": ORG_ID}, "description": f"{NAME} 원장. 모든 수업을 직접 가르친다."}


def ld_course(c):
    return {
        "@type": "Course", "@id": f"{SITE}{c['page']}#course-{c['id']}", "name": f"{NAME} {c['name']}",
        "description": f"{c['desc']} 원장 직강, 한 반 최대 {CAPACITY}명.", "url": f"{SITE}{c['page']}",
        "provider": {"@id": ORG_ID}, "educationalLevel": c["level"], "inLanguage": "ko", "teaches": "영어",
        "offers": {"@type": "Offer", "price": c["price"], "priceCurrency": "KRW", "category": "월 수강료"},
        "hasCourseInstance": {
            "@type": "CourseInstance", "courseMode": "Onsite", "location": {"@id": ORG_ID},
            "instructor": {"@id": PERSON_ID}, "maximumAttendeeCapacity": CAPACITY,
            "courseSchedule": {"@type": "Schedule", "byDay": ["https://schema.org/Monday", "https://schema.org/Wednesday"],
                               "startTime": c["start"], "endTime": c["end"], "duration": f"PT{c['mins']}M",
                               "repeatFrequency": "P1W", "scheduleTimezone": "Asia/Seoul"}},
    }


def ld_faq(url, ids):
    return {"@type": "FAQPage", "@id": f"{url}#faq", "mainEntity": [
        {"@type": "Question", "name": FAQ_BY_ID[i][1], "acceptedAnswer": {"@type": "Answer", "text": FAQ_BY_ID[i][2]}} for i in ids]}


def ld_graph(page):
    url = SITE + page["path"]
    graph = [ld_org(), ld_person(),
             {"@type": "WebSite", "@id": f"{SITE}/#website", "url": f"{SITE}/", "name": NAME, "inLanguage": "ko", "publisher": {"@id": ORG_ID}},
             {"@type": "WebPage", "@id": f"{url}#webpage", "url": url, "name": page["title"], "description": page["desc"],
              "isPartOf": {"@id": f"{SITE}/#website"}, "about": {"@id": ORG_ID}, "inLanguage": "ko", "dateModified": MODIFIED,
              "primaryImageOfPage": f"{SITE}/classroom.jpg"}]
    if page["path"] != "/":
        graph.append({"@type": "BreadcrumbList", "@id": f"{url}#breadcrumb", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": NAME, "item": f"{SITE}/"},
            {"@type": "ListItem", "position": 2, "name": page["crumb"], "item": url}]})
    graph += [ld_course(cls(i)) for i in page.get("courses", [])]
    if page.get("faq"):
        graph.append(ld_faq(url, page["faq"]))
    if page.get("posts"):
        graph.append({"@type": "Blog", "@id": f"{BLOG}#blog", "name": f"{NAME} 블로그", "url": BLOG, "inLanguage": "ko",
                      "publisher": {"@id": ORG_ID}, "author": {"@id": ORG_ID},
                      "blogPost": [{"@type": "BlogPosting", "headline": x["title"], "url": x["url"], "datePublished": x["date"],
                                    "articleSection": x["category"], "description": x["summary"], "author": {"@id": ORG_ID}}
                                   for x in page["posts"]]})
    return json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False, indent=1)


# ───────────────────────── 공통 조각 ─────────────────────────
def linkify(text):
    """답 문장 안의 전화번호와 지도 문구에 링크를 겁니다. (본문에만 적용, 구조화 데이터는 원문 그대로)"""
    t = escape(text)
    t = t.replace(TEL, f'<a href="{TEL_HREF}">{TEL}</a>')
    t = t.replace("네이버 지도에서", f'<a href="{MAP}" rel="noopener">네이버 지도</a>에서')
    return t


def class_table(ids, caption, detail=False, link=True):
    head = '<th scope="col">반</th><th scope="col">요일·시간</th>'
    head += '<th scope="col">수업 내용</th>' if detail else ''
    head += '<th scope="col" class="price">월 수강료</th>'
    rows = []
    for i in ids:
        c = cls(i)
        name = f'<a href="{c["page"]}#course-{c["id"]}">{c["name"]}</a>' if link else c["name"]
        row = f'<tr id="course-{c["id"]}"><th scope="row">{name}</th><td>{DAYS} {c["start"]}~{c["end"]}<small>1회 {c["mins"]}분 · {c["level"]}</small></td>'
        if detail:
            row += f'<td>{", ".join(c["content"])}</td>'
        row += f'<td class="price">{won(c["price"])}</td></tr>'
        rows.append(row)
    return (f'<div class="table-wrap"><table class="classes"><caption>{caption}</caption><thead><tr>{head}</tr></thead>'
            f'<tbody>{"".join(rows)}</tbody></table></div>')


def facts(items):
    return '<dl class="facts">' + "".join(f"<div><dt>{k}</dt><dd>{v}</dd></div>" for k, v in items) + "</dl>"


def faq_html(ids, tag="h3"):
    out = ['<div class="faq-list">']
    for i in ids:
        _, q, a = FAQ_BY_ID[i]
        out.append(f'<article id="q-{i}"><{tag}>{escape(q)}</{tag}><p>{linkify(a)}</p></article>')
    out.append("</div>")
    return "".join(out)


def posts_html(posts, tag="h3"):
    out = ['<div class="posts">']
    for x in posts:
        out.append(f'<article><p class="meta"><time datetime="{x["date"]}">{ko_date(x["date"])}</time> · {escape(x["category"])}</p>'
                   f'<{tag}><a href="{x["url"]}" rel="noopener">{escape(x["title"])}</a></{tag}><p>{escape(x["summary"])}</p></article>')
    out.append("</div>")
    return "".join(out)


def related_posts(word, sid):
    """제목이나 분류에 해당 낱말이 들어간 블로그 글을 반 페이지에 붙입니다."""
    hits = [x for x in POSTS if word in x["title"] or word in x["category"]][:4]
    if not hits:
        return ""
    return f'''<section aria-labelledby="{sid}">
  <div class="wrap">
    <h2 id="{sid}">{word} 영어 블로그 글</h2>
    {posts_html(hits)}
    <p class="more"><a href="/blog/">블로그 글 모두 보기</a></p>
  </div>
</section>'''


def points(items):
    return '<div class="points">' + "".join(f"<article><h3>{t}</h3><p>{p}</p></article>" for t, p in items) + "</div>"


def cta():
    hours = "".join(f"<li>{d} {o} ~ {c}</li>" for d, o, c in HOURS)
    return f'''<section class="cta on-dark" id="contact" aria-labelledby="cta-h">
  <div class="wrap">
    <div>
      <h2 id="cta-h">상담 문의</h2>
      <a class="tel" href="{CONTACT_HREF}">{TEL}</a>
      <ul class="hours">{hours}</ul>
      <address>{ADDRESS_SHORT}</address>
    </div>
    <div class="actions">
      <a class="btn mint" href="{CONTACT_HREF}">문의하기</a>
      <a class="btn ghost" href="{MAP}" rel="noopener">네이버 지도에서 보기</a>
    </div>
  </div>
</section>'''


def note():
    return f'<p class="note">시간표와 수강료는 학기에 따라 바뀔 수 있습니다. 등록 전에 <a href="{TEL_HREF}">{TEL}</a>로 확인해 주세요.</p>'


def layout(page, main):
    cur = ' aria-current="page"'
    nav = "".join(f'<a href="{h}"{cur if h == page["path"] else ""}>{t}</a>' for h, t in NAV)
    url = SITE + page["path"]
    return f'''<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{escape(page["title"])}</title>
<meta name="description" content="{escape(page["desc"])}">
<link rel="canonical" href="{url}">
<meta name="robots" content="index, follow, max-snippet:-1, max-image-preview:large">
<link rel="icon" href="/logo-192.png" type="image/png">
<link rel="apple-touch-icon" href="/logo-192.png">
<link rel="alternate" type="text/markdown" href="{SITE}/llms.txt" title="AI용 요약 (llms.txt)">
<meta name="theme-color" content="#1a5fd4">
<meta property="og:type" content="website">
<meta property="og:locale" content="ko_KR">
<meta property="og:site_name" content="{NAME}">
<meta property="og:title" content="{escape(page["title"])}">
<meta property="og:description" content="{escape(page["desc"])}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{SITE}/classroom.jpg">
<meta name="twitter:card" content="summary_large_image">
<link rel="preconnect" href="https://cdn.jsdelivr.net" crossorigin>
<link rel="stylesheet" href="https://cdn.jsdelivr.net/gh/orioncactus/pretendard@v1.3.9/dist/web/variable/pretendardvariable-dynamic-subset.min.css">
<link rel="stylesheet" href="/site.css">
<script type="application/ld+json">
{ld_graph(page)}
</script>
</head>
<body>
<a class="skip" href="#main">본문으로 건너뛰기</a>
<header class="site-header">
  <div class="wrap">
    <a class="brand" href="/"><img src="/logo-192.png" alt="" width="192" height="173">{NAME}</a>
    <nav class="site-nav" aria-label="주요 메뉴">{nav}</nav>
  </div>
</header>
<main id="main">
{main}
{cta()}
</main>
<footer class="site-footer">
  <div class="wrap">
    <p><strong>{NAME} ({NAME_EN})</strong></p>
    <p>{ADDRESS_SHORT} · 문의 <a href="{TEL_HREF}">{TEL}</a></p>
    <p>원장 {DIRECTOR} · 등록번호 {BIZ_NO}</p>
  </div>
</footer>
{tabbar(page)}
</body>
</html>
'''


ICONS = {
    "home": '<path d="M4 11.5 12 4l8 7.5"/><path d="M6.5 10v9.5h11V10"/>',
    "class": '<rect x="4" y="5" width="16" height="15" rx="2"/><path d="M4 10h16M9 3v4M15 3v4"/>',
    "faq": '<circle cx="12" cy="12" r="8.5"/><path d="M9.6 9.6a2.5 2.5 0 1 1 3.6 2.3c-.8.4-1.2 1-1.2 1.8"/><path d="M12 16.6v.1"/>',
    "pin": '<path d="M12 21s6.5-5.6 6.5-11A6.5 6.5 0 0 0 5.5 10c0 5.4 6.5 11 6.5 11Z"/><circle cx="12" cy="10" r="2.4"/>',
    "talk": '<path d="M5 5.5h14a1.5 1.5 0 0 1 1.5 1.5v8a1.5 1.5 0 0 1-1.5 1.5h-6.5L8 20v-3.5H5A1.5 1.5 0 0 1 3.5 15V7A1.5 1.5 0 0 1 5 5.5Z"/><path d="M8 10h8M8 13h5"/>',
    "tel": '<path d="M6.2 4h3l1.5 4-2 1.3a11 11 0 0 0 6 6l1.3-2 4 1.5v3a1.8 1.8 0 0 1-2 1.8A15.5 15.5 0 0 1 4.4 6 1.8 1.8 0 0 1 6.2 4Z"/>',
}


def icon(name):
    return f'<svg viewBox="0 0 24 24" width="24" height="24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{ICONS[name]}</svg>'


def tabbar(page):
    """휴대폰 화면 아래에 고정되는 메뉴. 넓은 화면에서는 위쪽 메뉴가 대신합니다."""
    path = page["path"]
    tabs = [("/", "home", "홈", path == "/"),
            ("/tuition/", "class", "수업", path in ("/tuition/", "/elementary/", "/middle/", "/high/")),
            ("/faq/", "faq", "질문", path == "/faq/"),
            ("/location/", "pin", "오시는 길", path == "/location/")]
    cur = ' aria-current="page"'
    items = "".join(f'<a href="{h}"{cur if on else ""}>{icon(i)}<span>{t}</span></a>' for h, i, t, on in tabs)
    return f'<nav class="tabbar" aria-label="빠른 메뉴">{items}<a class="call" href="{CONTACT_HREF}" aria-label="상담 문의 {TEL}">{icon("talk")}<span>상담</span></a></nav>'


def class_switch(path):
    items = [("/elementary/", "초등"), ("/middle/", "중등"), ("/high/", "고등"), ("/tuition/", "전체 수강료")]
    cur = ' aria-current="page"'
    return '<nav class="switch" aria-label="반 선택">' + "".join(f'<a href="{h}"{cur if h == path else ""}>{t}</a>' for h, t in items) + "</nav>"


def page_head(page, lede, actions=""):
    return f'''<div class="page-head on-dark">
  <div class="wrap">
    <ol class="crumbs"><li><a href="/">{NAME}</a></li><li aria-current="page">{page["crumb"]}</li></ol>
    {class_switch(page["path"]) if page["path"] in ("/elementary/", "/middle/", "/high/", "/tuition/") else ""}
    <h1>{page["h1"]}</h1>
    <p class="lede">{lede}</p>
    {actions}
  </div>
</div>'''


def related(items):
    return '<ul class="link-list">' + "".join(f'<li><a href="{h}">{t}<span>{s}</span></a></li>' for h, t, s in items) + "</ul>"


# ───────────────────────── 페이지 ─────────────────────────
ALL = [c["id"] for c in CLASSES]
PAGES = []


def home():
    p = dict(path="/", crumb="홈",
             title=f"{NAME} | 송파구 거여동 영어 교습소 · 원장 직강, 한 반 최대 {CAPACITY}명",
             desc=f"{NAME}({NAME_EN})는 서울 송파구 거여동 거여세신종합상가 610호에 있는 영어 교습소입니다. 원장 직강, 한 반 최대 {CAPACITY}명, 초등·중등·고등 정규반 주 2회({DAYS}), 월 수강료 {PRICE_RANGE}. 상담 {TEL}.",
             courses=ALL, faq=["tuition", "capacity", "teacher", "schedule", "consult"])
    p["posts"] = POSTS[:3]
    home_posts = f'''<section aria-labelledby="blog-h">
  <div class="wrap">
    <div class="sec-head">
      <h2 id="blog-h">블로그 최근 글</h2>
      <p>{NAME}가 네이버 블로그에 쓴 글입니다. 제목을 누르면 블로그 원문으로 이동합니다.</p>
    </div>
    {posts_html(POSTS[:3])}
    <p class="more"><a href="/blog/">블로그 글 {len(POSTS)}개 모두 보기</a></p>
  </div>
</section>''' if POSTS else ""
    tiles = "".join(
        f'<a class="tile" href="{c["page"]}#course-{c["id"]}"><span class="name">{c["name"]}</span>'
        f'<span class="when">{DAYS} {c["start"]}~{c["end"]}</span><span class="price">{won(c["price"])}</span></a>' for c in CLASSES)
    main = f'''<div class="hero on-dark">
  <div class="wrap">
    <div class="copy">
      <h1>한 반 <em>최대 {CAPACITY}명,</em><br>원장이 직접 가르치는<br>거여동 {NAME}</h1>
      <p class="lede"><strong>{NAME}({NAME_EN})</strong>는 서울 송파구 거여동 거여세신종합상가 610호에 있는 영어 교습소입니다. 초등·중등·고등 정규반을 <strong>주 2회({DAYS})</strong> 운영하고, 월 수강료는 <strong>{PRICE_RANGE}</strong>입니다.</p>
      <div class="actions">
        <a class="btn white" href="{CONTACT_HREF}">상담 문의 {TEL}</a>
        <a class="text-link" href="/tuition/">수강료·시간표 보기</a>
      </div>
    </div>
    <figure>
      <img src="/classroom.jpg" alt="{NAME} 교실에서 학생 다섯 명이 각자 책상에 앉아 수업을 듣는 모습" width="1246" height="784" fetchpriority="high">
      <figcaption>{NAME} 교실. 학생 얼굴은 가렸습니다.</figcaption>
    </figure>
  </div>
</div>

<section class="after-hero" aria-labelledby="classes-h">
  <div class="wrap">
    <div class="sec-head">
      <h2 id="classes-h">반별 월 수강료</h2>
      <p>{NAME} 정규반은 네 개이고 모두 월요일과 수요일, 주 2회 수업합니다. 반을 누르면 자세한 안내로 이동합니다.</p>
    </div>
    <div class="tiles">{tiles}</div>
    <p class="tiles-note">한 반 정원은 최대 {CAPACITY}명입니다. <a href="/tuition/">수강료·시간표 전체 보기</a></p>
  </div>
</section>

<section class="tint" aria-labelledby="facts-h">
  <div class="wrap">
    <div class="sec-head"><h2 id="facts-h">{NAME} 한눈에 보기</h2></div>
    {facts([
        ("종류", "영어 교습소<small>초등학생·중학생·고등학생 대상</small>"),
        ("위치", f"서울 송파구 거여동<small>거여세신종합상가 610호</small>"),
        ("가르치는 사람", f"원장 {DIRECTOR}<small>모든 수업 원장 직강</small>"),
        ("정원", f"한 반 최대 {CAPACITY}명"),
        ("수업 요일", f"월요일·수요일<small>정규반 주 2회</small>"),
        ("월 수강료", f"{PRICE_MIN} ~ {PRICE_MAX}<small>반별로 다름</small>"),
        ("상담", f'<a href="{TEL_HREF}">{TEL}</a><small>{HOURS_TEXT}</small>'),
        ("대상 지역", "거여동, 마천동 등 송파구"),
    ])}
  </div>
</section>

<section aria-labelledby="method-h">
  <div class="wrap">
    <div class="sec-head">
      <h2 id="method-h">{NAME}는 이렇게 가르칩니다</h2>
      <p>같은 반이어도 학생마다 교재와 진도가 다릅니다. 한 반을 {CAPACITY}명 이하로 두는 이유입니다.</p>
    </div>
    {points(METHOD[:4])}
    <p class="more"><a href="/about/">수업 방식과 원장 소개 더 보기</a></p>
  </div>
</section>

<section class="tint director" aria-labelledby="director-h">
  <div class="wrap">
    <div class="sec-head"><h2 id="director-h">원장 인사말</h2></div>
    <blockquote>
      <p>“{QUOTE}”</p>
      <cite>{DIRECTOR} · {NAME} 원장</cite>
    </blockquote>
  </div>
</section>

{home_posts}
<section aria-labelledby="faq-h">
  <div class="wrap">
    <div class="sec-head"><h2 id="faq-h">자주 묻는 질문</h2></div>
    {faq_html(p["faq"])}
    <p class="more"><a href="/faq/">질문 {len(FAQ)}개 모두 보기</a></p>
  </div>
</section>'''
    return p, main


def class_page(path, crumb, ids, h1, title, desc, lede, extra, faq_ids):
    p = dict(path=path, crumb=crumb, h1=h1, title=title, desc=desc, courses=ids, faq=faq_ids)
    cs = [cls(i) for i in ids]
    others = [(c["page"], c["name"] if c["page"] != "/elementary/" else "초등 A반·B반", f"{c['level']} · 월 {man(c['price'])}")
              for c in CLASSES if c["page"] != path and c["id"] != "elementary-b"]
    rows = []
    for c in cs:
        pre = f"{c['name']} " if len(cs) > 1 else ""
        rows += [(f"{pre}수업 시간", f"{DAYS} {c['start']}~{c['end']}<small>1회 {c['mins']}분, 주 2회</small>"),
                 (f"{pre}월 수강료", won(c["price"]))]
    rows += [("대상", cs[0]["level"]), ("정원", f"한 반 최대 {CAPACITY}명"),
             ("가르치는 사람", f"원장 {DIRECTOR}<small>원장 직강</small>"), ("장소", "거여세신종합상가 610호<small>서울 송파구 거여동 290-1</small>")]
    main = page_head(p, lede, f'<div class="actions"><a class="btn white" href="{CONTACT_HREF}">상담 문의 {TEL}</a></div>') + f'''
<div class="page-body">
<section aria-labelledby="s1">
  <div class="wrap">
    <h2 id="s1">{crumb} 시간표와 수강료</h2>
    {class_table(ids, f"{NAME} {crumb} 시간표와 월 수강료. 한 반 정원은 최대 {CAPACITY}명입니다.", detail=True, link=False)}
    {note()}
  </div>
</section>
<section class="tint" aria-labelledby="s2">
  <div class="wrap">
    <h2 id="s2">{crumb} 한눈에 보기</h2>
    {facts(rows)}
  </div>
</section>
{extra}
{related_posts(crumb.split()[0], "s3b")}
<section aria-labelledby="s4">
  <div class="wrap">
    <h2 id="s4">{crumb} 자주 묻는 질문</h2>
    {faq_html(faq_ids)}
    <p class="more"><a href="/faq/">질문 모두 보기</a></p>
  </div>
</section>
<section class="tint" aria-labelledby="s5">
  <div class="wrap">
    <h2 id="s5">다른 반 보기</h2>
    {related(others + [("/tuition/", "수강료·시간표 전체", "네 개 반 비교")])}
  </div>
</section>
</div>'''
    return p, main


def how_section(crumb, lead, items):
    return f'''<section aria-labelledby="s3">
  <div class="wrap">
    <h2 id="s3">{crumb}는 이렇게 수업합니다</h2>
    <p>{lead}</p>
    <div class="gap">{points(items)}</div>
  </div>
</section>'''


def elementary():
    a, b = cls("elementary-a"), cls("elementary-b")
    return class_page(
        "/elementary/", "초등 영어", ["elementary-a", "elementary-b"],
        "거여동 초등 영어, 헤이영어 초등 A반·B반",
        f"거여동 초등 영어 | {NAME} 초등 A반·B반 시간표와 수강료",
        f"{NAME} 초등 정규반은 A반({DAYS} {a['start']}~{a['end']}, 월 {man(a['price'])})과 B반({DAYS} {b['start']}~{b['end']}, 월 {man(b['price'])}) 두 개입니다. 원장 직강, 한 반 최대 {CAPACITY}명. 송파구 거여동 거여세신종합상가 610호. 상담 {TEL}.",
        f"<strong>{NAME} 초등 정규반</strong>은 A반과 B반 두 개입니다. 초등 A반은 {DAYS} {a['start']}~{a['end']}에 월 <strong>{man(a['price'])}</strong>, 초등 B반은 {DAYS} {b['start']}~{b['end']}에 월 <strong>{man(b['price'])}</strong>입니다. 원장이 직접 가르치고 한 반은 최대 {CAPACITY}명입니다.",
        how_section("초등 정규반", "초등 A반과 B반은 수업 내용이 같고 수업 시간과 수강료가 다릅니다.", [
            ("개별 맞춤 교재", "학생의 현재 수준과 목표에 맞춰 교재를 따로 정합니다. 같은 반이어도 학생마다 교재가 다릅니다."),
            ("5-Skills 통합 수업", "읽기, 듣기, 쓰기, 말하기, 문법을 따로 떼지 않고 연결해서 가르칩니다."),
            ("개인별 진도 관리", "학생마다 진도를 따로 관리하고 약점에 맞는 피드백을 줍니다."),
            ("방학 특강", "방학에는 초등부 집중반 특강을 엽니다. 2026년 겨울방학에는 파닉스 마스터, 패턴 라이팅, 단어 Master를 진행했고 마감되었습니다."),
        ]),
        ["ab", "length", "capacity", "teacher", "consult"])


def middle():
    c = cls("middle")
    return class_page(
        "/middle/", "중등 영어", ["middle"],
        "거여동 중등 영어, 헤이영어 중등부",
        f"거여동 중등 영어 | {NAME} 중등부 시간표와 수강료",
        f"{NAME} 중등부는 {DAYS} {c['start']}~{c['end']}(1회 {c['mins']}분), 월 수강료 {man(c['price'])}입니다. 개별 맞춤 교재로 내신과 수능을 대비합니다. 원장 직강, 한 반 최대 {CAPACITY}명. 송파구 거여동. 상담 {TEL}.",
        f"<strong>{NAME} 중등부</strong>는 중학생 대상 정규반입니다. {DAYS} {c['start']}~{c['end']}에 1회 {c['mins']}분씩 주 2회 수업하고 월 수강료는 <strong>{man(c['price'])}</strong>입니다. 원장이 직접 가르치고 한 반은 최대 {CAPACITY}명입니다.",
        how_section("중등부", "중등부는 개별 맞춤 교재로 내신과 수능을 함께 대비하는 고급 과정입니다.", [
            ("개별 맞춤 교재", "학생의 현재 수준과 목표에 맞춰 교재와 학습 계획을 따로 짭니다."),
            ("내신·수능 대비", "학교 내신과 수능을 함께 대비합니다."),
            ("고급 과정", "중등부는 개별 맞춤 교재로 진행하는 고급 과정입니다."),
            ("방학 특강", "방학에는 중등부 실력반 특강을 엽니다. 2026년 겨울방학에는 중등 필수 문법과 중등 심화 문법(서술형·고등 대비)을 진행했고 마감되었습니다."),
        ]),
        ["length", "capacity", "teacher", "what", "consult"])


def high():
    c = cls("high")
    return class_page(
        "/high/", "고등 영어", ["high"],
        "거여동 고등 영어, 헤이영어 고등부",
        f"거여동 고등 영어 | {NAME} 고등부 시간표와 수강료",
        f"{NAME} 고등부는 {DAYS} {c['start']}~{c['end']}(1회 {c['mins']}분), 월 수강료 {man(c['price'])}입니다. 내신과 수능을 대비하고 학생별로 심화 관리합니다. 원장 직강, 한 반 최대 {CAPACITY}명. 송파구 거여동. 상담 {TEL}.",
        f"<strong>{NAME} 고등부</strong>는 고등학생 대상 정규반입니다. {DAYS} {c['start']}~{c['end']}에 1회 {c['mins']}분씩 주 2회 수업하고 월 수강료는 <strong>{man(c['price'])}</strong>입니다. 원장이 직접 가르치고 한 반은 최대 {CAPACITY}명입니다.",
        how_section("고등부", "고등부는 내신과 수능을 대비하고 입시를 준비하는 반입니다.", [
            ("내신·수능 대비", "학교 내신과 수능을 함께 대비합니다."),
            ("개별 심화 관리", "학생마다 진도와 약점을 분석하고 그에 맞춰 심화 관리를 합니다."),
            ("입시 준비", "내신·수능 대비와 함께 입시를 준비합니다."),
        ]),
        ["length", "capacity", "teacher", "what", "consult"])


def tuition():
    p = dict(path="/tuition/", crumb="수강료·시간표", h1="헤이영어 수강료와 시간표",
             title=f"{NAME} 수강료와 시간표 | 송파구 거여동 영어 교습소",
             desc=f"{NAME} 정규반 월 수강료: {PRICES}. 모두 {DAYS} 주 2회 수업. {TIMES}. 한 반 최대 {CAPACITY}명, 원장 직강. 상담 {TEL}.",
             courses=ALL, faq=["tuition", "schedule", "length", "ab", "special"])
    main = page_head(p, f"<strong>{NAME} 정규반 월 수강료</strong>는 초등 A반 21만원, 초등 B반 23만원, 중등부 27만원, 고등부 33만원입니다. 네 개 반 모두 월요일과 수요일, 주 2회 수업하고 한 반은 최대 {CAPACITY}명입니다.",
                     f'<div class="actions"><a class="btn white" href="{CONTACT_HREF}">상담 문의 {TEL}</a></div>') + f'''
<div class="page-body">
<section aria-labelledby="s1">
  <div class="wrap">
    <h2 id="s1">정규반 시간표와 월 수강료</h2>
    {class_table(ALL, f"{NAME} 정규반 시간표와 월 수강료. 한 반 정원은 최대 {CAPACITY}명이고 모든 수업은 원장 직강입니다.", detail=True)}
    {note()}
  </div>
</section>
<section class="tint" aria-labelledby="s2">
  <div class="wrap">
    <h2 id="s2">방학 특강 <span class="status">2026 겨울 특강 {SPECIAL["status"]}</span></h2>
    <p>{NAME}는 방학 기간에 오전 특강을 엽니다. 아래는 {SPECIAL["period"]} 진행한 겨울방학 특강 구성입니다. 다음 특강 일정은 확정되면 안내합니다.</p>
    <div class="gap">{special_html()}</div>
  </div>
</section>
<section aria-labelledby="s3">
  <div class="wrap">
    <h2 id="s3">수강료와 시간표 자주 묻는 질문</h2>
    {faq_html(p["faq"])}
    <p class="more"><a href="/faq/">질문 모두 보기</a></p>
  </div>
</section>
</div>'''
    return p, main


def special_html():
    out = ['<div class="special-grid">']
    for g in SPECIAL["groups"]:
        rows = "".join(f"<li><time>{t}</time><span>{s}</span></li>" for t, s in g["rows"])
        out.append(f'<div><h3>{g["name"]}</h3><p class="meta">{g["meta"]}</p><ol>{rows}</ol></div>')
    out.append("</div>")
    return "".join(out)


def about():
    p = dict(path="/about/", crumb="소개", h1="헤이영어 소개",
             title=f"{NAME} 소개 | 원장 직강, 한 반 최대 {CAPACITY}명, 수업 방식",
             desc=f"{NAME}는 원장 {DIRECTOR}이 모든 수업을 직접 가르치는 송파구 거여동 영어 교습소입니다. 한 반 최대 {CAPACITY}명, 학생별 교재와 진도, 읽기·듣기·쓰기·말하기·문법 5-Skills 통합 수업.",
             faq=["teacher", "capacity", "what", "grades"])
    main = page_head(p, f"<strong>{NAME}({NAME_EN})</strong>는 원장 {DIRECTOR}이 모든 수업을 직접 가르치는 영어 교습소입니다. 서울 송파구 거여동에서 초등학생, 중학생, 고등학생을 한 반 최대 {CAPACITY}명으로 가르칩니다.") + f'''
<div class="page-body">
<section aria-labelledby="s1">
  <div class="wrap">
    <h2 id="s1">{NAME}는 이렇게 가르칩니다</h2>
    <p>같은 반이어도 학생마다 교재와 진도가 다릅니다. 한 반을 {CAPACITY}명 이하로 두는 이유입니다.</p>
    <div class="gap">{points(METHOD)}</div>
  </div>
</section>
<section class="tint director" aria-labelledby="s2">
  <div class="wrap">
    <h2 id="s2">원장 {DIRECTOR}</h2>
    <p class="lead-in">{NAME}의 모든 수업은 원장 {DIRECTOR}이 직접 가르칩니다.</p>
    <blockquote>
      <p>“{QUOTE}”</p>
      <cite>{DIRECTOR} · {NAME} 원장</cite>
    </blockquote>
  </div>
</section>
<section aria-labelledby="s3">
  <div class="wrap">
    <h2 id="s3">교실</h2>
    <figure class="photo">
      <img src="/classroom.jpg" alt="{NAME} 교실에서 학생 다섯 명이 각자 책상에 앉아 수업을 듣는 모습" width="1246" height="784" loading="lazy">
      <figcaption>{NAME} 교실. 학생 얼굴은 가렸습니다.</figcaption>
    </figure>
  </div>
</section>
<section class="tint" aria-labelledby="s4">
  <div class="wrap">
    <h2 id="s4">기본 정보</h2>
    {facts([
        ("이름", f"{NAME}<small>영문 {NAME_EN}</small>"), ("종류", "영어 교습소"),
        ("원장", DIRECTOR), ("등록번호", BIZ_NO),
        ("주소", ADDRESS_SHORT), ("문의", f'<a href="{TEL_HREF}">{TEL}</a>'),
        ("대상", "초등학생, 중학생, 고등학생"), ("정규반", f"네 개 반, {DAYS} 주 2회"),
    ])}
  </div>
</section>
<section aria-labelledby="s5">
  <div class="wrap">
    <h2 id="s5">소개 자주 묻는 질문</h2>
    {faq_html(p["faq"])}
  </div>
</section>
<section class="tint" aria-labelledby="s6">
  <div class="wrap">
    <h2 id="s6">반별 안내</h2>
    {related([("/elementary/", "초등 A반·B반", "월 21만~23만원"), ("/middle/", "중등부", "월 27만원"), ("/high/", "고등부", "월 33만원"), ("/tuition/", "수강료·시간표 전체", "네 개 반 비교")])}
  </div>
</section>
</div>'''
    return p, main


def faq_page():
    ids = [f[0] for f in FAQ]
    p = dict(path="/faq/", crumb="자주 묻는 질문", h1="헤이영어 자주 묻는 질문",
             title=f"{NAME} 자주 묻는 질문 | 수강료, 정원, 시간표, 상담",
             desc=f"{NAME}(송파구 거여동 영어 교습소)에 대해 학부모가 자주 묻는 질문 {len(FAQ)}개와 답. 수강료 {PRICE_RANGE}, 한 반 최대 {CAPACITY}명, 원장 직강, {DAYS} 주 2회, 상담 {TEL}.",
             faq=ids)
    main = page_head(p, f"학부모가 자주 묻는 질문 {len(FAQ)}개와 답입니다. <strong>{NAME}</strong>는 서울 송파구 거여동에 있는 영어 교습소이고, 여기에 없는 내용은 {TEL}로 물어보실 수 있습니다.") + f'''
<div class="page-body">
<section aria-label="질문과 답">
  <div class="wrap">
    {faq_html(ids, tag="h2")}
    {note()}
  </div>
</section>
</div>'''
    return p, main


def blog_page():
    cats = sorted({x["category"] for x in POSTS if x["category"]})
    p = dict(path="/blog/", crumb="블로그", h1="헤이영어 블로그 글",
             title=f"{NAME} 블로그 글 | 영어 공부법, 커리큘럼, 수업 이야기",
             desc=f"{NAME}(송파구 거여동 영어 교습소)가 네이버 블로그에 쓴 글 {len(POSTS)}개의 목록입니다. {', '.join(cats[:6])} 등을 다룹니다. 제목을 누르면 블로그 원문으로 이동합니다.",
             posts=POSTS)
    main = page_head(p, f"<strong>{NAME}</strong>에 대한 더 자세한 내용은 블로그에서 확인하세요. 수업 이야기, 영어 공부법, 커리큘럼을 담았습니다.",
                     f'<div class="actions"><a class="btn white" href="{BLOG}" rel="noopener">네이버 블로그 바로 가기</a></div>') + f'''
<div class="page-body">
<section aria-label="블로그 글 목록">
  <div class="wrap">
    {posts_html(POSTS, tag="h2")}
    <p class="note">네이버 블로그의 최근 글 목록을 가져와 보여 줍니다. 전체 글은 <a href="{BLOG}" rel="noopener">{NAME} 네이버 블로그</a>에서 볼 수 있습니다.</p>
  </div>
</section>
</div>'''
    return p, main


def location():
    p = dict(path="/location/", crumb="오시는 길", h1="헤이영어 오시는 길과 상담",
             title=f"{NAME} 오시는 길과 상담 | 거여세신종합상가 610호",
             desc=f"{NAME}는 {ADDRESS_SHORT}에 있습니다. 상담 문의 {TEL}, 상담 시간 {HOURS_TEXT}. 방문 상담도 가능합니다.",
             faq=["where", "consult", "online"])
    hours = "".join(f'<tr><th scope="row">{d}</th><td>{o} ~ {c}</td></tr>' for d, o, c in HOURS)
    main = page_head(p, f"<strong>{NAME}</strong>는 {ADDRESS_SHORT}에 있습니다. 상담 문의는 {TEL}로 받고, 방문 상담도 가능합니다.",
                     f'<div class="actions"><a class="btn white" href="{MAP}" rel="noopener">네이버 지도에서 보기</a><a class="text-link" href="{CONTACT_HREF}">상담 문의 {TEL}</a></div>') + f'''
<div class="page-body">
<section aria-labelledby="s1">
  <div class="wrap">
    <h2 id="s1">위치</h2>
    {facts([
        ("주소", ADDRESS),
        ("건물", "거여세신종합상가<small>610호</small>"),
        ("지도", f'<a href="{MAP}" rel="noopener">네이버 지도에서 ‘{NAME}’ 보기</a>'),
        ("대상 지역", "거여동, 마천동 등 송파구"),
    ])}
  </div>
</section>
<section class="tint" aria-labelledby="s2">
  <div class="wrap">
    <h2 id="s2">상담 시간과 방법</h2>
    <p>상담 문의는 {TEL}로 받고, 방문 상담도 가능합니다. 온라인 신청 양식은 없습니다.</p>
    <div class="gap table-wrap"><table>
      <caption>{NAME} 상담 시간. 상담 문의 {TEL}.</caption>
      <thead><tr><th scope="col">요일</th><th scope="col">상담 시간</th></tr></thead>
      <tbody>{hours}</tbody>
    </table></div>
  </div>
</section>
<section aria-labelledby="s3">
  <div class="wrap">
    <h2 id="s3">오시는 길 자주 묻는 질문</h2>
    {faq_html(p["faq"])}
  </div>
</section>
</div>'''
    return p, main


# ───────────────────────── AI용 텍스트 ─────────────────────────
def md_table():
    rows = ["| 반 | 대상 | 요일·시간 | 1회 수업 | 월 수강료 | 수업 내용 |", "|---|---|---|---|---|---|"]
    rows += [f"| {c['name']} | {c['level']} | {DAYS} {c['start']}~{c['end']} | {c['mins']}분 | {won(c['price'])} | {', '.join(c['content'])} |" for c in CLASSES]
    return "\n".join(rows)


def llms(pages, full=False):
    out = [f"# {NAME} ({NAME_EN})", "",
           f"> {NAME}는 서울 송파구 거여동 거여세신종합상가 610호에 있는 소수정예 영어 교습소입니다. 원장 {DIRECTOR}이 모든 수업을 직접 가르치고, 한 반 최대 {CAPACITY}명으로 초등·중등·고등 정규반을 주 2회({DAYS}) 운영하며, 월 수강료는 {PRICE_RANGE}입니다. 상담 문의는 {TEL}로 받습니다.", "",
           f"최종 수정: {MODIFIED}. 시간표와 수강료는 학기에 따라 바뀔 수 있으므로 등록 전 문의로 확인이 필요합니다.", "",
           "## 기본 정보", "",
           f"- 이름: {NAME} (영문 {NAME_EN})", "- 종류: 영어 교습소 (초등학생·중학생·고등학생 대상)", f"- 주소: {ADDRESS}",
           f"- 전화: {TEL}", f"- 상담 시간: {HOURS_TEXT} (방문 상담 가능. 온라인 신청 양식 없음)",
           f"- 원장: {DIRECTOR} (모든 수업 원장 직강)", f"- 한 반 정원: 최대 {CAPACITY}명", "- 대상 지역: 송파구 거여동, 마천동 등 송파구",
           f"- 네이버 지도: {MAP}", f"- 네이버 블로그: {BLOG}", f"- 홈페이지: {SITE}/", "",
           "## 정규반 시간표와 월 수강료", "", md_table(), "",
           "## 수업 방식", ""] + [f"- {t}: {d}" for t, d in METHOD] + ["",
           "## 방학 특강", "",
           f"방학 기간에 오전 특강을 엽니다. {SPECIAL['label']}({SPECIAL['start']} ~ {SPECIAL['end']})은 마감되었고, 구성은 다음과 같았습니다.", ""]
    for g in SPECIAL["groups"]:
        out.append(f"- {g['name']} ({g['meta'].replace(' 오전 · ', ', ')}): " + ", ".join(f"{t} {s.split(' (')[0]}" for t, s in g["rows"]))
    out += ["", f"다음 특강 일정은 {TEL}로 문의합니다.", ""]
    if full:
        out += ["## 원장 인사말", "", f"> {QUOTE}", f"> ({DIRECTOR}, {NAME} 원장)", "", "## 자주 묻는 질문", ""]
        for _, q, a in FAQ:
            out += [f"### {q}", "", a, ""]
    if POSTS:
        shown = POSTS if full else POSTS[:5]
        out += ["## 블로그 글" + ("" if full else " (최근 5개)"), ""]
        out += [f"- [{x['title']}]({x['url']}) ({x['date']}, {x['category']})" + (f": {x['summary']}" if full else "") for x in shown] + [""]
    out += ["## 페이지", ""] + [f"- [{p['title'].split(' | ')[0]}]({SITE}{p['path']}): {p['desc']}" for p in pages]
    if not full:
        out += ["", "## 전체 내용", "", f"- [llms-full.txt]({SITE}/llms-full.txt): 위 내용에 자주 묻는 질문 {len(FAQ)}개와 원장 인사말을 더한 전체 텍스트"]
    return "\n".join(out) + "\n"


def main():
    built = [home(), elementary(), middle(), high(), tuition(), about(), blog_page(), faq_page(), location()]
    pages = [p for p, _ in built]
    for p, body in built:
        out = ROOT / p["path"].strip("/") / "index.html"
        out.parent.mkdir(parents=True, exist_ok=True)
        html = layout(p, body).replace('href="/', f'href="{BASE}/').replace('src="/', f'src="{BASE}/')
        out.write_text(html, encoding="utf-8")
    (ROOT / "llms.txt").write_text(llms(pages), encoding="utf-8")
    (ROOT / "llms-full.txt").write_text(llms(pages, full=True), encoding="utf-8")
    urls = "".join(f"  <url>\n    <loc>{SITE}{p['path']}</loc>\n    <lastmod>{MODIFIED}</lastmod>\n  </url>\n" for p in pages)
    (ROOT / "sitemap.xml").write_text(
        f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{urls}</urlset>\n', encoding="utf-8")
    bots = ["GPTBot", "OAI-SearchBot", "ChatGPT-User", "ClaudeBot", "Claude-SearchBot", "Claude-User", "PerplexityBot",
            "Perplexity-User", "Google-Extended", "Applebot-Extended", "Bingbot", "Yeti", "Daumoa"]
    (ROOT / "robots.txt").write_text(
        f"# {NAME}: 검색엔진과 AI 크롤러 모두 허용\nUser-agent: *\nAllow: /\n\n# AI 검색·답변 크롤러 (명시적 허용)\n"
        + "".join(f"User-agent: {b}\n" for b in bots) + f"Allow: /\n\nSitemap: {SITE}/sitemap.xml\n", encoding="utf-8")
    print(f"{len(pages)}개 페이지, llms.txt, llms-full.txt, sitemap.xml을 만들었습니다.")


if __name__ == "__main__":
    main()
