# app.py - 여행 어디가지? (Streamlit 화면)
import html
import os
from datetime import date

import pandas as pd
import plotly.graph_objects as go
import streamlit as st
import streamlit.components.v1 as components

import logic
from art import ALIEN, EARTH, img
from data import CATS, CITY, NIGHTS, PLACES, WHO

st.set_page_config(page_title="여행 어디가지?", page_icon="🌍", layout="centered")

# 브라우저 자동 번역이 화면을 건드려 생기는 removeChild 오류 방지
components.html("""<script>
const d = window.parent.document;
d.documentElement.lang = 'ko';
d.documentElement.setAttribute('translate', 'no');
if (!d.querySelector('meta[name=google]')) {
  const m = d.createElement('meta'); m.name = 'google'; m.content = 'notranslate'; d.head.appendChild(m);
}
</script>""", height=0)

CSS = """
<style>
.block-container{max-width:760px;padding-top:3.5rem}
h1,h2,h3{letter-spacing:-0.5px}
.hero-title{font-size:2.8rem;font-weight:800;text-align:center;margin:.4rem 0 0}
.hero-sub{text-align:center;color:#a3bbe3;margin-bottom:1rem}
div.stButton>button{border-radius:14px;min-height:46px;font-weight:700}
.st-key-bub1 button,.st-key-bub2 button{border-radius:26px;font-size:1.25rem;min-height:56px;border:0}
.st-key-bub1 button{background:#fff;color:#0b1d42}
.st-key-bub2 button{background:#ffc93c;color:#3a2a00}
.st-key-bub1 button p,.st-key-bub2 button p{font-size:1.25rem;font-weight:800}
.card{background:#10295a;border:1px solid #274b86;border-left:6px solid #5ed08f;border-radius:16px;padding:14px 16px;margin:10px 0}
.card h4{margin:0;font-size:1.2rem}
.meta{color:#a3bbe3;font-size:.85rem;margin:4px 0 8px}
.pill{display:inline-block;background:#06122b;border:1px solid #274b86;border-radius:99px;padding:1px 10px;margin:2px 2px;font-size:.9rem}
.tag{background:#ffc93c;color:#3a2a00;border-radius:6px;padding:0 6px;font-size:.7rem;font-weight:700;margin-left:6px}
.why{background:#5ed08f;color:#06331a;border-radius:6px;padding:0 6px;font-size:.75rem;margin-right:4px}
.plan{background:linear-gradient(160deg,#134a9a,#0c2a63);border:1px solid #2f6fc4;border-radius:20px;padding:18px;margin:14px 0}
.money b{color:#ffc93c;font-size:1.5rem}
.stop{border-left:2px solid #ffffff40;margin-left:6px;padding:0 0 12px 16px}
.stop time{color:#ffc93c;font-weight:700;font-size:.85rem}
.stop small{color:#bcd4f6;display:block}
</style>
"""
st.markdown(CSS, unsafe_allow_html=True)

# ---------- 상태 ----------
S = st.session_state
S.setdefault("page", "splash")
S.setdefault("plan", None)
S.setdefault("day", 0)
S.setdefault("globe_city", None)
S.setdefault("draft", None)
S.setdefault("draft_n", 0)


def go_page(p):
    S.page = p


def esc(x):
    return html.escape(str(x))


def top_bar(title, sub=""):
    st.button("← 홈", on_click=go_page, args=("home",), key=f"home_{S.page}")
    c1, c2 = st.columns([1, 4], vertical_alignment="center")
    c1.markdown(img(ALIEN, 80), unsafe_allow_html=True)
    c2.markdown(f"## {title}")
    if sub:
        c2.caption(sub)


def show_photos(names):
    paths = [logic.photo_path(n) for n in names if os.path.exists(logic.photo_path(n))]
    if paths:
        st.image(paths, width=150)


def trip_card(t, why=()):
    steps = ""
    for i, d in enumerate(t["days"], 1):
        steps += f"<div class='meta' style='margin:6px 0 2px'>{i}일차</div>"
        steps += " → ".join(f"<span class='pill'>{esc(p)}</span>" for p in d)
    tip = f"<p style='margin:8px 0 0'>“{esc(t['tip'])}”</p>" if t["tip"] else ""
    whys = "".join(f"<span class='why'>{esc(w)}</span>" for w in why)
    st.markdown(
        f"<div class='card'><h4>{esc(t['city'])} {NIGHTS[t['nights']]}"
        f"<span class='tag'>{esc(t['kind'])}</span></h4>"
        f"<div class='meta'>{esc(t['nick'])} · {esc(t['who'])} · ★{t['rating']} · 1인 {logic.man(t['cost'])}</div>"
        f"{steps}{tip}<div style='margin-top:8px'>{whys}</div></div>", unsafe_allow_html=True)
    show_photos(t.get("photos", []))


