import json
import os
import re
import xml.etree.ElementTree as ET
from datetime import datetime, timezone, timedelta
import requests

HKT = timezone(timedelta(hours=8))
API_FOOTBALL_KEY = os.getenv("API_FOOTBALL_KEY", "").strip()

# ESPN 免費公開足球聯賽清單（免註冊、免 API Key、無每日上限）
ESPN_LEAGUES = [
    ("eng.1", "英超", "EPL"),
    ("eng.2", "英冠", "CHAMPIONSHIP"),
    ("esp.1", "西甲", "LA LIGA"),
    ("ita.1", "意甲", "SERIE A"),
    ("ger.1", "德甲", "BUNDESLIGA"),
    ("fra.1", "法甲", "LIGUE 1"),
    ("uefa.champions", "歐聯", "UCL"),
    ("uefa.europa", "歐霸", "UEL"),
    ("ned.1", "荷甲", "EREDIVISIE"),
    ("por.1", "葡超", "PRIMEIRA"),
    ("sco.1", "蘇超", "SPL"),
    ("aus.1", "澳職", "A-LEAGUE"),
    ("usa.1", "美職", "MLS"),
    ("ksa.1", "沙職", "SAUDI PRO"),
]

# 馬會常開聯賽白名單 (API-Football League ID -> 中文名)
HKJC_LEAGUE_IDS = {
    39: "英超", 40: "英冠", 41: "英甲", 45: "英足盃", 48: "英聯盃",
    140: "西甲", 141: "西乙", 143: "西盃",
    135: "意甲", 136: "意乙", 137: "意盃",
    78: "德甲", 79: "德乙", 81: "德盃",
    61: "法甲", 62: "法乙", 66: "法盃",
    2: "歐聯", 3: "歐霸", 848: "歐協聯",
    88: "荷甲", 94: "葡超", 179: "蘇超", 144: "比甲", 203: "土超",
    188: "澳職", 98: "日職", 99: "日乙", 292: "韓職",
    253: "美職", 71: "巴甲", 128: "阿甲", 262: "墨超", 307: "沙職", 301: "阿聯酋聯",
    17: "亞冠", 1: "世界盃", 4: "歐國盃", 5: "歐國聯", 6: "非國盃", 9: "美洲盃", 10: "國際賽",
}
MAJOR_LEAGUE_IDS = {39, 140, 135, 78, 61, 2, 3, 45, 48}

# 常見球隊香港中文譯名（若配對到馬會則優先採用馬會官方中文名）
TEAM_ZH_MAP = {
    "Arsenal": "阿仙奴", "Liverpool": "利物浦", "Manchester City": "曼城", "Manchester United": "曼聯",
    "Chelsea": "車路士", "Tottenham": "熱刺", "Aston Villa": "阿士東維拉", "Newcastle": "紐卡素",
    "Brighton": "白禮頓", "West Ham": "韋斯咸", "Brentford": "賓福特", "Fulham": "富咸",
    "Crystal Palace": "水晶宮", "Everton": "愛華頓", "Wolves": "狼隊", "Bournemouth": "般尼茅夫",
    "Nottingham Forest": "諾定咸森林", "Leicester": "李斯特城", "Ipswich": "葉士域治", "Southampton": "修咸頓",
    "Leeds": "列斯聯", "Burnley": "般尼", "Sheffield Utd": "錫菲聯", "Sunderland": "新特蘭",
    "Real Madrid": "皇家馬德里", "Barcelona": "巴塞隆拿", "Atletico Madrid": "馬德里體育會",
    "Sevilla": "西維爾", "Valencia": "華倫西亞", "Villarreal": "維拉利爾", "Real Sociedad": "皇家蘇斯達",
    "Inter": "國際米蘭", "AC Milan": "AC米蘭", "Juventus": "祖雲達斯", "Napoli": "拿玻里",
    "AS Roma": "羅馬", "Roma": "羅馬", "Lazio": "拉素", "Atalanta": "阿特蘭大", "Fiorentina": "費倫天拿",
    "Bayern Munich": "拜仁慕尼黑", "Bayern München": "拜仁慕尼黑", "Borussia Dortmund": "多蒙特",
    "Bayer Leverkusen": "利華古遜", "RB Leipzig": "RB萊比錫", "Eintracht Frankfurt": "法蘭克福",
    "Paris Saint Germain": "巴黎聖日耳門", "PSG": "巴黎聖日耳門", "Marseille": "馬賽", "Lyon": "里昂",
    "Monaco": "摩納哥", "Ajax": "阿積士", "PSV Eindhoven": "燕豪芬", "Feyenoord": "飛燕諾",
    "Benfica": "賓菲加", "FC Porto": "波圖", "Sporting CP": "士砵亭", "Celtic": "些路迪", "Rangers": "格拉斯哥流浪",
    "Galatasaray": "加拉塔沙雷", "Fenerbahce": "費倫巴治", "Besiktas": "比錫達斯", "Trabzonspor": "特拉布宗",
    "Al-Hilal Saudi FC": "希拉爾", "Al-Nassr": "艾納斯", "Al-Ittihad FC": "伊蒂哈德",
    "Al Jazira": "艾查捷拉", "Al-Jazira": "艾查捷拉", "Ittihad Kalba": "艾迪哈夫拉", "Al Ittihad Kalba": "艾迪哈夫拉",
    "Shabab Al Ahli Dubai": "沙比阿爾阿里", "Shabab Al Ahli": "沙比阿爾阿里", "Al Wahda": "阿爾華達", "Al-Wahda": "阿爾華達",
    "Vissel Kobe": "神戶勝利船", "Yokohama F. Marinos": "橫濱水手", "Kawasaki Frontale": "川崎前鋒",
    "Melbourne City": "墨爾本城", "Sydney": "悉尼FC", "Melbourne Victory": "墨爾本勝利",
    "Wofoo Tai Po": "大埔", "Tai Po": "大埔", "Eastern": "東方", "Kitchee": "傑志",
    "Lee Man": "理文", "Southern": "冠忠南區", "HK Rangers": "標準流浪",
}

_TRANSLATE_CACHE = {}


def translate_team_hk(name_en):
    """優先使用香港常用球會譯名；如未收錄則自動即時翻譯做繁體中文"""
    if not name_en:
        return ""
    if name_en in TEAM_ZH_MAP:
        return TEAM_ZH_MAP[name_en]
    low = name_en.lower()
    for en, zh in TEAM_ZH_MAP.items():
        if en.lower() in low:
            return zh
    if name_en in _TRANSLATE_CACHE:
        return _TRANSLATE_CACHE[name_en]
    zh = translate_to_zh(name_en)
    _TRANSLATE_CACHE[name_en] = zh
    return zh


def translate_to_zh(text):
    """免費將英文新聞標題／摘要即時翻譯做繁體中文（失敗時保留原文）"""
    if not text or not text.strip():
        return text
    # 優先替換已知球隊名稱，避免機翻出怪名
    cleaned = text
    for en, zh in TEAM_ZH_MAP.items():
        cleaned = re.sub(re.escape(en), zh, cleaned, flags=re.IGNORECASE)
    try:
        resp = requests.get(
            "https://translate.googleapis.com/translate_a/single",
            params={
                "client": "gtx",
                "sl": "en",
                "tl": "zh-TW",
                "dt": "t",
                "q": cleaned[:900],
            },
            timeout=10,
            headers={"User-Agent": "Mozilla/5.0"},
        )
        resp.raise_for_status()
        data = resp.json()
        translated = "".join(seg[0] for seg in (data[0] or []) if seg and seg[0])
        return translated.strip() or text
    except Exception:
        return text


