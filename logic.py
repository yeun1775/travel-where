# logic.py - 추천, 일정 생성, 기록 저장 (화면과 분리한 함수들)
import json, os, random, uuid
from PIL import Image
from data import CITY, EXTRA, PLACES, SAMPLE_TRIPS, NIGHTS

BASE = os.path.dirname(os.path.abspath(__file__))
RECORD_FILE = os.path.join(BASE, "records.json")
PHOTO_DIR = os.path.join(BASE, "photos")
DAY_CATS = ["관광명소", "자연·산책", "액티비티", "쇼핑", "온천·휴식", "카페"]
SHORT = {"식당": "맛집", "카페": "카페", "관광명소": "명소", "자연·산책": "산책",
         "야경": "야경", "액티비티": "놀거리", "쇼핑": "쇼핑", "온천·휴식": "휴식"}


# ---------- 내 기록 (records.json) ----------
def load_records():
    if not os.path.exists(RECORD_FILE):
        return []
    try:
        with open(RECORD_FILE, encoding="utf-8") as f:
            return json.load(f)
    except (json.JSONDecodeError, OSError):
        return []


def _save(records):
    with open(RECORD_FILE, "w", encoding="utf-8") as f:
        json.dump(records, f, ensure_ascii=False, indent=2)


def save_photos(files, limit=6):
    """올린 사진을 줄여서 photos 폴더에 저장하고 파일 이름 목록을 돌려줘요."""
    os.makedirs(PHOTO_DIR, exist_ok=True)
    names = []
    for f in list(files or [])[:limit]:
        try:
            im = Image.open(f).convert("RGB")
        except Exception:
            continue
        im.thumbnail((1000, 1000))
        name = uuid.uuid4().hex[:10] + ".jpg"
        im.save(os.path.join(PHOTO_DIR, name), quality=85)
        names.append(name)
    return names


def photo_path(name):
    return os.path.join(PHOTO_DIR, name)


def add_record(city, date, nights, who, people, tip, stops, files=None):
    """stops: [{day, place, cat, amt, rate}] -> (성공여부, 메시지)"""
    city = city.strip()
    stops = [s for s in stops if s["place"].strip()]
    if not city:
        return False, "여행지를 적어 주세요."
    if not stops:
        return False, "간 곳을 하나 이상 적어 주세요."
    rec = dict(id=uuid.uuid4().hex[:8], city=city, date=str(date), nights=int(nights),
               who=who, people=max(1, int(people)), tip=tip.strip(), stops=stops,
               photos=save_photos(files))
    records = load_records()
    records.append(rec)
    _save(records)
    return True, "계획이가 기억해 뒀어요!"


def delete_record(rec_id):
    records = load_records()
    for r in records:
        if r["id"] == rec_id:
            for name in r.get("photos", []):
                try:
                    os.remove(photo_path(name))
                except OSError:
                    pass
    _save([r for r in records if r["id"] != rec_id])


def record_total(rec):
    return sum(s["amt"] for s in rec["stops"])


def record_stats(records):
    if not records:
        return dict(n=0, total=0, per=0, rate=0)
    total = sum(record_total(r) for r in records)
    per = sum(record_total(r) / r["people"] for r in records) / len(records)
    rates = [s["rate"] for r in records for s in r["stops"]]
    return dict(n=len(records), total=total, per=per, rate=sum(rates) / len(rates))


# ---------- 모든 여행 (예시 + 내 기록) ----------
def all_trips():
    trips = list(SAMPLE_TRIPS)
    for r in load_records():
        days = []
        for s in r["stops"]:
            while len(days) < s["day"]:
                days.append([])
            days[s["day"] - 1].append(s["place"])
        rates = [s["rate"] for s in r["stops"]]
        trips.append(dict(city=r["city"], nick="나", who=r["who"], nights=r["nights"],
                          rating=round(sum(rates) / len(rates), 1),
                          cost=record_total(r) / r["people"], tip=r["tip"],
                          date=r["date"], days=days, kind="내 기록",
                          photos=r.get("photos", [])))
    return trips


def trips_of(city):
    return [t for t in all_trips() if t["city"] == city]


# ---------- 지역 (기본 10곳 + 추가 지역 + 직접 입력) ----------
def region(name):
    """어떤 이름이든 지역 정보를 돌려줘요. 모르는 지역이면 lat/lon이 None이에요."""
    name = name.strip()
    if name in CITY:
        return dict(CITY[name], known=True)
    base = dict(lat=None, lon=None, jp=1, tag="장소 데이터 준비 중", stay="중심가", known=False,
                g=["#6b7bb8", "#2a3566"],
                intro="아직 추천 장소 데이터가 없어요. 일정은 틀만 짜 주고, 다녀온 기록이 쌓이면 코스가 보여요.")
    if name in EXTRA:
        lat, lon, kind = EXTRA[name]
        base.update(lat=lat, lon=lon, jp=0 if kind == "kr" else 1)
    return base


def all_regions():
    """지구본에 핀을 꽂을 지역 이름들 (기본 + 추가)"""
    return list(CITY) + list(EXTRA)