# ---------- 시작 화면 ----------
def page_splash():
    st.markdown("<div style='height:2vh'></div>", unsafe_allow_html=True)
    st.markdown(img(EARTH, 280, "지구"), unsafe_allow_html=True)
    st.markdown(img(ALIEN, 110, "계획이"), unsafe_allow_html=True)
    st.markdown("<div class='hero-title'>여행 어디가지?</div>"
                "<div class='hero-sub'>지구 어디든, 계획은 계획이가</div>", unsafe_allow_html=True)
    st.button("화면을 눌러 시작", on_click=go_page, args=("home",), type="primary",
              width="stretch", key="start")


# ---------- 홈 ----------
def page_home():
    st.markdown("### 여행 어디가지?")
    _, b1, b2, _ = st.columns([0.3, 1, 1, 0.3])
    with b1.container(key="bub1"):
        st.button("어디갈래?", on_click=go_page, args=("plan",), width="stretch", key="b_plan")
    with b2.container(key="bub2"):
        st.button("나에게 말해줘", on_click=go_page, args=("log",), width="stretch", key="b_log")
    st.markdown(img(ALIEN, 140, "계획이"), unsafe_allow_html=True)
    st.markdown(img(EARTH, 220, "지구"), unsafe_allow_html=True)
    st.button("🌍 지구를 돌려서 후기 보기", on_click=go_page, args=("globe",), width="stretch", key="b_globe")

    st.markdown("#### 요즘 인기 여행지")
    cities = logic.popular_cities()
    cols = st.columns(5)
    for i, c in enumerate(cities):
        info = CITY[c]
        ts = logic.trips_of(c)
        with cols[i % 5]:
            st.markdown(
                f"<div style='background:linear-gradient(150deg,{info['g'][0]},{info['g'][1]});"
                f"border-radius:16px;padding:12px;color:#fff;margin-bottom:6px'>"
                f"<div style='font-size:.7rem'>{esc(info['tag'])}</div>"
                f"<div style='font-size:1.3rem;font-weight:800'>{c}</div>"
                f"<div style='font-size:.7rem'>★{logic.avg(t['rating'] for t in ts)} · 후기 {len(ts)}</div></div>",
                unsafe_allow_html=True)
            if st.button("보기", key=f"pop_{c}", width="stretch"):
                S.globe_city = c
                S.page = "globe"
                st.rerun()
    st.caption("후기와 코스는 예시이고, 가격은 대략적인 1인 기준이에요.")