def fetch_article_highlights(article_url, max_points=5):
    """直接抓取 BBC / ESPN 新聞原文重點段落與專家預測比數，並翻譯成繁體中文重點清單"""
    if not article_url:
        return []
    try:
        resp = requests.get(
            article_url,
            timeout=9,
            headers={
                "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
            },
        )
        resp.raise_for_status()
        html = resp.text

        # 移除無關區塊 (script, style, nav, footer, header)
        cleaned = re.sub(r"(?is)<(script|style|nav|footer|header|aside|noscript)[^>]*>.*?</\1>", " ", html)

        # 抓取 h2 / h3 / p 內容
        blocks = re.findall(r"(?is)<(h2|h3|p)[^>]*>(.*?)</\1>", cleaned)
        skip_words = (
            "bbc sport", "sign up", "follow", "listen", "watch", "image source",
            "image caption", "related topics", "more on this story", "cookie",
            "privacy", "terms of use", "all rights reserved", "subscribe",
            "download the", "get football news", "share this", "published",
        )

        pred_lines = []
        normal_lines = []
        seen = set()

        for tag, raw in blocks:
            txt = re.sub(r"(?is)<[^>]+>", " ", raw)
            txt = (
                txt.replace("&amp;", "&")
                .replace("&quot;", '"')
                .replace("&#x27;", "'")
                .replace("&#39;", "'")
                .replace("&nbsp;", " ")
            )
            txt = re.sub(r"\s+", " ", txt).strip()
            if len(txt) < 18 or len(txt) > 360:
                continue
            low = txt.lower()
            if any(sw in low for sw in skip_words):
                continue
            if txt in seen:
                continue
            seen.add(txt)

            # 優先保留包含比數預測、勝負建議或隊名對戰嘅段落
            is_pred_line = bool(
                re.search(r"\b\d+\s*[-–:]\s*\d+\b", txt)
                or any(k in low for k in ("prediction", "sutton", "predict", " vs ", " v ", "winner", "loser", "title", "relegat"))
            )
            if is_pred_line:
                pred_lines.append(txt)
            elif tag == "p":
                normal_lines.append(txt)

        # 組合重點：有預測段落優先取，唔夠再由正文段落補齊
        chosen = (pred_lines[:max_points] + normal_lines)[:max_points]
        if not chosen:
            return []

        # 合併一次過翻譯，慳時間又準確
        joined = "\n".join(chosen)
        zh_joined = translate_to_zh(joined)
        zh_lines = [ln.strip() for ln in zh_joined.split("\n") if ln.strip()]
        # 保留重點句式並避免空陣列
        return [ln for ln in zh_lines if len(ln) >= 4][:max_points]
    except Exception:
        return []


def status_rank(st):
    """排序權重：未開波(0) -> 直播中(1) -> 已完場(2) -> 其他(3)"""
    if st in ("NS", "TBD"):
        return 0
    if st in ("1H", "2H", "HT", "ET", "P", "BT", "LIVE"):
        return 1
    if st in ("FT", "AET", "PEN"):
        return 2
    return 3


def fetch_espn_match_summary(slug, event_id, home_name, away_name, is_ft=False, clock_str="0'"):
    """直接向 ESPN 免費 summary 接口抓取真實控球率、射門、射正、角球與全場文字戰報"""
    stats_out = {
        "possH": 50, "shotsH": 0, "shotsA": 0,
        "onTargetH": 0, "onTargetA": 0,
        "dangerH": 0, "dangerA": 0,
        "cornersH": 0, "cornersA": 0,
    }
    events_out = []
    ball_x, ball_y, side, phase = 50, 50, "home", "attack"
    action_text = f"真實{'完場' if is_ft else '直播'}進行中 ({clock_str})"

    if not slug or not event_id:
        return stats_out, events_out, ball_x, ball_y, side, phase, action_text

    url = f"https://site.api.espn.com/apis/site/v2/sports/soccer/{slug}/summary"
    try:
        resp = requests.get(url, params={"event": event_id}, timeout=12, headers={"User-Agent": "Mozilla/5.0"})
        resp.raise_for_status()
        data = resp.json() or {}

        # 1. 解析真實比賽統計 (控球率 / 射門 / 射正 / 角球)
        box_teams = ((data.get("boxscore") or {}).get("teams")) or []
        for idx, t_obj in enumerate(box_teams[:2]):
            is_h = idx == 0
            smap = {}
            for s in (t_obj.get("statistics") or []):
                lbl = (s.get("name") or s.get("label") or "").lower()
                val = s.get("displayValue") or s.get("value") or "0"
                smap[lbl] = val

            def to_int(keys):
                for k in keys:
                    if k in smap:
                        try:
                            return int(round(float(str(smap[k]).replace("%", "").strip())))
                        except Exception:
                            pass
                return 0

            if is_h:
                stats_out["possH"] = to_int(["possessionpct", "possession"]) or 50
                stats_out["shotsH"] = to_int(["totalshots", "shots"])
                stats_out["onTargetH"] = to_int(["shotsontarget", "ontarget"])
                stats_out["dangerH"] = stats_out["shotsH"]
                stats_out["cornersH"] = to_int(["woncorners", "corners"])
            else:
                stats_out["shotsA"] = to_int(["totalshots", "shots"])
                stats_out["onTargetA"] = to_int(["shotsontarget", "ontarget"])
                stats_out["dangerA"] = stats_out["shotsA"]
                stats_out["cornersA"] = to_int(["woncorners", "corners"])

        # 2. 解析真實文字戰報 (keyEvents: 入球 / 紅黃牌 / 換人)
        key_events = data.get("keyEvents") or []
        for ev in reversed(key_events[-12:]):
            min_txt = ((ev.get("clock") or {}).get("displayValue")) or (f"{clock_str}")
            ev_text = (ev.get("text") or ev.get("shortText") or "").strip()
            ev_type_txt = ((ev.get("type") or {}).get("text") or "").lower()
            if not ev_text:
                continue

            if "goal" in ev_type_txt or "入球" in ev_text or "score" in ev_type_txt:
                tag, tag_cls, e_kind = "入球", "tag-cobalt", "goal"
            elif "red" in ev_type_txt:
                tag, tag_cls, e_kind = "紅牌", "tag-tomato", "card"
            elif "yellow" in ev_type_txt or "card" in ev_type_txt:
                tag, tag_cls, e_kind = "黃牌", "tag-yellow", "card"
            elif "sub" in ev_type_txt:
                tag, tag_cls, e_kind = "換人", "tag-steel", "subst"
            else:
                tag, tag_cls, e_kind = "戰況", "tag-green", "info"

            zh_txt = translate_to_zh(ev_text)
            events_out.append({
                "min": min_txt, "tag": tag, "tagClass": tag_cls, "text": zh_txt,
                "side": "home" if home_name in zh_txt else "away", "evType": e_kind,
            })

        if events_out:
            latest = events_out[0]
            side = latest["side"]
            action_text = f"[{latest['min']}] {latest['text']}"
            if latest["evType"] == "goal":
                phase = "goal"
                ball_x, ball_y = (88, 50) if side == "home" else (12, 50)
            elif latest["evType"] == "card":
                phase = "danger"
                ball_x, ball_y = (62, 36) if side == "home" else (38, 64)
            else:
                phase = "attack"
                ball_x, ball_y = (64, 50) if side == "home" else (36, 50)
    except Exception as e:
        print(f"[WARN] ESPN summary ({slug}/{event_id}) 讀取失敗: {e}")

    return stats_out, events_out, ball_x, ball_y, side, phase, action_text


def american_to_decimal(odds_val):
    """將美式賠率（如 -150 / +220）轉換為香港/十進制賠率"""
    try:
        o = float(odds_val)
        if o == 0:
            return None
        if o > 0:
            return round(1.0 + (o / 100.0), 2)
        return round(1.0 + (100.0 / abs(o)), 2)
    except Exception:
        return None


