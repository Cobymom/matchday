import json
import os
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
}


def translate_team_hk(name_en):
    if not name_en:
        return ""
    if name_en in TEAM_ZH_MAP:
        return TEAM_ZH_MAP[name_en]
    low = name_en.lower()
    for en, zh in TEAM_ZH_MAP.items():
        if en.lower() in low:
            return zh
    return name_en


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
    if not API_FOOTBALL_KEY:
        print("[WARN] 未設定 API_FOOTBALL_KEY，跳過 API-Football 賽程抓取。")
        return []
    today_hkt = datetime.now(HKT).strftime("%Y-%m-%d")
    try:
        resp = requests.get(
            "https://v3.football.api-sports.io/fixtures",
            headers={"x-apisports-key": API_FOOTBALL_KEY},
            params={"date": today_hkt, "timezone": "Asia/Hong_Kong"},
            timeout=20,
        )
        resp.raise_for_status()
        data = resp.json()
        fixtures = data.get("response") or []
        print(f"[OK] API-Football 抓到今日共 {len(fixtures)} 場全球賽事")

        # 過濾只保留馬會常開聯賽；若當日全部休賽則退回全球賽事
        hkjc_only = [fx for fx in fixtures if fx["league"]["id"] in HKJC_LEAGUE_IDS]
        pool = hkjc_only if hkjc_only else fixtures
        pool.sort(key=lambda fx: (status_rank(fx["fixture"]["status"]["short"]), fx["fixture"]["timestamp"]))
        print(f"[OK] 篩選馬會常開聯賽後保留 {len(pool)} 場（未開波已排最前）")
        return pool
    except Exception as e:
        print(f"[ERR] API-Football 抓取失敗: {e}")
        return []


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
    """從 BBC Sport 及 Sky Sports 免費官方 RSS 抓取真實全球足球新聞（附原始連結）"""
    feeds = [
        ("BBC SPORT", "https://feeds.bbci.co.uk/sport/football/rss.xml"),
        ("SKY SPORTS", "https://www.skysports.com/rss/12040"),
    ]
    items_out = []
    for source_name, feed_url in feeds:
        try:
            resp = requests.get(feed_url, timeout=12, headers={"User-Agent": "Mozilla/5.0"})
            resp.raise_for_status()
            root = ET.fromstring(resp.content)
            for item in root.findall(".//item")[:5]:
                title = (item.findtext("title") or "").strip()
                desc = (item.findtext("description") or "").strip()
                link = (item.findtext("link") or "").strip()
                if not title:
                    continue
                is_injury = any(k in (title + " " + desc).lower() for k in ["injur", "ban", "suspend", "miss", "doubt", "out"])
                items_out.append({
                    "id": f"rss_{len(items_out) + 1}",
                    "cat": "傷停速報" if is_injury else "盤口風聲",
                    "impact": "高影響" if is_injury else "參考",
                    "impactClass": "tag-tomato" if is_injury else "tag-green",
                    "verifyStatus": "verified",
                    "verifyLabel": "✓ 官方媒體 RSS",
                    "source": f"{source_name} · REAL RSS",
                    "title": title,
                    "summary": desc[:200] if desc else "點擊下方原始連結閱讀完整報導。",
                    "sources": [{"name": f"{source_name} 原文 ↗", "url": link or feed_url}],
                    "verifyQuery": title,
                })
        except Exception as e:
            print(f"[WARN] {source_name} RSS 讀取失敗: {e}")
    print(f"[OK] RSS 抓到 {len(items_out)} 則真實足球新聞")
    return items_out


def main():
    fixtures = fetch_api_fixtures()
    hkjc_list = fetch_hkjc_odds()

    matches_out = []
    ft_results = {}
    live_out = []
    pred_quota = 5  # 每次最多為頭 5 場未開波抓統計預測，慳住免費 API 額度

    for fx in fixtures[:30]:
        fid = f"api_{fx['fixture']['id']}"
        lid = fx["league"]["id"]
        league_zh = HKJC_LEAGUE_IDS.get(lid, fx["league"]["name"][:8])
        league_en = fx["league"]["name"].upper()[:10]
        home_en = fx["teams"]["home"]["name"]
        away_en = fx["teams"]["away"]["name"]

        # 優先採用馬會官方中文名與賠率；否則用香港常用中文譯名
        matched_hkjc = find_matching_hkjc(home_en, away_en, hkjc_list)
        home_name = (matched_hkjc.get("homeTeam") or {}).get("name_ch") if matched_hkjc else translate_team_hk(home_en)
        away_name = (matched_hkjc.get("awayTeam") or {}).get("name_ch") if matched_hkjc else translate_team_hk(away_en)
        code = matched_hkjc.get("frontEndId", f"API-{fx['fixture']['id']}") if matched_hkjc else f"API-{fx['fixture']['id']}"

        st = fx["fixture"]["status"]["short"]
        elapsed = fx["fixture"]["status"].get("elapsed") or 0
        is_ft = st in ("FT", "AET", "PEN")
        is_live = st in ("1H", "2H", "HT", "ET", "P", "BT", "LIVE")

        h_goals = fx["goals"]["home"] if fx["goals"]["home"] is not None else 0
        a_goals = fx["goals"]["away"] if fx["goals"]["away"] is not None else 0
        ht_h = (fx["score"]["halftime"]["home"] or 0)
        ht_a = (fx["score"]["halftime"]["away"] or 0)

        ko_dt = datetime.fromtimestamp(fx["fixture"]["timestamp"], tz=HKT)
        ko_str = ko_dt.strftime("%H:%M HKT")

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
            else (f"完場 {h_goals}-{a_goals}" if is_ft else ("已同步馬會賠率" if matched_hkjc else "真實賽程"))
        )
        extra_advice = ""
        if (not is_ft) and (not is_live) and pred_quota > 0:
            pred = fetch_api_prediction(fx["fixture"]["id"])
            if pred:
                consensus_str = pred["consensus"]
                extra_advice = f" · 數據建議：{pred['advice']}" if pred.get("advice") else ""
                pred_quota -= 1

        markets = build_markets(matched_hkjc, home_name, away_name)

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
            "injuryFull": f"聯賽：{fx['league']['name']} · 球場：{(fx['fixture']['venue'] or {}).get('name') or '待定'}{extra_advice}",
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
