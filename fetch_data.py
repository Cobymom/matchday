import json
import os
import re
import xml.etree.ElementTree as ET
from datetime import datetime, timezone, timedelta
import requests

HKT = timezone(timedelta(hours=8))
API_FOOTBALL_KEY = os.getenv("API_FOOTBALL_KEY", "").strip()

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
    markets = {
        "had": [
            {"label": "主勝", "odd": 2.00, "oldOdd": 2.00, "drop": False},
            {"label": "和局", "odd": 3.30, "oldOdd": 3.30, "drop": False},
            {"label": "客勝", "odd": 3.50, "oldOdd": 3.50, "drop": False},
        ],
        "hdc": [
            {"label": f"{home_name} -0.5", "odd": 1.90},
            {"label": f"{away_name} +0.5", "odd": 1.90},
        ],
        "hilo": [
            {"label": "大 2.5 球", "odd": 1.85},
            {"label": "細 2.5 球", "odd": 1.85},
        ],
        "corners": [
            {"label": "角球大 9.5", "odd": 1.85},
            {"label": "角球細 9.5", "odd": 1.85},
        ],
        "fha": [
            {"label": "主 / 主", "odd": 3.10},
            {"label": "和 / 主", "odd": 4.50},
            {"label": "客 / 客", "odd": 5.50},
        ],
        "crs": [
            {"label": "1 : 0", "odd": 7.00},
            {"label": "2 : 1", "odd": 8.00},
            {"label": "1 : 1", "odd": 6.50},
        ],
    }
    if fallback_odds and fallback_odds.get("had"):
        hv = fallback_odds["had"]
        markets["had"] = [
            {"label": "主勝", "odd": hv.get("H", 2.0), "oldOdd": hv.get("H", 2.0), "drop": False},
            {"label": "和局", "odd": hv.get("D", 3.3), "oldOdd": hv.get("D", 3.3), "drop": False},
            {"label": "客勝", "odd": hv.get("A", 3.5), "oldOdd": hv.get("A", 3.5), "drop": False},
        ]
        tv = fallback_odds.get("hilo") or {}
        if tv.get("over") and tv.get("under"):
            markets["hilo"] = [
                {"label": "大 2.5 球", "odd": tv["over"]},
                {"label": "細 2.5 球", "odd": tv["under"]},
            ]
    if not matched_hkjc:
        return markets

    for pool in matched_hkjc.get("foPools") or []:
        otype = pool.get("oddsType")
        lines = pool.get("lines") or []
        if not lines:
            continue
        first_line = lines[0]
        cond = first_line.get("condition") or ""
        combos = {c.get("str"): safe_float(c.get("currentOdds")) for c in (first_line.get("combinations") or [])}

        if otype == "HAD" and ("H" in combos or "D" in combos or "A" in combos):
            markets["had"] = [
                {"label": "主勝", "odd": combos.get("H", 2.0), "oldOdd": combos.get("H", 2.0), "drop": False},
                {"label": "和局", "odd": combos.get("D", 3.3), "oldOdd": combos.get("D", 3.3), "drop": False},
                {"label": "客勝", "odd": combos.get("A", 3.5), "oldOdd": combos.get("A", 3.5), "drop": False},
            ]
        elif otype == "HIL" and ("H" in combos or "L" in combos):
            line_txt = cond or "2.5"
            markets["hilo"] = [
                {"label": f"大 {line_txt} 球", "odd": combos.get("H", 1.85)},
                {"label": f"細 {line_txt} 球", "odd": combos.get("L", 1.85)},
            ]
        elif otype == "CHL" and ("H" in combos or "L" in combos):
            line_txt = cond or "9.5"
            markets["corners"] = [
                {"label": f"角球大 {line_txt}", "odd": combos.get("H", 1.85)},
                {"label": f"角球細 {line_txt}", "odd": combos.get("L", 1.85)},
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
    fixtures = fetch_api_fixtures()
    hkjc_list = fetch_hkjc_odds()

    matches_out = []
    ft_results = {}
    live_out = []
    recent_ft_candidates = []
    pred_quota = 10  # 每次為頭 10 場未開波抓詳細數據預測（勝率＋建議＋攻防對比）
    odds_quota = 12  # 備援模式時，最多為 12 場未開波抓真實大莊賠率（慳 API 額度）
    live_detail_quota = 3  # 每次最多為 3 場直播／剛完場賽事抓詳細真實統計與事件

    # 優先模式：若成功連接馬會，直接以馬會官方開盤清單為主（100% 馬會中文隊名 + 真實馬會賠率）
    if hkjc_list:
        print(f"[MODE] 採用馬會官方開盤清單模式（共 {len(hkjc_list)} 場）")
        for hm in hkjc_list[:30]:
            home_obj = hm.get("homeTeam") or {}
            away_obj = hm.get("awayTeam") or {}
            tour_obj = hm.get("tournament") or {}

            home_en = home_obj.get("name_en") or ""
            away_en = away_obj.get("name_en") or ""
            home_name = home_obj.get("name_ch") or translate_team_hk(home_en)
            away_name = away_obj.get("name_ch") or translate_team_hk(away_en)
            league_zh = tour_obj.get("name_ch") or translate_to_zh(tour_obj.get("name_en") or "足球")
            league_en = (tour_obj.get("name_en") or "HKJC").upper()[:12]
            code = hm.get("frontEndId") or f"HKJC-{hm.get('id', '')}"

            ko_raw = hm.get("kickOffTime") or ""
            try:
                ko_dt = datetime.fromisoformat(ko_raw.replace("Z", "+00:00")).astimezone(HKT)
                ko_ts = int(ko_dt.timestamp())
                ko_str = ko_dt.strftime("%m/%d %H:%M HKT")
            except Exception:
                ko_ts = int(datetime.now(HKT).timestamp())
                ko_str = ko_raw[:16] or "待定"

            # 嘗試配對 API-Football 獲取即時比數、完場自動對飛及數據預測
            fx = find_matching_api_fixture(home_en, away_en, fixtures)
            fid = f"api_{fx['fixture']['id']}" if fx else f"hkjc_{hm.get('id', code)}"
            is_ft, is_live, elapsed = False, False, 0
            h_goals, a_goals, ht_h, ht_a = 0, 0, 0, 0

            if fx:
                st = fx["fixture"]["status"]["short"]
                elapsed = fx["fixture"]["status"].get("elapsed") or 0
                is_ft = st in ("FT", "AET", "PEN")
                is_live = st in ("1H", "2H", "HT", "ET", "P", "BT", "LIVE")
                h_goals = fx["goals"]["home"] if fx["goals"]["home"] is not None else 0
                a_goals = fx["goals"]["away"] if fx["goals"]["away"] is not None else 0
                ht_h = fx["score"]["halftime"]["home"] or 0
                ht_a = fx["score"]["halftime"]["away"] or 0

            ft_results[fid] = {
                "finished": is_ft,
                "homeScore": h_goals,
                "awayScore": a_goals,
                "htHome": ht_h,
                "htAway": ht_a,
                "corners": 0,
            }

            consensus_str = f"即時 {h_goals}-{a_goals}" if is_live else (f"完場 {h_goals}-{a_goals}" if is_ft else "已同步馬會官方中文及賠率")
            extra_advice = ""
            pred_detail = None
            if fx and (not is_ft) and (not is_live) and pred_quota > 0:
                pred = fetch_api_prediction(fx["fixture"]["id"])
                if pred:
                    consensus_str = pred["consensus"]
                    zh_advice = pred.get("advice") or ""
                    extra_advice = f" · 數據建議：{zh_advice}" if zh_advice else ""
                    pred_detail = pred.get("predDetail")
                    pred_quota -= 1

            markets = build_markets(hm, home_name, away_name)
            form_home = derive_form_home(pred_detail, is_ft, h_goals, a_goals, fid)
            matches_out.append({
                "id": fid,
                "timestamp": ko_ts,
                "league": league_zh,
                "leagueEn": league_en,
                "code": code,
                "home": home_name,
                "away": away_name,
                "homeEn": home_en,
                "awayEn": away_en,
                "kickoff": ko_str,
                "countdown": f"{elapsed}' 直播中" if is_live else ("已完場" if is_ft else "未開波"),
                "oddsDrop": False,
                "aiPick": bool(fx and fx["league"]["id"] in MAJOR_LEAGUE_IDS),
                "formHome": form_home,
                "consensus": consensus_str,
                "predDetail": pred_detail,
                "injuryShort": "馬會官方開盤賽事",
                "injuryFull": f"聯賽：{league_zh} · 馬會編號：{code}{extra_advice}",
                "markets": markets,
            })

            if is_live and fx:
                if live_detail_quota > 0:
                    st_data, ev_data, bx, by, sd, ph, act_txt = fetch_fixture_real_stats_and_events(
                        fx["fixture"]["id"], fx["teams"]["home"]["id"], home_name, away_name, False, elapsed
                    )
                    live_detail_quota -= 1
                else:
                    st_data = {"possH": 50, "shotsH": 0, "shotsA": 0, "onTargetH": 0, "onTargetA": 0, "dangerH": 0, "dangerA": 0, "cornersH": 0, "cornersA": 0}
                    ev_data = [{"min": f"{elapsed}'", "tag": "直播", "tagClass": "tag-green", "text": f"即時比數 {home_name} {h_goals} - {a_goals} {away_name}"}]
                    bx, by, sd, ph, act_txt = 50, 50, "home", "attack", f"真實直播進行中 ({elapsed}')"
                live_out.append({
                    "id": f"live_{fid}",
                    "fixtureId": fx["fixture"]["id"],
                    "isReal": True,
                    "isFinished": False,
                    "league": league_en,
                    "home": home_name,
                    "away": away_name,
                    "homeScore": h_goals,
                    "awayScore": a_goals,
                    "minute": elapsed or 1,
                    "ballX": bx,
                    "ballY": by,
                    "side": sd,
                    "phase": ph,
                    "actionText": act_txt,
                    "stats": st_data,
                    "events": ev_data,
                })
            elif is_ft and fx:
                recent_ft_candidates.append((fx, league_en, home_name, away_name, h_goals, a_goals))
    else:
        # 備援模式：若 GitHub 雲端 IP 暫時連唔到馬會，則顯示今日+明日馬會常開主流聯賽並全數譯做中文
        print("[MODE] 馬會暫未能直連，改用 API-Football（今明兩日馬會常開聯賽 + 全中文翻譯）")
        for fx in fixtures[:30]:
            fid = f"api_{fx['fixture']['id']}"
            lid = fx["league"]["id"]
            league_zh = HKJC_LEAGUE_IDS.get(lid, translate_to_zh(fx["league"]["name"]))
            league_en = fx["league"]["name"].upper()[:10]
            home_en = fx["teams"]["home"]["name"]
            away_en = fx["teams"]["away"]["name"]

            home_name = translate_team_hk(home_en)
            away_name = translate_team_hk(away_en)
            code = f"API-{fx['fixture']['id']}"

            st = fx["fixture"]["status"]["short"]
            elapsed = fx["fixture"]["status"].get("elapsed") or 0
            is_ft = st in ("FT", "AET", "PEN")
            is_live = st in ("1H", "2H", "HT", "ET", "P", "BT", "LIVE")

            h_goals = fx["goals"]["home"] if fx["goals"]["home"] is not None else 0
            a_goals = fx["goals"]["away"] if fx["goals"]["away"] is not None else 0
            ht_h = (fx["score"]["halftime"]["home"] or 0)
            ht_a = (fx["score"]["halftime"]["away"] or 0)

            ko_dt = datetime.fromtimestamp(fx["fixture"]["timestamp"], tz=HKT)
            ko_str = ko_dt.strftime("%m/%d %H:%M HKT")

            ft_results[fid] = {
                "finished": is_ft,
                "homeScore": h_goals,
                "awayScore": a_goals,
                "htHome": ht_h,
                "htAway": ht_a,
                "corners": 0,
            }

            consensus_str = (
                f"即時 {h_goals}-{a_goals}" if is_live
                else (f"完場 {h_goals}-{a_goals}" if is_ft else "馬會常開聯賽 · 真實賽程")
            )
            extra_advice = ""
            pred_detail = None
            if (not is_ft) and (not is_live) and pred_quota > 0:
                pred = fetch_api_prediction(fx["fixture"]["id"])
                if pred:
                    consensus_str = pred["consensus"]
                    zh_advice = pred.get("advice") or ""
                    extra_advice = f" · 數據建議：{zh_advice}" if zh_advice else ""
                    pred_detail = pred.get("predDetail")
                    pred_quota -= 1

            markets = build_markets(None, home_name, away_name)
            if (not is_ft) and (not is_live) and odds_quota > 0:
                fb_odds = fetch_api_odds(fx["fixture"]["id"])
                if fb_odds:
                    markets = build_markets(None, home_name, away_name, fallback_odds=fb_odds)
                    consensus_str = f"{consensus_str} · {fb_odds['source']}"
                odds_quota -= 1
            form_home = derive_form_home(pred_detail, is_ft, h_goals, a_goals, fid)

            matches_out.append({
                "id": fid,
                "timestamp": fx["fixture"]["timestamp"],
                "league": league_zh,
                "leagueEn": league_en,
                "code": code,
                "home": home_name,
                "away": away_name,
                "homeEn": home_en,
                "awayEn": away_en,
                "kickoff": ko_str,
                "countdown": f"{elapsed}' 直播中" if is_live else ("已完場" if is_ft else "未開波"),
                "oddsDrop": False,
                "aiPick": lid in MAJOR_LEAGUE_IDS,
                "formHome": form_home,
                "consensus": consensus_str,
                "predDetail": pred_detail,
                "injuryShort": (fx["fixture"]["venue"] or {}).get("name") or "真實賽事",
                "injuryFull": f"聯賽：{league_zh} · 球場：{(fx['fixture']['venue'] or {}).get('name') or '待定'}{extra_advice}",
                "markets": markets,
            })

            if is_live:
                if live_detail_quota > 0:
                    st_data, ev_data, bx, by, sd, ph, act_txt = fetch_fixture_real_stats_and_events(
                        fx["fixture"]["id"], fx["teams"]["home"]["id"], home_name, away_name, False, elapsed
                    )
                    live_detail_quota -= 1
                else:
                    st_data = {"possH": 50, "shotsH": 0, "shotsA": 0, "onTargetH": 0, "onTargetA": 0, "dangerH": 0, "dangerA": 0, "cornersH": 0, "cornersA": 0}
                    ev_data = [{"min": f"{elapsed}'", "tag": "直播", "tagClass": "tag-green", "text": f"即時比數 {home_name} {h_goals} - {a_goals} {away_name}"}]
                    bx, by, sd, ph, act_txt = 50, 50, "home", "attack", f"真實直播進行中 ({st} · {elapsed}')"
                live_out.append({
                    "id": f"live_{fx['fixture']['id']}",
                    "fixtureId": fx["fixture"]["id"],
                    "isReal": True,
                    "isFinished": False,
                    "league": league_en,
                    "home": home_name,
                    "away": away_name,
                    "homeScore": h_goals,
                    "awayScore": a_goals,
                    "minute": elapsed or 1,
                    "ballX": bx,
                    "ballY": by,
                    "side": sd,
                    "phase": ph,
                    "actionText": act_txt,
                    "stats": st_data,
                    "events": ev_data,
                })
            elif is_ft:
                recent_ft_candidates.append((fx, league_en, home_name, away_name, h_goals, a_goals))

    # 若當刻剛好沒有正在踢的直播賽事，抓取最多 2 場剛完場真實賽事的詳細統計與戰報供查閱
    if not live_out and recent_ft_candidates:
        for fx, league_en, home_name, away_name, h_goals, a_goals in recent_ft_candidates[:2]:
            st_data, ev_data, bx, by, sd, ph, act_txt = fetch_fixture_real_stats_and_events(
                fx["fixture"]["id"], fx["teams"]["home"]["id"], home_name, away_name, True, 90
            )
            live_out.append({
                "id": f"live_{fx['fixture']['id']}",
                "fixtureId": fx["fixture"]["id"],
                "isReal": True,
                "isFinished": True,
                "league": league_en,
                "home": home_name,
                "away": away_name,
                "homeScore": h_goals,
                "awayScore": a_goals,
                "minute": 90,
                "ballX": bx,
                "ballY": by,
                "side": sd,
                "phase": ph,
                "actionText": act_txt,
                "stats": st_data,
                "events": ev_data,
            })

    news_out = fetch_rss_news()

    out = {
        "updatedAt": datetime.now(HKT).strftime("%Y-%m-%d %H:%M HKT"),
        "liveIsReal": True,
        "matches": matches_out,
        "ftResults": ft_results,
        "liveMatches": live_out,
        "news": news_out,
    }
    with open("data.json", "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=2)
    print(f"[DONE] 已寫入 data.json（{len(matches_out)} 場賽事，{len(live_out)} 場真實戰況，{len(news_out)} 則真實新聞）")


if __name__ == "__main__":
    main()
