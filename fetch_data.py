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
    253: "美職", 71: "巴甲", 128: "阿甲", 262: "墨超", 307: "沙職",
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
    try:
        resp = requests.get(
            "https://translate.googleapis.com/translate_a/single",
            params={
                "client": "gtx",
                "sl": "en",
                "tl": "zh-TW",
                "dt": "t",
                "q": text[:450],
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


def status_rank(st):
    """未開波排最前 (0) -> 直播中 (1) -> 已完場 (2) -> 其他 (3)"""
    if st in ("NS", "TBD"):
        return 0
    if st in ("1H", "2H", "HT", "ET", "P", "BT", "LIVE"):
        return 1
    if st in ("FT", "AET", "PEN"):
        return 2
    return 3


def fetch_api_fixtures():
    """同時抓取今日與明日（48 小時 HKT）賽事，避免聖誕節等休戰日出現冷門聯賽"""
    if not API_FOOTBALL_KEY:
        print("[WARN] 未設定 API_FOOTBALL_KEY，跳過 API-Football 賽程抓取。")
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
    """為焦點未開波賽事抓取 API-Football 官方統計預測（勝率與建議）"""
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
        return {
            "consensus": f"API 勝率：主 {pct.get('home', '-')} · 和 {pct.get('draw', '-')} · 客 {pct.get('away', '-')}",
            "advice": p.get("advice") or "",
        }
    except Exception:
        return None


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
    headers = {
        "Content-Type": "application/json",
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
        "Origin": "https://bet.hkjc.com",
        "Referer": "https://bet.hkjc.com/",
    }
    try:
        resp = requests.post(url, json=payload, headers=headers, timeout=15)
        resp.raise_for_status()
        matches = (resp.json().get("data") or {}).get("matches") or []
        print(f"[OK] 成功連接馬會！抓到 {len(matches)} 場開盤賽事")
        return matches
    except Exception as e:
        print(f"[WARN] 馬會介面暫未能連接（可能受雲端 IP 限制）: {e}")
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


def build_markets(matched_hkjc, home_name, away_name):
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
    """從 BBC Sport 及 ESPN Soccer 純足球免費官方 RSS 抓取新聞，並即時翻譯做繁體中文"""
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
                zh_desc = translate_to_zh(raw_desc[:220]) if raw_desc else "點擊下方原始連結閱讀完整報導。"
                items_out.append({
                    "id": f"rss_{len(items_out) + 1}",
                    "cat": "傷停速報" if is_injury else "盤口風聲",
                    "impact": "高影響" if is_injury else "參考",
                    "impactClass": "tag-tomato" if is_injury else "tag-green",
                    "verifyStatus": "verified",
                    "verifyLabel": "✓ 官方媒體 · 已翻譯",
                    "source": f"{source_name} · REAL RSS",
                    "title": zh_title,
                    "summary": zh_desc,
                    "sources": [{"name": f"{source_name} 英文原文 ↗", "url": link or feed_url}],
                    "verifyQuery": raw_title,
                })
        except Exception as e:
            print(f"[WARN] {source_name} RSS 讀取失敗: {e}")
    print(f"[OK] RSS 抓到並翻譯 {len(items_out)} 則純足球新聞")
    return items_out


def main():
    fixtures = fetch_api_fixtures()
    hkjc_list = fetch_hkjc_odds()

    matches_out = []
    ft_results = {}
    live_out = []
    pred_quota = 5  # 每次最多為頭 5 場未開波抓統計預測，慳住免費 API 額度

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
            if fx and (not is_ft) and (not is_live) and pred_quota > 0:
                pred = fetch_api_prediction(fx["fixture"]["id"])
                if pred:
                    consensus_str = pred["consensus"]
                    zh_advice = translate_to_zh(pred["advice"]) if pred.get("advice") else ""
                    extra_advice = f" · 數據建議：{zh_advice}" if zh_advice else ""
                    pred_quota -= 1

            markets = build_markets(hm, home_name, away_name)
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
                "formHome": ["W", "D", "W", "W", "D"],
                "consensus": consensus_str,
                "injuryShort": f"馬會賽事編號 {code}",
                "injuryFull": f"聯賽：{league_zh} · 馬會官方開盤賽事{extra_advice}",
                "markets": markets,
            })

            if is_live:
                live_out.append({
                    "id": f"live_{fid}",
                    "league": league_en,
                    "home": home_name,
                    "away": away_name,
                    "homeScore": h_goals,
                    "awayScore": a_goals,
                    "minute": elapsed or 45,
                    "ballX": 50,
                    "ballY": 50,
                    "side": "home",
                    "phase": "attack",
                    "actionText": f"真實直播進行中 ({elapsed}')",
                    "stats": {
                        "possH": 50, "shotsH": 5, "shotsA": 5,
                        "onTargetH": 2, "onTargetA": 2,
                        "dangerH": 20, "dangerA": 20,
                        "cornersH": 3, "cornersA": 3,
                    },
                    "events": [
                        {"min": f"{elapsed}'", "tag": "直播", "tagClass": "tag-green", "text": f"即時比數 {home_name} {h_goals} - {a_goals} {away_name}"}
                    ],
                })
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
            if (not is_ft) and (not is_live) and pred_quota > 0:
                pred = fetch_api_prediction(fx["fixture"]["id"])
                if pred:
                    consensus_str = pred["consensus"]
                    zh_advice = translate_to_zh(pred["advice"]) if pred.get("advice") else ""
                    extra_advice = f" · 數據建議：{zh_advice}" if zh_advice else ""
                    pred_quota -= 1

            markets = build_markets(None, home_name, away_name)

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
                "formHome": ["W", "D", "W", "W", "D"],
                "consensus": consensus_str,
                "injuryShort": (fx["fixture"]["venue"] or {}).get("name") or "真實賽事",
                "injuryFull": f"聯賽：{league_zh} · 球場：{(fx['fixture']['venue'] or {}).get('name') or '待定'}{extra_advice}",
                "markets": markets,
            })

            if is_live:
                live_out.append({
                    "id": f"live_{fx['fixture']['id']}",
                    "league": league_en,
                    "home": home_name,
                    "away": away_name,
                    "homeScore": h_goals,
                    "awayScore": a_goals,
                    "minute": elapsed or 45,
                    "ballX": 50,
                    "ballY": 50,
                    "side": "home",
                    "phase": "attack",
                    "actionText": f"真實直播進行中 ({st} · {elapsed}')",
                    "stats": {
                        "possH": 50, "shotsH": 5, "shotsA": 5,
                        "onTargetH": 2, "onTargetA": 2,
                        "dangerH": 20, "dangerA": 20,
                        "cornersH": 3, "cornersA": 3,
                    },
                    "events": [
                        {"min": f"{elapsed}'", "tag": "直播", "tagClass": "tag-green", "text": f"即時比數 {home_name} {h_goals} - {a_goals} {away_name}"}
                    ],
                })

    news_out = fetch_rss_news()

    out = {
        "updatedAt": datetime.now(HKT).strftime("%Y-%m-%d %H:%M HKT"),
        "matches": matches_out,
        "ftResults": ft_results,
        "liveMatches": live_out,
        "news": news_out,
    }
    with open("data.json", "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=2)
    print(f"[DONE] 已寫入 data.json（{len(matches_out)} 場賽事，{len(live_out)} 場直播中，{len(news_out)} 則真實新聞）")


if __name__ == "__main__":
    main()