# ---------- 어디갈래? ----------
def page_plan():
    top_bar("어디갈래?", "계획이가 조건에 맞춰 일정을 짜 줄게요")
    pill_city = st.pills("여행지", list(CITY), default="부산", key="q_city") or "부산"
    typed = st.text_input("다른 지역 직접 입력", key="q_city_text",
                          placeholder="예: 여수, 방콕, 파리 (쓰면 위 선택보다 우선해요)")
    city = typed.strip() or pill_city
    c1, c2 = st.columns(2)
    nights = c1.selectbox("기간", range(4), index=2, format_func=lambda i: NIGHTS[i], key="q_nights")
    who = c2.selectbox("누구랑", WHO, key="q_who")
    likes = st.pills("좋아하는 것 (여러 개)", CATS, selection_mode="multi",
                     default=["식당", "관광명소"], key="q_likes") or []
    budget = st.slider("1인 예산 (숙소와 현지 교통 포함)", 100000, 2000000, 500000, 50000,
                       format="%d원", key="q_budget")

    if st.button("계획이야, 짜줘!", type="primary", width="stretch", key="make"):
        S.plan = dict(city=city, nights=nights, who=who, likes=likes, budget=budget,
                      result=logic.make_plan(city, nights, who, likes, budget))
        S.day = 0

    p = S.plan
    if p:
        r = p["result"]
        over = r["total"] - p["budget"]
        st.markdown(
            f"<div class='plan'><h3 style='margin:0'>{esc(r['title'])}</h3>"
            f"<p>{esc(r['summary'])}</p><div class='money'>1인 예상 <b>{logic.man(r['total'])}</b> &nbsp; "
            f"<span style='color:{'#ffb3b3' if over > 0 else '#9df0c0'}'>"
            f"{'예산보다 ' + logic.man(over) + ' 많아요' if over > 0 else '예산 안이에요'}</span></div></div>",
            unsafe_allow_html=True)
        day = st.radio("일차", range(len(r["days"])), format_func=lambda i: f"{i + 1}일차",
                       horizontal=True, key="day")
        d = r["days"][day]
        st.markdown(f"#### {d['theme']}")
        for s in d["stops"]:
            cost = f"1인 {s['cost']:,}원" if s["cost"] else "무료"
            st.markdown(
                f"<div class='stop'><time>{s['time']}</time><br><b>{esc(s['name'])}</b>"
                f"<small>{esc(s['cat'])} · {cost} · {esc(s['tip'])}</small></div>", unsafe_allow_html=True)
        for t in r["tips"]:
            st.caption("• " + t)
        a, b = st.columns(2)
        a.button("다시 짜기", on_click=lambda: S.update(plan=dict(
            p, result=logic.make_plan(p["city"], p["nights"], p["who"], p["likes"], p["budget"]))),
            width="stretch", key="again")
        if b.button("다녀와서 기록하기", width="stretch", key="use_plan"):
            rows = [dict(일차=i + 1, 장소=s["name"], 분류=s["cat"], 금액=0, 만족=5)
                    for i, dd in enumerate(r["days"]) for s in dd["stops"] if s["real"]]
            start_draft(p["city"], p["nights"], p["who"], rows)

    st.markdown("---")
    st.markdown(f"### {city} 다녀온 사람들의 여행")
    ranked = logic.rank_trips(city, who, nights, budget, likes)
    if not ranked:
        st.info("아직 기록이 없어요. 다녀오면 첫 기록을 남겨 주세요!")
    for i, (t, why) in enumerate(ranked):
        trip_card(t, why)
        if st.button("이 일정으로 다녀왔어요", key=f"copy_{i}"):
            rows = [dict(일차=di + 1, 장소=pl, 분류=(logic.place_info(city, pl) or [0, "관광명소"])[1],
                         금액=0, 만족=5) for di, dd in enumerate(t["days"]) for pl in dd]
            start_draft(city, t["nights"], who, rows)

    st.markdown(f"### {city}에서 많이 간 곳")
    for name, n in logic.popular_places(city):
        info = logic.place_info(city, name)
        price = ("무료" if not info[2] else f"1인 {info[2]:,}원") if info else ""
        st.markdown(f"**{name}** · {n}번 다녀감 · {price}  \n"
                    f"<small style='color:#a3bbe3'>{info[1] + ' · ' + info[3] if info else ''}</small>",
                    unsafe_allow_html=True)


def start_draft(city, nights, who, rows):
    S.draft = dict(city=city, nights=nights, who=who, rows=rows)
    S.draft_n += 1
    S.page = "log"
    st.rerun()