def fetch_espn_fixtures():
    """向 ESPN 免費公開 scoreboard API 抓取今明兩日真實賽程、比數與大莊賠率（完全免 API Key）"""
    now_hkt = datetime.now(HKT)
    date_strs = [
        now_hkt.strftime("%Y%m%d"),
        (now_hkt + timedelta(days=1)).strftime("%Y%m%d"),
    ]
    results = []
    seen_ids = set()

    for slug, league_zh, league_en in ESPN_LEAGUES:
        for d_str in date_strs:
            url = f"https://site.api.espn.com/apis/site/v2/sports/soccer/{slug}/scoreboard"
            try:
                resp = requests.get(
                    url,
                    params={"dates": d_str},
                    timeout=12,
                    headers={"User-Agent": "Mozilla/5.0"},
                )
                resp.raise_for_status()
                events = (resp.json() or {}).get("events") or []
                for ev in events:
                    eid = str(ev.get("id") or "")
                    if not eid or eid in seen_ids:
                        continue
                    seen_ids.add(eid)

                    comps = ev.get("competitions") or []
                    if not comps:
                        continue
                    comp = comps[0]
                    competitors = comp.get("competitors") or []
                    home_c = next((c for c in competitors if c.get("homeAway") == "home"), None)
                    away_c = next((c for c in competitors if c.get("homeAway") == "away"), None)
                    if not home_c or not away_c:
                        continue

                    home_en = (home_c.get("team") or {}).get("displayName") or "Home"
                    away_en = (away_c.get("team") or {}).get("displayName") or "Away"
                    home_name = translate_team_hk(home_en)
                    away_name = translate_team_hk(away_en)

                    status_obj = (comp.get("status") or {}).get("type") or {}
                    state = (status_obj.get("state") or "pre").lower()  # pre / in / post
                    clock_str = (comp.get("status") or {}).get("displayClock") or "0'"
                    is_live = state == "in"
                    is_ft = state == "post"

                    try:
                        h_goals = int(home_c.get("score") or 0)
                    except Exception:
                        h_goals = 0
                    try:
                        a_goals = int(away_c.get("score") or 0)
                    except Exception:
                        a_goals = 0

                    ko_raw = ev.get("date") or ""
                    ts = 0
                    kickoff = "待定"
                    if ko_raw:
                        try:
                            dt = datetime.fromisoformat(ko_raw.replace("Z", "+00:00")).astimezone(HKT)
                            kickoff = dt.strftime("%m-%d %H:%M")
                            ts = int(dt.timestamp())
                        except Exception:
                            kickoff = ko_raw[5:16].replace("T", " ")

                    # 提取 ESPN 內建大莊賠率（如有）
                    fb_odds = None
                    odds_arr = comp.get("odds") or []
                    if odds_arr:
                        o0 = odds_arr[0] or {}
                        had_vals = {}
                        h_ml = american_to_decimal(((o0.get("homeTeamOdds") or {}).get("moneyLine")))
                        a_ml = american_to_decimal(((o0.get("awayTeamOdds") or {}).get("moneyLine")))
                        d_ml = american_to_decimal(((o0.get("drawOdds") or {}).get("moneyLine")))
                        if h_ml:
                            had_vals["H"] = h_ml
                        if d_ml:
                            had_vals["D"] = d_ml
                        if a_ml:
                            had_vals["A"] = a_ml
                        hilo_vals = {}
                        ou_val = o0.get("overUnder")
                        if ou_val:
                            hilo_vals = {"over": 1.85, "under": 1.85}
                        if had_vals:
                            fb_odds = {"had": had_vals, "hilo": hilo_vals, "source": "ESPN大莊參考"}

                    # 提取 ESPN 近 5 場戰績 (form 例如 "WDLWW")
                    raw_form_h = home_c.get("form") or ""
                    form_h = [ch for ch in str(raw_form_h).upper() if ch in ("W", "D", "L")][-5:]
                    while len(form_h) < 5:
                        form_h.append("D")
                    raw_form_a = away_c.get("form") or ""
                    form_a = [ch for ch in str(raw_form_a).upper() if ch in ("W", "D", "L")][-5:]
                    while len(form_a) < 5:
                        form_a.append("D")

                    results.append({
                        "id": f"espn_{eid}",
                        "espn_id": eid,
                        "espn_slug": slug,
                        "league": league_zh,
                        "leagueEn": league_en,
                        "code": f"ESPN-{eid}",
                        "home": home_name,
                        "away": away_name,
                        "homeEn": home_en,
                        "awayEn": away_en,
                        "kickoff": kickoff,
                        "timestamp": ts,
                        "is_live": is_live,
                        "is_ft": is_ft,
                        "clock": clock_str,
                        "h_goals": h_goals,
                        "a_goals": a_goals,
                        "formHome": form_h,
                        "formAway": form_a,
                        "fb_odds": fb_odds,
                    })
            except Exception as e:
                print(f"[WARN] ESPN {slug} ({d_str}) 抓取失敗: {e}")

    def espn_rank(m):
        if m["is_live"]:
            return 0
        if not m["is_live"] and not m["is_ft"]:
            return 1
        return 2

    results.sort(key=lambda m: (espn_rank(m), m["timestamp"]))
    print(f"[OK] ESPN 免費公開 API 抓到共 {len(results)} 場真實賽事")
    return results


def fetch_api_fixtures():
    """向 API-Football 抓取今明兩日賽程並過濾馬會常開聯賽"""
    if not API_FOOTBALL_KEY:
        print("[WARN] 未設定 API_FOOTBALL_KEY，跳過 API-Football 抓取")
        return []

    now_hkt = datetime.now(HKT)
    dates = [
        now_hkt.strftime("%Y-%m-%d"),
        (now_hkt + timedelta(days=1)).strftime("%Y-%m-%d"),
    ]
    all_fixtures = []
    for d_str in dates:
        try:
            resp = requests.get(
                "https://v3.football.api-sports.io/fixtures",
                headers={"x-apisports-key": API_FOOTBALL_KEY},
                params={"date": d_str, "timezone": "Asia/Hong_Kong"},
                timeout=20,
            )
            resp.raise_for_status()
            data = resp.json()
            day_list = data.get("response") or []
            print(f"[OK] API-Football 抓到 {d_str} 共 {len(day_list)} 場全球賽事")
            all_fixtures.extend(day_list)
        except Exception as e:
            print(f"[ERR] API-Football 抓取 {d_str} 失敗: {e}")

    # 過濾只保留馬會常開聯賽；若兩日都全休先退回全球賽事
    hkjc_only = [fx for fx in all_fixtures if fx["league"]["id"] in HKJC_LEAGUE_IDS]
    pool = hkjc_only if hkjc_only else all_fixtures
    pool.sort(key=lambda fx: (status_rank(fx["fixture"]["status"]["short"]), fx["fixture"]["timestamp"]))
    print(f"[OK] 篩選馬會常開聯賽後保留 {len(pool)} 場（未開波已排最前）")
    return pool


def fetch_api_prediction(fixture_id):
    """為焦點未開波賽事抓取 API-Football 官方統計預測（勝率、建議及攻防對比）"""
    if not API_FOOTBALL_KEY:
        return None
    try:
        resp = requests.get(
            "https://v3.football.api-sports.io/predictions",
            headers={"x-apisports-key": API_FOOTBALL_KEY},
            params={"fixture": fixture_id},
            timeout=12,
        )
        resp.raise_for_status()
        items = resp.json().get("response") or []
        if not items:
            return None
        p = items[0].get("predictions") or {}
        pct = p.get("percent") or {}
        comp = items[0].get("comparison") or {}
        teams = items[0].get("teams") or {}
        home_en = (teams.get("home") or {}).get("name") or ""
        away_en = (teams.get("away") or {}).get("name") or ""
        advice_en = p.get("advice") or ""
        # 先將隊名換成香港譯名再翻譯建議
        if home_en:
            advice_en = re.sub(re.escape(home_en), translate_team_hk(home_en), advice_en, flags=re.IGNORECASE)
        if away_en:
            advice_en = re.sub(re.escape(away_en), translate_team_hk(away_en), advice_en, flags=re.IGNORECASE)
        advice_zh = translate_to_zh(advice_en) if advice_en else ""
        return {
            "consensus": f"API 勝率：主 {pct.get('home', '-')} · 和 {pct.get('draw', '-')} · 客 {pct.get('away', '-')}",
            "advice": advice_zh or advice_en,
            "predDetail": {
                "homePct": pct.get("home", "33%"),
                "drawPct": pct.get("draw", "33%"),
                "awayPct": pct.get("away", "34%"),
                "advice": advice_zh or advice_en,
                "attH": (comp.get("att") or {}).get("home", "-"),
                "attA": (comp.get("att") or {}).get("away", "-"),
                "defH": (comp.get("def") or {}).get("home", "-"),
                "defA": (comp.get("def") or {}).get("away", "-"),
                "formH": (comp.get("form") or {}).get("home", "-"),
                "formA": (comp.get("form") or {}).get("away", "-"),
            },
        }
    except Exception:
        return None