def place_info(city, name):
    for p in PLACES.get(city, []):
        if p[0] == name:
            return p
    return None


def avg(nums):
    nums = list(nums)
    return round(sum(nums) / len(nums), 1) if nums else 0.0


def popular_cities():
    return sorted(CITY, key=lambda c: -len(trips_of(c)))


def popular_places(city, top=8):
    count = {}
    for t in trips_of(city):
        for d in t["days"]:
            for p in d:
                count[p] = count.get(p, 0) + 1
    return sorted(count.items(), key=lambda x: -x[1])[:top]


# ---------- 다녀온 사람들의 여행 순위 ----------
def rank_trips(city, who, nights, budget, likes, top=4):
    ranked = []
    for t in trips_of(city):
        score = t["rating"] * 2
        why = []
        if t["who"] == who:
            score += 5
            why.append(f"{who}랑 다녀옴")
        gap = abs(t["nights"] - nights)
        score -= gap * 2
        if gap == 0:
            why.append("같은 기간")
        if t["cost"] <= budget:
            score += 3
            why.append("예산 안")
        else:
            score -= 5 * min(2, (t["cost"] - budget) / budget)
        hit = 0
        for d in t["days"]:
            for p in d:
                info = place_info(city, p)
                if info and info[1] in likes:
                    hit += 1
        if hit:
            score += min(4, hit)
            why.append(f"취향 맞는 곳 {hit}곳")
        ranked.append((score, t, why))
    ranked.sort(key=lambda x: -x[0])
    return [(t, why) for _, t, why in ranked[:top]]


# ---------- 일정 만들기 ----------
def make_plan(city, nights, who, likes, budget):
    c = region(city)
    pool = [dict(name=p[0], cat=p[1], cost=p[2], tip=p[3], real=True) for p in PLACES.get(city, [])]
    days = nights + 1
    used = set()

    def pick(kind):
        def ok(p):
            if p["name"] in used:
                return False
            if kind == "meal":
                return p["cat"] == "식당"
            if kind == "night":
                return p["cat"] == "야경"
            return p["cat"] in DAY_CATS
        cand = [p for p in pool if ok(p)]
        if not cand and kind == "night":
            cand = [p for p in pool if p["name"] not in used and p["cat"] == "카페"]
        if not cand:
            if kind == "meal":
                return dict(name="숙소 근처 현지 식당", cat="식당", cost=15000, real=False,
                            tip="동네 사람들이 줄 서는 곳을 찾아 보세요")
            if kind == "night":
                return dict(name="숙소 근처 산책", cat="자연·산책", cost=0, real=False,
                            tip="가볍게 야경을 즐겨 보세요")
            return dict(name=f"{city} 자유 시간", cat="자유", cost=0, real=False,
                        tip="골목을 걸으며 마음에 드는 곳을 찾아 보세요")
        cand.sort(key=lambda p: -((3 if p["cat"] in likes else 0) + random.random()))
        used.add(cand[0]["name"])
        return cand[0]

    out = []
    for d in range(days):
        last = days > 1 and d == days - 1
        slots = [("10:00", "day"), ("12:30", "meal"), ("15:00", "day")]
        if not last:
            slots += [("18:30", "meal"), ("20:30", "night")]
        stops = [dict(time=t, **pick(k)) for t, k in slots]
        cnt = {}
        for s in stops:
            if s["cat"] in SHORT and s["cat"] != "식당":
                cnt[s["cat"]] = cnt.get(s["cat"], 0) + 1
        top = max(cnt, key=cnt.get) if cnt else None
        prefix = "도착해서 " if d == 0 else ("마무리, " if last else "")
        out.append(dict(theme=f"{prefix}{SHORT[top] if top else '산책'} 중심의 하루", stops=stops))

    per_day = budget / days
    jp = c["jp"]
    low, mid = (150000, 260000) if jp else (120000, 220000)
    lv = 0 if per_day < low else (1 if per_day < mid else 2)
    stay = ([60000, 90000, 130000] if jp else [40000, 60000, 90000])[lv]
    local = 12000 if jp else 15000
    places_sum = sum(s["cost"] for d in out for s in d["stops"])
    total = places_sum + nights * stay + days * local
    tips = []
    for d in out:
        for s in d["stops"]:
            if s["real"] and s["tip"] and len(tips) < 2:
                tips.append(f"{s['name']}: {s['tip']}")
    tips.append("왕복 교통(항공, KTX 등)은 예상 금액에 넣지 않았어요")
    note = "" if c["known"] else "이 지역은 장소 데이터가 없어서 일정을 틀로만 짰어요. "
    summary = note + (f"숙소는 {c['stay']} 근처가 편해요. " if nights else "") + \
        (f"고른 취향({', '.join(likes)})을 먼저 넣어 짰어요." if likes else "취향을 고르면 더 잘 맞아요.")
    return dict(title=f"{city} {NIGHTS[nights]} {who} 여행", summary=summary,
                total=total, days=out, tips=tips)


def man(n):
    n = round(n)
    return f"{round(n / 10000, 1):g}만원" if n >= 10000 else f"{n:,}원"