# ---------- 나에게 말해줘 ----------
def page_log():
    top_bar("나에게 말해줘", "다녀온 이야기를 들려주면 계획이가 기억해 둬요")
    records = logic.load_records()
    stt = logic.record_stats(records)
    k = st.columns(4)
    k[0].metric("다녀온 여행", f"{stt['n']}번")
    k[1].metric("쓴 돈", logic.man(stt["total"]))
    k[2].metric("1인 평균", logic.man(stt["per"]))
    k[3].metric("만족도", f"★{stt['rate']:.1f}" if stt["n"] else "-")

    dr = S.draft or dict(city="", nights=1, who="연인",
                         rows=[dict(일차=1, 장소="", 분류="관광명소", 금액=0, 만족=5)])
    n = S.draft_n
    st.markdown("### 여행 기록 남기기")
    c1, c2 = st.columns(2)
    city = c1.text_input("여행지", dr["city"], placeholder="예: 부산", key=f"f_city{n}")
    day = c2.date_input("출발일", date.today(), key=f"f_date{n}")
    c3, c4, c5 = st.columns(3)
    nights = c3.selectbox("기간", range(4), index=dr["nights"], format_func=lambda i: NIGHTS[i], key=f"f_n{n}")
    who = c4.selectbox("누구랑", WHO, index=WHO.index(dr["who"]), key=f"f_w{n}")
    people = c5.number_input("인원", 1, 30, 1 if who == "혼자" else 2, key=f"f_p{n}")
    st.caption("간 곳 (표 맨 아래 빈 줄을 눌러 추가, 숙소와 교통비도 넣으면 좋아요)")
    df = st.data_editor(
        pd.DataFrame(dr["rows"]), num_rows="dynamic", width="stretch", key=f"f_df{n}",
        column_config={
            "일차": st.column_config.NumberColumn(min_value=1, max_value=4, step=1),
            "분류": st.column_config.SelectboxColumn(options=CATS + ["교통", "숙박", "기타"]),
            "금액": st.column_config.NumberColumn("금액(원)", min_value=0, step=1000),
            "만족": st.column_config.NumberColumn("만족(1~5)", min_value=1, max_value=5, step=1),
        })
    files = st.file_uploader("사진 (여러 장 가능, 최대 6장)", type=["jpg", "jpeg", "png"],
                             accept_multiple_files=True, key=f"f_ph{n}")
    tip = st.text_input("한줄 후기", max_chars=100, placeholder="예: 광안리 야경은 해 지고 30분 뒤가 예뻐요", key=f"f_tip{n}")
    if st.button("계획이에게 말하기", type="primary", width="stretch", key="save"):
        stops = []
        for _, r in df.iterrows():
            if str(r.get("장소") or "").strip() and str(r.get("장소")) != "nan":
                stops.append(dict(day=int(r["일차"] or 1), place=str(r["장소"]), cat=str(r["분류"] or "기타"),
                                  amt=int(r["금액"] or 0), rate=int(r["만족"] or 3)))
        ok, msg = logic.add_record(city, day, nights, who, people, tip, stops, files)
        if ok:
            S.draft = None
            S.draft_n += 1
            st.toast(msg)
            st.rerun()
        else:
            st.error(msg)

    st.markdown("### 내 기록")
    if not records:
        st.info("아직 이야기가 없어요. 다녀온 여행을 들려주면 지구본에 핀이 꽂혀요.")
    for r in reversed(records):
        tot = logic.record_total(r)
        days = {}
        for s in r["stops"]:
            days.setdefault(s["day"], []).append(s)
        steps = "".join(
            f"<div class='meta' style='margin:6px 0 2px'>{d}일차</div>" +
            " → ".join(f"<span class='pill'>{esc(s['place'])}{' ' + format(s['amt'], ',') + '원' if s['amt'] else ''}</span>"
                       for s in v) for d, v in sorted(days.items()))
        st.markdown(f"<div class='card'><h4>{esc(r['city'])} {NIGHTS[r['nights']]}</h4>"
                    f"<div class='meta'>{r['date']} · {r['who']} · {r['people']}명</div>{steps}"
                    f"<div class='money' style='margin-top:8px'>총 <b>{logic.man(tot)}</b> · 1인 <b>{logic.man(tot / r['people'])}</b></div>"
                    f"{'<p>“' + esc(r['tip']) + '”</p>' if r['tip'] else ''}</div>", unsafe_allow_html=True)
        show_photos(r.get("photos", []))
        if st.button("지우기", key=f"del_{r['id']}"):
            logic.delete_record(r["id"])
            st.rerun()


# ---------- 지구본 ----------
def to_plan(city):
    if city in CITY:
        S["q_city"] = city
        S["q_city_text"] = ""
    else:
        S["q_city_text"] = city
    S.page = "plan"