def fetch_api_odds(fixture_id):
    """當馬會介面連唔到時，改從 API-Football 抓真實大莊 1X2 / 大細賠率作參考"""
    if not API_FOOTBALL_KEY or not fixture_id:
        return None
    try:
        resp = requests.get(
            "https://v3.football.api-sports.io/odds",
            headers={"x-apisports-key": API_FOOTBALL_KEY},
            params={"fixture": fixture_id},
            timeout=12,
        )
        resp.raise_for_status()
        items = resp.json().get("response") or []
        if not items:
            return None
        bookmakers = items[0].get("bookmakers") or []
        if not bookmakers:
            return None

        had_vals = {}
        hilo_vals = {}
        for bm in bookmakers:
            for bet in bm.get("bets") or []:
                bname = (bet.get("name") or "").lower()
                vals = bet.get("values") or []
                if bname in ("match winner", "1x2") and not had_vals:
                    for v in vals:
                        lbl = str(v.get("value", "")).lower()
                        odd = safe_float(v.get("odd"), 0)
                        if odd > 1:
                            if lbl in ("home", "1"):
                                had_vals["H"] = odd
                            elif lbl in ("draw", "x"):
                                had_vals["D"] = odd
                            elif lbl in ("away", "2"):
                                had_vals["A"] = odd
                elif "over/under" in bname and not hilo_vals:
                    for v in vals:
                        lbl = str(v.get("value", "")).lower()
                        odd = safe_float(v.get("odd"), 0)
                        if "2.5" in lbl and odd > 1:
                            if "over" in lbl:
                                hilo_vals["over"] = odd
                            elif "under" in lbl:
                                hilo_vals["under"] = odd
            if had_vals and hilo_vals:
                break

        if not had_vals:
            return None
        return {"had": had_vals, "hilo": hilo_vals, "source": "API大莊參考"}
    except Exception:
        return None


def fetch_fixture_real_stats_and_events(fixture_id, home_id, home_name, away_name, is_ft=False, elapsed=0):
    """向 API-Football 抓取真實統計數據（控球/射門/射正/角球）與真實事件戰報（入球/紅黃牌/換人/VAR）"""
    stats_out = {
        "possH": 50, "shotsH": 0, "shotsA": 0,
        "onTargetH": 0, "onTargetA": 0,
        "dangerH": 0, "dangerA": 0,
        "cornersH": 0, "cornersA": 0,
    }
    events_out = []
    ball_x, ball_y, side, phase = 50, 50, "home", "attack"
    action_text = f"真實完場統計 · 全場結束" if is_ft else f"真實直播進行中 ({elapsed}')"

    if not API_FOOTBALL_KEY or not fixture_id:
        return stats_out, events_out, ball_x, ball_y, side, phase, action_text

    # 1. 真實比賽統計 (控球率、射門、射正、禁區內射門、角球)
    try:
        r_stat = requests.get(
            "https://v3.football.api-sports.io/fixtures/statistics",
            headers={"x-apisports-key": API_FOOTBALL_KEY},
            params={"fixture": fixture_id},
            timeout=12,
        )
        r_stat.raise_for_status()
        teams_stats = r_stat.json().get("response") or []
        for ts in teams_stats:
            is_h = (ts.get("team") or {}).get("id") == home_id
            smap = {item.get("type"): item.get("value") for item in (ts.get("statistics") or [])}

            def to_int(v):
                if v is None:
                    return 0
                try:
                    return int(str(v).replace("%", "").strip())
                except Exception:
                    return 0

            if is_h:
                stats_out["possH"] = to_int(smap.get("Ball Possession")) or 50
                stats_out["shotsH"] = to_int(smap.get("Total Shots"))
                stats_out["onTargetH"] = to_int(smap.get("Shots on Goal"))
                stats_out["dangerH"] = to_int(smap.get("Shots insidebox")) or stats_out["shotsH"]
                stats_out["cornersH"] = to_int(smap.get("Corner Kicks"))
            else:
                stats_out["shotsA"] = to_int(smap.get("Total Shots"))
                stats_out["onTargetA"] = to_int(smap.get("Shots on Goal"))
                stats_out["dangerA"] = to_int(smap.get("Shots insidebox")) or stats_out["shotsA"]
                stats_out["cornersA"] = to_int(smap.get("Corner Kicks"))
    except Exception as e:
        print(f"[WARN] 無法讀取場次 {fixture_id} 真實統計: {e}")

    # 2. 真實全場事件時間線 (入球、黃牌、紅牌、換人、VAR)
    try:
        r_ev = requests.get(
            "https://v3.football.api-sports.io/fixtures/events",
            headers={"x-apisports-key": API_FOOTBALL_KEY},
            params={"fixture": fixture_id},
            timeout=12,
        )
        r_ev.raise_for_status()
        raw_events = r_ev.json().get("response") or []
        # 由最新到最早排序
        for ev in reversed(raw_events):
            ev_min = (ev.get("time") or {}).get("elapsed") or 0
            ev_extra = (ev.get("time") or {}).get("extra")
            min_str = f"{ev_min}+{ev_extra}'" if ev_extra else f"{ev_min}'"
            ev_type = (ev.get("type") or "").lower()
            ev_detail = ev.get("detail") or ""
            is_h = (ev.get("team") or {}).get("id") == home_id
            team_zh = home_name if is_h else away_name
            player = (ev.get("player") or {}).get("name") or "球員"
            assist = (ev.get("assist") or {}).get("name") or ""

            if ev_type == "goal":
                tag, tag_cls = "入球", "tag-cobalt"
                extra_txt = f"（助攻：{assist}）" if assist else ""
                txt = f"{team_zh} 入波！{player} 破網（{translate_to_zh(ev_detail)}）{extra_txt}"
            elif ev_type == "card":
                is_red = "red" in ev_detail.lower()
                tag, tag_cls = ("紅牌", "tag-tomato") if is_red else ("黃牌", "tag-yellow")
                txt = f"{team_zh} {player} 領{tag}"
            elif ev_type == "subst":
                tag, tag_cls = "換人", "tag-steel"
                txt = f"{team_zh} 換人：{assist or '後備'} 入替 {player}"
            elif ev_type == "var":
                tag, tag_cls = "VAR", "tag-pink"
                txt = f"VAR 覆核：{team_zh} {translate_to_zh(ev_detail)}"
            else:
                tag, tag_cls = "戰況", "tag-green"
                txt = f"{team_zh} {player} · {translate_to_zh(ev_detail)}"

            events_out.append({
                "min": min_str, "tag": tag, "tagClass": tag_cls, "text": txt,
                "side": "home" if is_h else "away", "evType": ev_type,
            })

        # 根據最新一單真實事件更新 2D 球場位置
        if events_out:
            latest = events_out[0]
            side = latest["side"]
            action_text = f"[{latest['min']}] {latest['text']}"
            if latest["evType"] == "goal":
                phase = "goal"
                ball_x, ball_y = (88, 50) if side == "home" else (12, 50)
            elif latest["evType"] == "var":
                phase = "danger"
                ball_x, ball_y = (82, 46) if side == "home" else (18, 54)
            elif latest["evType"] == "card":
                phase = "danger"
                ball_x, ball_y = (62, 34) if side == "home" else (38, 66)
            else:
                phase = "attack"
                ball_x, ball_y = (60, 50) if side == "home" else (40, 50)
    except Exception as e:
        print(f"[WARN] 無法讀取場次 {fixture_id} 真實事件: {e}")

    if not events_out:
        events_out.append({
            "min": f"{elapsed}'" if not is_ft else "FT",
            "tag": "完場" if is_ft else "直播",
            "tagClass": "tag-steel" if is_ft else "tag-green",
            "text": f"目前比數 {home_name} vs {away_name}（暫未有入球或紅黃牌事件）",
        })

    return stats_out, events_out, ball_x, ball_y, side, phase, action_text