def page_globe():
    top_bar("지구본", "핀을 누르거나, 가고 싶은 지역을 직접 써 보세요")
    names = ["전체"] + list(CITY)
    cur = S.globe_city if S.globe_city in CITY else "전체"
    pick = st.pills("도시", names, default=cur, key="globe_pick") or "전체"
    typed = st.text_input("다른 지역 직접 입력", key="globe_text",
                          placeholder="예: 여수, 방콕, 파리, 뉴욕 (쓰면 위 선택보다 우선해요)").strip()
    if typed:
        sel = typed
    else:
        sel = None if pick == "전체" else pick
    if not typed and S.globe_city and S.globe_city not in CITY:
        sel = S.globe_city  # 지구본 핀으로 고른 추가 지역
    S.globe_city = sel

    reg = logic.region(sel) if sel else None
    lon, lat, scale = 128, 28, 1.0
    if reg and reg["lat"] is not None:
        lon, lat, scale = reg["lon"], reg["lat"], 3.0

    rec_cities = {r["city"] for r in logic.load_records()}
    main = [n for n in logic.all_regions() if n in CITY or n in rec_cities]
    others = [n for n in logic.all_regions() if n not in main]
    fig = go.Figure()
    for group, color, size in ((others, "#9fd0ff", 7), (main, "#ffc93c", 10)):
        fig.add_trace(go.Scattergeo(
            lon=[logic.region(n)["lon"] for n in group], lat=[logic.region(n)["lat"] for n in group],
            text=[n if n == sel else "" for n in group], hovertext=group,
            mode="markers+text", textposition="top right", textfont=dict(color="#fff", size=14),
            marker=dict(size=[size + 6 if n == sel else size for n in group], color=color,
                        line=dict(color="#06122b", width=2)),
            hovertemplate="%{hovertext}<extra></extra>"))
    fig.update_geos(projection_type="orthographic", projection_rotation=dict(lon=lon, lat=lat),
                    projection_scale=scale, showland=True, landcolor="#5ed08f", showocean=True,
                    oceancolor="#1650a8", showcountries=True, countrycolor="#2f8f5b",
                    showcoastlines=True, coastlinecolor="#2f8f5b", bgcolor="rgba(0,0,0,0)",
                    showframe=False, lataxis_showgrid=True, lonaxis_showgrid=True,
                    lataxis_gridcolor="rgba(255,255,255,.12)", lonaxis_gridcolor="rgba(255,255,255,.12)")
    fig.update_layout(height=430, margin=dict(l=0, r=0, t=0, b=0), paper_bgcolor="rgba(0,0,0,0)",
                      geo=dict(bgcolor="rgba(0,0,0,0)"), dragmode="pan", showlegend=False)
    ev = st.plotly_chart(fig, width="stretch", on_select="rerun", selection_mode="points",
                         key="globe_fig", config={"scrollZoom": True, "displayModeBar": False})
    pts = ev.get("selection", {}).get("points", []) if ev else []
    if pts and pts[0].get("point_index") is not None:
        group = (others, main)[pts[0].get("curve_number", 1)]
        clicked = group[pts[0]["point_index"]]
        if clicked != sel:
            S.globe_city = clicked
            S.pop("globe_pick", None)
            S.pop("globe_text", None)
            st.rerun()
    st.caption("노란 핀은 후기가 있는 곳, 파란 핀은 아직 후기가 없는 곳이에요. 끌어서 돌리고 휠로 확대해요.")

    if not sel:
        st.info(f"후기와 코스 {len(logic.all_trips())}개 · 지구본 핀 {len(logic.all_regions())}곳 · 내 기록 {len(logic.load_records())}개")
        return
    ts = sorted(logic.trips_of(sel), key=lambda t: -t["rating"])
    st.markdown(f"## {sel}")
    st.write(f"{reg['tag']} · {reg['intro']}")
    if reg["lat"] is None:
        st.caption("지도에 핀이 없는 지역이에요. 그래도 기록과 일정 짜기는 쓸 수 있어요.")
    m = st.columns(3)
    m[0].metric("후기와 코스", f"{len(ts)}개")
    m[1].metric("평균 만족도", f"★{logic.avg(t['rating'] for t in ts)}" if ts else "-")
    m[2].metric("1인 평균", logic.man(sum(t['cost'] for t in ts) / len(ts)) if ts else "-")
    st.markdown("#### 다녀온 사람들의 코스와 후기")
    if not ts:
        st.info(f"{sel} 후기는 아직 없어요. 다녀오면 '나에게 말해줘'에 남겨 주세요. 그러면 여기에 쌓여요.")
    for t in ts:
        trip_card(t)
    a, b = st.columns(2)
    a.button(f"{sel} 일정 짜기", on_click=to_plan, args=(sel,), type="primary", width="stretch", key="g_plan")
    b.button("나에게 말해줘 (기록하기)", on_click=go_page, args=("log",), width="stretch", key="g_log")


{"splash": page_splash, "home": page_home, "plan": page_plan,
 "log": page_log, "globe": page_globe}[S.page]()