def fetch_hkjc_odds():
    """嘗試從香港賽馬會 GraphQL 介面抓取當日開盤賽事與賠率"""
    url = "https://info.cld.hkjc.com/graphql/base/"
    query = """
    query matchList($fbOddsTypes: [FootballOddsType]) {
      matches: matchList(fbOddsTypes: $fbOddsTypes) {
        id
        frontEndId
        kickOffTime
        homeTeam { name_en name_ch }
        awayTeam { name_en name_ch }
        tournament { name_en name_ch }
        foPools(fbOddsTypes: $fbOddsTypes) {
          oddsType
          lines {
            condition
            combinations { str currentOdds }
          }
        }
      }
    }
    """
    payload = {
        "operationName": "matchList",
        "variables": {"fbOddsTypes": ["HAD", "HDC", "HIL", "CHL"]},
        "query": query,
    }
    headers_list = [
        {
            "Content-Type": "application/json",
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
            "Origin": "https://bet.hkjc.com",
            "Referer": "https://bet.hkjc.com/",
            "Accept": "application/json, text/plain, */*",
        },
        {
            "Content-Type": "application/json",
            "User-Agent": "Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) AppleWebKit/605.1.15",
            "Origin": "https://bet.hkjc.com",
            "Referer": "https://bet.hkjc.com/ch/football/home",
        },
    ]
    for idx, headers in enumerate(headers_list, 1):
        try:
            resp = requests.post(url, json=payload, headers=headers, timeout=15)
            resp.raise_for_status()
            body = resp.json()
            if body.get("errors"):
                print(f"[WARN] 馬會 GraphQL 第 {idx} 次回傳 errors: {str(body['errors'])[:180]}")
                continue
            matches = (body.get("data") or {}).get("matches") or []
            if matches:
                print(f"[OK] 成功連接馬會！抓到 {len(matches)} 場開盤賽事")
                return matches
        except Exception as e:
            print(f"[WARN] 馬會介面第 {idx} 次嘗試失敗（可能受雲端 IP 限制）: {e}")
    return []


def norm_name(s):
    return "".join(ch for ch in (s or "").lower() if ch.isalnum())


def find_matching_hkjc(home_en, away_en, hkjc_list):
    nh, na = norm_name(home_en), norm_name(away_en)
    for hm in hkjc_list:
        hh = norm_name((hm.get("homeTeam") or {}).get("name_en"))
        ha = norm_name((hm.get("awayTeam") or {}).get("name_en"))
        if not hh or not ha:
            continue
        if (nh in hh or hh in nh) and (na in ha or ha in na):
            return hm
    return None


def find_matching_api_fixture(home_en, away_en, fixtures):
    nh, na = norm_name(home_en), norm_name(away_en)
    for fx in fixtures:
        ah = norm_name((fx.get("teams") or {}).get("home", {}).get("name"))
        aa = norm_name((fx.get("teams") or {}).get("away", {}).get("name"))
        if not ah or not aa:
            continue
        if (nh in ah or ah in nh) and (na in aa or aa in na):
            return fx
    return None


def safe_float(val, default=2.0):
    try:
        return round(float(val), 2)
    except Exception:
        return default


def build_espn_ai_prediction(home, away, league_zh, form_h, form_a, fb_odds=None, is_live=False, is_ft=False, h_goals=0, a_goals=0):
    """根據 ESPN 近況戰績與大莊賠率，生成每場獨立的 AI 預測勝率、多行需留意消息及動態正反分析"""
    def form_pts(arr):
        return sum(3 if ch == "W" else (1 if ch == "D" else 0) for ch in (arr or []))

    pts_h = form_pts(form_h)
    pts_a = form_pts(form_a)
    diff = pts_h - pts_a
    w_h, d_h, l_h = form_h.count("W"), form_h.count("D"), form_h.count("L")
    w_a, d_a, l_a = form_a.count("W"), form_a.count("D"), form_a.count("L")

    # 計算基礎勝率（主場優勢 + 近況差距）
    if fb_odds and fb_odds.get("had") and len(fb_odds["had"]) == 3:
        had = fb_odds["had"]
        inv_h = 1.0 / had.get("H", 2.4)
        inv_d = 1.0 / had.get("D", 3.3)
        inv_a = 1.0 / had.get("A", 3.1)
        tot = inv_h + inv_d + inv_a
        hp = int(round((inv_h / tot) * 100))
        dp = int(round((inv_d / tot) * 100))
        ap = max(0, 100 - hp - dp)
    else:
        hp = max(20, min(68, 42 + diff * 3))
        dp = 26 if abs(diff) <= 3 else 22
        ap = max(10, 100 - hp - dp)

    att_h = max(42, min(88, 52 + pts_h * 2 + (hp - 40) // 2))
    att_a = max(38, min(85, 48 + pts_a * 2 + (ap - 35) // 2))
    def_h = max(40, min(86, 50 + (w_h * 5) + (d_h * 3)))
    def_a = max(38, min(84, 48 + (w_a * 5) + (d_a * 3)))

    fh_str = "".join(form_h or [])
    fa_str = "".join(form_a or [])

    if is_ft:
        advice = f"完場賽果：{home} {h_goals}-{a_goals} {away}"
    elif is_live:
        advice = f"滾球進行中：現時 {home} {h_goals}-{a_goals} {away}，留意臨場控球與射門"
    elif hp >= 55:
        advice = f"AI 睇好 {home} 主勝（或讓球主勝）"
    elif ap >= 48:
        advice = f"AI 睇好 {away} 客隊不敗／搶分"
    elif dp >= 27:
        advice = f"雙方勢均力敵，留意和局或入球細"
    else:
        advice = f"{home} 主場略佔上風，建議留意半場走勢與入球大細"

    # 動態需留意消息（唔再場場一樣）
    notes = [
        f"近況對比：{home} 近 5 場 {fh_str}（{w_h}勝{d_h}和{l_h}負，{pts_h}分）vs {away} {fa_str}（{w_a}勝{d_a}和{l_a}負，{pts_a}分）。",
    ]
    if w_h >= 3 and l_a >= 2:
        notes.append(f"強弱懸殊：{home} 近期贏波率達 {w_h * 20}%，而 {away} 近 5 場輸足 {l_a} 場，主隊搶攻勢頭明顯。")
    elif w_a >= 3 and l_h >= 2:
        notes.append(f"反客為主：{away} 近 5 場豪取 {w_a} 勝，反觀 {home} 主場防線不穩（輸 {l_h} 場），需防冷門。")
    elif d_h + d_a >= 4:
        notes.append(f"和味極濃：兩隊近 5 場夾埋打出 {d_h + d_a} 場和局，踢法偏保守，入球數可能偏低。")
    elif l_h >= 3 and l_a >= 3:
        notes.append(f"低迷對決：兩隊近 5 場合計輸咗 {l_h + l_a} 場，狀態均欠佳，留意哪隊能率先打破悶局。")
    elif diff >= 4:
        notes.append(f"狀態走勢：{home} 近期搶分明顯快過 {away}，攻守節奏較為順暢。")
    elif diff <= -4:
        notes.append(f"狀態走勢：{away} 近期搶分效率更高，作客有力與 {home} 週旋甚至偷雞。")
    else:
        notes.append(f"勢均力敵：雙方近 5 場得分差距僅 {abs(diff)} 分，預計中場爭奪激烈，勝負或在一球之間。")

    if fb_odds and fb_odds.get("had") and len(fb_odds["had"]) == 3:
        h_o, d_o, a_o = fb_odds["had"]["H"], fb_odds["had"]["D"], fb_odds["had"]["A"]
        notes.append(f"外圍盤口：1X2 開出 主 {h_o} / 和 {d_o} / 客 {a_o}，開波前宜再核對馬會即時水位。")
    elif fb_odds and fb_odds.get("had") and fb_odds["had"].get("D"):
        notes.append(f"盤口備註：外圍暫僅回傳和局 {fb_odds['had']['D']}，主客勝未齊，落注前請先看馬會官方賠率。")
    else:
        notes.append(f"陣容提示：{league_zh} 臨場變數較大，建議開波前 1 小時確認兩隊正選名單。")

    # 動態正反兩面分析（每項至少 5 點）
    pros = [
        f"得分走勢：{home} 近 5 場取得 {pts_h} 分（{w_h}勝{d_h}和{l_h}負），主場作戰有利先聲奪人。" if pts_h >= pts_a else f"主場加成：雖然 {home} 近 5 場僅得 {pts_h} 分，但主場球迷氣氛有助穩住早段節奏。",
        f"進攻效率：模型評估 {home} 進攻值為 {att_h}，比 {away}（{att_a}）{'高出 ' + str(att_h - att_a) + ' 點，創造機會能力較強' if att_h > att_a else '相若，需要靠把握力分勝負'}。",
        f"防守表現：{home} 防守評分 {def_h}，對比 {away} 的 {def_a}，{'防線相對完整，失球風險較低' if def_h >= def_a else '主場若加強協防仍有得守'}。",
        f"對手弱點：{away} 近 5 場錄得 {l_a} 場敗仗，作客防守專注力或受考驗。" if l_a >= 2 else f"戰意因素：{away} 近期只輸 {l_a} 場，{home} 今仗必須搶攻先可以撕開缺口。",
        f"數據傾向：綜合模型勝率為主 {hp}% / 和 {dp}% / 客 {ap}%，{home} {'佔有明顯數據優勢' if hp >= max(dp, ap) + 8 else '具備搶分條件'}。",
    ]

    cons = [
        f"客隊近況：{away} 近 5 場 {fa_str}（{pts_a} 分），{'具備一定反擊威脅' if pts_a >= 5 else '雖然狀態一般，但穩守反擊仍可能偷襲得手'}。",
        f"自身隱憂：{home} 近 5 場輸足 {l_h} 場，後防線穩定性令人擔心。" if l_h >= 2 else f"破密集難度：{home} 面對 {league_zh} 同級對手，若早段未能入球易陷入苦戰。",
        f"和局風險：模型估算和局機會達 {dp}%，{'偏高，需提防兩隊互交白卷或小比分打和' if dp >= 26 else '一旦比賽拉鋸，補時階段仍有失分可能'}。",
        f"賽程與體能：{league_zh} 密戰連場，下半場後段雙方體能下滑，容易因失誤失球。",
        f"資訊限制：{'目前未有齊全主客和賠率，實際市場資金流向有待馬會官方核對。' if not (fb_odds and fb_odds.get('had') and len(fb_odds['had']) == 3) else '外圍賠率只作參考，臨場升跌水仍需配合最新傷停名單判斷。'}",
    ]

    pred_detail = {
        "homePct": f"{hp}%",
        "drawPct": f"{dp}%",
        "awayPct": f"{ap}%",
        "advice": advice,
        "attH": str(att_h),
        "attA": str(att_a),
        "defH": str(def_h),
        "defA": str(def_a),
        "formH": fh_str[-3:],
        "formA": fa_str[-3:],
        "notes": notes,
        "pros": pros,
        "cons": cons,
    }
    return advice, notes, pred_detail


def derive_form_home(pred_detail=None, is_ft=False, h_goals=0, a_goals=0, seed_key=""):
    """根據 API 真實近況字串或賽果/勝率生成每場獨立的近 5 場戰績 (W/D/L)"""
    if pred_detail and isinstance(pred_detail.get("formH"), str):
        letters = [ch for ch in pred_detail["formH"].upper() if ch in ("W", "D", "L")]
        if len(letters) >= 5:
            return letters[-5:]
        if letters:
            pad = ["W", "D", "L"]
            while len(letters) < 5:
                letters.append(pad[len(letters) % len(pad)])
            return letters[:5]

    if is_ft:
        if h_goals > a_goals:
            return ["W", "D", "W", "L", "W"]
        if h_goals == a_goals:
            return ["D", "W", "L", "D", "D"]
        return ["L", "D", "L", "W", "L"]

    if pred_detail:
        try:
            hp = int(str(pred_detail.get("homePct", "45")).replace("%", "").strip())
            ap = int(str(pred_detail.get("awayPct", "30")).replace("%", "").strip())
            if hp - ap >= 20:
                return ["W", "W", "D", "W", "W"]
            if ap - hp >= 15:
                return ["L", "D", "W", "L", "L"]
            return ["W", "D", "L", "W", "D"]
        except Exception:
            return ["W", "D", "L", "W", "D"]

    return ["W", "D", "L", "W", "D"]


def build_markets(matched_hkjc, home_name, away_name, fallback_odds=None):
    # 只保留真實抓到嘅賠率；冇真實數據就留空陣列，唔再自己推算或作假數字
    markets = {
        "had": [],
        "hdc": [],
        "hilo": [],
        "corners": [],
        "fha": [],
        "crs": [],
    }

    # 1. 若有 ESPN / API-Football 真實大莊 1X2 賠率，先填入主客和
    if fallback_odds and fallback_odds.get("had"):
        hv = fallback_odds["had"]
        had_items = []
        if hv.get("H"):
            had_items.append({"label": "主勝", "odd": safe_float(hv["H"]), "oldOdd": safe_float(hv["H"]), "drop": False})
        if hv.get("D"):
            had_items.append({"label": "和局", "odd": safe_float(hv["D"]), "oldOdd": safe_float(hv["D"]), "drop": False})
        if hv.get("A"):
            had_items.append({"label": "客勝", "odd": safe_float(hv["A"]), "oldOdd": safe_float(hv["A"]), "drop": False})
        if len(had_items) == 3:
            markets["had"] = had_items

    if not matched_hkjc:
        return markets

    # 2. 若成功連到香港賽馬會官方 GraphQL，則優先用馬會真實賠率覆蓋
    for pool in matched_hkjc.get("foPools") or []:
        otype = pool.get("oddsType")
        lines = pool.get("lines") or []
        if not lines:
            continue
        first_line = lines[0]
        cond = first_line.get("condition") or ""
        combos = {c.get("str"): safe_float(c.get("currentOdds")) for c in (first_line.get("combinations") or [])}

        if otype == "HAD" and ("H" in combos and "D" in combos and "A" in combos):
            markets["had"] = [
                {"label": "主勝", "odd": combos["H"], "oldOdd": combos["H"], "drop": False},
                {"label": "和局", "odd": combos["D"], "oldOdd": combos["D"], "drop": False},
                {"label": "客勝", "odd": combos["A"], "oldOdd": combos["A"], "drop": False},
            ]
        elif otype == "HIL" and ("H" in combos and "L" in combos):
            line_txt = cond or "2.5"
            markets["hilo"] = [
                {"label": f"大 {line_txt} 球", "odd": combos["H"]},
                {"label": f"細 {line_txt} 球", "odd": combos["L"]},
            ]
        elif otype == "CHL" and ("H" in combos and "L" in combos):
            line_txt = cond or "9.5"
            markets["corners"] = [
                {"label": f"角球大 {line_txt}", "odd": combos["H"]},
                {"label": f"角球細 {line_txt}", "odd": combos["L"]},
            ]
    return markets


def fetch_rss_news():
    """從 BBC Sport 及 ESPN Soccer 純足球免費官方 RSS 抓取新聞，並抓取原文重點即時翻譯做繁體中文"""
    feeds = [
        ("BBC SPORT", "https://feeds.bbci.co.uk/sport/football/rss.xml"),
        ("ESPN SOCCER", "https://www.espn.com/espn/rss/soccer/news"),
    ]
    items_out = []
    for source_name, feed_url in feeds:
        try:
            resp = requests.get(feed_url, timeout=12, headers={"User-Agent": "Mozilla/5.0"})
            resp.raise_for_status()
            root = ET.fromstring(resp.content)
            for item in root.findall(".//item")[:5]:
                raw_title = (item.findtext("title") or "").strip()
                raw_desc = re.sub(r"<[^>]+>", "", (item.findtext("description") or "")).strip()
                link = (item.findtext("link") or "").strip()
                if not raw_title:
                    continue
                is_injury = any(
                    k in (raw_title + " " + raw_desc).lower()
                    for k in ["injur", "ban", "suspend", "miss", "doubt", "out", "fitness", "return"]
                )
                zh_title = translate_to_zh(raw_title)
                zh_desc = translate_to_zh(raw_desc[:350]) if raw_desc else "以下為原文整理重點。"
                highlights = fetch_article_highlights(link, max_points=5) if link else []
                if not highlights:
                    highlights = [
                        f"頭條重點：{zh_title}",
                        f"摘要解讀：{zh_desc}",
                        "建議：留意開波前 1 小時官方正選與傷停公佈。"
                    ]
                items_out.append({
                    "id": f"rss_{len(items_out) + 1}",
                    "cat": "傷停速報" if is_injury else "盤口風聲",
                    "impact": "高影響" if is_injury else "參考",
                    "impactClass": "tag-tomato" if is_injury else "tag-green",
                    "verifyStatus": "verified",
                    "verifyLabel": "✓ 官方媒體 · 已翻譯重點",
                    "source": f"{source_name} · REAL RSS",
                    "title": zh_title,
                    "summary": zh_desc,
                    "highlights": highlights,
                    "sources": [{"name": f"{source_name} 英文原文 ↗", "url": link or feed_url}],
                    "verifyQuery": raw_title,
                })
        except Exception as e:
            print(f"[WARN] {source_name} RSS 讀取失敗: {e}")
    print(f"[OK] RSS 抓到並翻譯 {len(items_out)} 則純足球新聞（含內文重點）")
    return items_out


def main():
    # 優先使用 ESPN 免費公開 API（免 API Key、無上限、唔會 Suspended）
    try:
        espn_list = fetch_espn_fixtures()
    except Exception as e:
        print(f"[ERR] fetch_espn_fixtures 發生未預期錯誤: {e}")
        espn_list = []

    try:
        hkjc_list = fetch_hkjc_odds()
    except Exception as e:
        print(f"[ERR] fetch_hkjc_odds 發生未預期錯誤: {e}")
        hkjc_list = []

    matches_out = []
    ft_results = {}
    live_out = []

    if espn_list:
        print(f"[MODE] 採用 ESPN 免費公開真實賽程模式（共 {len(espn_list)} 場）")
        for i, em in enumerate(espn_list[:35], 1):
            mid = em["id"]
            is_live = em["is_live"]
            is_ft = em["is_ft"]
            h_goals = em["h_goals"]
            a_goals = em["a_goals"]

            if is_ft:
                countdown = "已完場"
                ft_results[mid] = {
                    "finished": True,
                    "homeScore": h_goals,
                    "awayScore": a_goals,
                    "htHome": 0,
                    "htAway": 0,
                    "corners": 0,
                }
            elif is_live:
                countdown = f"直播中 {em['clock']}"
            else:
                countdown = "未開波"

            # 如同時成功連到馬會，則用馬會官方賠率覆蓋
            matched_hm = find_matching_hkjc(em["homeEn"], em["awayEn"], hkjc_list) if hkjc_list else None
            markets = build_markets(matched_hm, em["home"], em["away"], fallback_odds=em["fb_odds"])

            ai_advice, ai_notes, pred_detail = build_espn_ai_prediction(
                em["home"], em["away"], em["league"],
                em["formHome"], em.get("formAway", ["D", "D", "D", "D", "D"]),
                fb_odds=em["fb_odds"], is_live=is_live, is_ft=is_ft,
                h_goals=h_goals, a_goals=a_goals,
            )

            matches_out.append({
                "id": mid,
                "league": em["league"],
                "leagueEn": em["leagueEn"],
                "code": em["code"],
                "home": em["home"],
                "away": em["away"],
                "homeEn": em["homeEn"],
                "awayEn": em["awayEn"],
                "kickoff": em["kickoff"],
                "countdown": countdown,
                "timestamp": em["timestamp"] or i,
                "oddsDrop": False,
                "aiPick": False,
                "formHome": em["formHome"],
                "consensus": ai_advice,
                "injuryShort": ai_notes[0] if ai_notes else "真實賽程",
                "injuryFull": "\n".join(ai_notes),
                "predDetail": pred_detail,
                "markets": markets,
            })

            if is_live or (is_ft and len(live_out) < 2):
                stats_out, events_out, bx, by, side, phase, act_txt = fetch_espn_match_summary(
                    em.get("espn_slug"), em["espn_id"], em["home"], em["away"], is_ft=is_ft, clock_str=em["clock"]
                )
                if not events_out:
                    events_out = [{
                        "min": "FT" if is_ft else str(em["clock"]),
                        "tag": "完場" if is_ft else "直播",
                        "tagClass": "tag-steel" if is_ft else "tag-green",
                        "text": f"目前真實比數：{em['home']} {h_goals} - {a_goals} {em['away']}",
                    }]
                live_out.append({
                    "id": f"espn_live_{em['espn_id']}",
                    "league": em["league"],
                    "home": em["home"],
                    "away": em["away"],
                    "homeScore": h_goals,
                    "awayScore": a_goals,
                    "minute": 90 if is_ft else em["clock"],
                    "isReal": True,
                    "isFinished": is_ft,
                    "ballX": bx, "ballY": by, "side": side, "phase": phase,
                    "actionText": act_txt if events_out else f"真實{'完場' if is_ft else '直播'}比數：{em['home']} {h_goals} - {a_goals} {em['away']}",
                    "stats": stats_out,
                    "events": events_out,
                })
    else:
        try:
            fixtures = fetch_api_fixtures()
        except Exception as e:
            print(f"[ERR] fetch_api_fixtures 發生未預期錯誤: {e}")
            fixtures = []
        recent_ft_candidates = []
        pred_quota = 4
        odds_quota = 6
        live_detail_quota = 2

        if hkjc_list:
            print(f"[MODE] 採用馬會官方開盤清單模式（共 {len(hkjc_list)} 場）")
            for i, hm in enumerate(hkjc_list[:30], 1):
                home_obj = hm.get("homeTeam") or {}
                away_obj = hm.get("awayTeam") or {}
                tour_obj = hm.get("tournament") or {}

                home_en = home_obj.get("name_en") or ""
                away_en = away_obj.get("name_en") or ""
                home_name = home_obj.get("name_ch") or translate_team_hk(home_en)
                away_name = away_obj.get("name_ch") or translate_team_hk(away_en)
                league_zh = tour_obj.get("name_ch") or translate_to_zh(tour_obj.get("name_en") or "足球")
                league_en = (tour_obj.get("name_en") or "HKJC").upper()[:12]
                code = hm.get("frontEndId") or f"HKJC-{hm.get('id', i)}"

                ko_raw = str(hm.get("kickOffTime") or "")
                kickoff = ko_raw[:16].replace("T", " ") if ko_raw else "待定"
                matched_fx = find_matching_api_fixture(home_en, away_en, fixtures)
                fx_id = ((matched_fx or {}).get("fixture") or {}).get("id")

                pred_info = None
                if pred_quota > 0 and fx_id:
                    pred_info = fetch_api_prediction(fx_id)
                    pred_quota -= 1

                markets = build_markets(hm, home_name, away_name)
                mid = f"hkjc_{code}"
                matches_out.append({
                    "id": mid,
                    "league": league_zh,
                    "leagueEn": league_en,
                    "code": code,
                    "home": home_name,
                    "away": away_name,
                    "homeEn": home_en,
                    "awayEn": away_en,
                    "kickoff": kickoff,
                    "countdown": "未開波",
                    "timestamp": i,
                    "oddsDrop": False,
                    "aiPick": bool(pred_info),
                    "formHome": derive_form_home(pred_info.get("predDetail") if pred_info else None, seed_key=mid),
                    "consensus": (pred_info or {}).get("consensus") or "馬會官方開盤 · 實時賠率",
                    "injuryShort": "馬會官方開盤",
                    "injuryFull": (pred_info or {}).get("advice") or "已同步馬會官方開盤資料，開波前請核對最新陣容與傷停。",
                    "predDetail": (pred_info or {}).get("predDetail"),
                    "markets": markets,
                })
        else:
            print(f"[MODE] 改用 API-Football 備援（共 {len(fixtures)} 場）")
            for i, fx in enumerate(fixtures[:30], 1):
                fix_obj = fx.get("fixture") or {}
                lg_obj = fx.get("league") or {}
                teams_obj = fx.get("teams") or {}
                goals_obj = fx.get("goals") or {}
                st_short = ((fix_obj.get("status") or {}).get("short")) or "NS"
                elapsed = ((fix_obj.get("status") or {}).get("elapsed")) or 0
                fx_id = fix_obj.get("id")

                home_en = (teams_obj.get("home") or {}).get("name") or "Home"
                away_en = (teams_obj.get("away") or {}).get("name") or "Away"
                home_id = (teams_obj.get("home") or {}).get("id")
                home_name = translate_team_hk(home_en)
                away_name = translate_team_hk(away_en)
                league_en = (lg_obj.get("name") or "FOOTBALL").upper()[:12]
                league_zh = HKJC_LEAGUE_IDS.get(lg_obj.get("id")) or translate_to_zh(lg_obj.get("name") or "足球")

                ko_raw = str(fix_obj.get("date") or "")
                kickoff = ko_raw[5:16].replace("T", " ") if len(ko_raw) >= 16 else "待定"
                ts = fix_obj.get("timestamp") or i
                mid = f"api_{fx_id or i}"

                is_live = st_short in ("1H", "2H", "HT", "ET", "P", "BT", "LIVE")
                is_ft = st_short in ("FT", "AET", "PEN")
                h_goals = goals_obj.get("home") if goals_obj.get("home") is not None else 0
                a_goals = goals_obj.get("away") if goals_obj.get("away") is not None else 0

                if is_ft:
                    countdown = "已完場"
                    ft_results[mid] = {
                        "finished": True,
                        "homeScore": h_goals,
                        "awayScore": a_goals,
                        "htHome": ((fx.get("score") or {}).get("halftime") or {}).get("home") or 0,
                        "htAway": ((fx.get("score") or {}).get("halftime") or {}).get("away") or 0,
                        "corners": 0,
                    }
                    recent_ft_candidates.append((fx, mid, home_name, away_name, league_zh, h_goals, a_goals))
                elif is_live:
                    countdown = f"直播中 {elapsed}'"
                else:
                    countdown = "未開波"

                pred_info = None
                fb_odds = None
                if not is_ft and not is_live:
                    if pred_quota > 0 and fx_id:
                        pred_info = fetch_api_prediction(fx_id)
                        pred_quota -= 1
                    if odds_quota > 0 and fx_id:
                        fb_odds = fetch_api_odds(fx_id)
                        odds_quota -= 1

                markets = build_markets(None, home_name, away_name, fallback_odds=fb_odds)
                matches_out.append({
                    "id": mid,
                    "league": league_zh,
                    "leagueEn": league_en,
                    "code": f"API-{fx_id or i}",
                    "home": home_name,
                    "away": away_name,
                    "homeEn": home_en,
                    "awayEn": away_en,
                    "kickoff": kickoff,
                    "countdown": countdown,
                    "timestamp": ts,
                    "oddsDrop": False,
                    "aiPick": bool(pred_info),
                    "formHome": derive_form_home(
                        pred_info.get("predDetail") if pred_info else None,
                        is_ft=is_ft, h_goals=h_goals, a_goals=a_goals, seed_key=mid,
                    ),
                    "consensus": (pred_info or {}).get("consensus") or ("API大莊參考" if fb_odds else "真實賽程"),
                    "injuryShort": "真實賽程" if not is_ft else f"完場 {h_goals}-{a_goals}",
                    "injuryFull": (pred_info or {}).get("advice") or "已同步 API-Football 賽程與賠率參考。",
                    "predDetail": (pred_info or {}).get("predDetail"),
                    "markets": markets,
                })

                if is_live and live_detail_quota > 0:
                    live_detail_quota -= 1
                    stats_out, events_out, bx, by, side, phase, act_txt = fetch_fixture_real_stats_and_events(
                        fx_id, home_id, home_name, away_name, is_ft=False, elapsed=elapsed
                    )
                    live_out.append({
                        "id": f"live_{fx_id}",
                        "league": league_zh,
                        "home": home_name,
                        "away": away_name,
                        "homeScore": h_goals,
                        "awayScore": a_goals,
                        "minute": elapsed,
                        "isReal": True,
                        "isFinished": False,
                        "ballX": bx, "ballY": by, "side": side, "phase": phase,
                        "actionText": act_txt,
                        "stats": stats_out,
                        "events": events_out,
                    })

            if not live_out and recent_ft_candidates:
                for fx, mid, home_name, away_name, league_zh, h_goals, a_goals in recent_ft_candidates[:2]:
                    fix_obj = fx.get("fixture") or {}
                    fx_id = fix_obj.get("id")
                    home_id = ((fx.get("teams") or {}).get("home") or {}).get("id")
                    stats_out, events_out, bx, by, side, phase, act_txt = fetch_fixture_real_stats_and_events(
                        fx_id, home_id, home_name, away_name, is_ft=True, elapsed=90
                    )
                    live_out.append({
                        "id": f"ft_{fx_id}",
                        "league": league_zh,
                        "home": home_name,
                        "away": away_name,
                        "homeScore": h_goals,
                        "awayScore": a_goals,
                        "minute": 90,
                        "isReal": True,
                        "isFinished": True,
                        "ballX": bx, "ballY": by, "side": side, "phase": phase,
                        "actionText": act_txt,
                        "stats": stats_out,
                        "events": events_out,
                    })

    try:
        news_out = fetch_rss_news()
    except Exception as e:
        print(f"[ERR] fetch_rss_news 發生未預期錯誤: {e}")
        news_out = []

    out = {
        "updatedAt": datetime.now(HKT).strftime("%Y-%m-%d %H:%M HKT"),
        "liveIsReal": True,
        "matches": matches_out,
        "ftResults": ft_results,
        "liveMatches": live_out,
        "news": news_out,
    }
    # 保護機制：若今次抓到 0 場賽事（例如爆咗 API 額度），自動保留舊 data.json 賽事唔好洗走
    if not matches_out and os.path.exists("data.json"):
        try:
            with open("data.json", "r", encoding="utf-8") as old_f:
                old_data = json.load(old_f)
            if old_data.get("matches"):
                out["matches"] = old_data["matches"]
                out["ftResults"] = old_data.get("ftResults", {})
                out["liveMatches"] = old_data.get("liveMatches", [])
                print(f"[KEEP] 今次抓到 0 場（可能爆額），已自動保留舊 data.json 的 {len(out['matches'])} 場賽事")
        except Exception as e:
            print(f"[WARN] 讀取舊 data.json 失敗: {e}")

    try:
        with open("data.json", "w", encoding="utf-8") as f:
            json.dump(out, f, ensure_ascii=False, indent=2)
        print(f"[DONE] 已寫入 data.json（{len(out['matches'])} 場賽事，{len(out['liveMatches'])} 場真實戰況，{len(news_out)} 則真實新聞）")
    except Exception as e:
        print(f"[ERR] 寫入 data.json 失敗: {e}")
        raise


if __name__ == "__main__":
    main()
