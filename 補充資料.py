# -*- coding: utf-8 -*-
"""
補充資料.py — 官方攤位圖上有、但大會官網「台中場」還沒建檔的創作者，產生 extra.js

做法：
  1. 名單（攤位號、名稱、國籍）依官方紙本攤位圖「GUIDEMAP 地圖與參展品牌」手動整理在下面的 LIST。
  2. 到大會資料庫找「同名」的往年紀錄（2026 台北場、2025 台中場），那是創作者自己填給大會的，
     有 IG、大頭貼、作品圖和介紹，就沿用最新一筆；找不到的只放名稱和攤位。
  3. 網頁載入時：官網台中場之後補上同一攤 → 自動以官網為準，這裡的資料會被略過，收藏會搬過去。

用法：python 補充資料.py   （只讀大會資料庫，不寫入）
"""
import json, sys, urllib.parse, importlib.util
from datetime import datetime, timezone, timedelta
from pathlib import Path

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("upd", HERE / "更新資料.py")
upd = importlib.util.module_from_spec(spec); spec.loader.exec_module(upd)

# 攤位號：(攤位圖上的名稱, 國籍, 資料庫裡要比對的「完全相同」品牌名稱們)
LIST = {
    "A-502": ("米乾mi｜晨日工作室", "TW", ["米乾mi｜晨日工作室"]),
    "A-503": ("ASAKO 麻籽", "HK", []),
    "A-505": ("Toballkidrawing", "HK", ["toballkidrawing"]),
    "A-614": ("非人製陶 NONHUMANMONSTER", "TW", ["非人製陶 NONHUMANMONSTER"]),
    "A-716": ("阿歾Amo", "TW", ["阿歾Amo"]),
    "A-905": ("隅生心工", "TW", []),
    "A-1009": ("梅刺插畫設計工作室", "TW", ["梅刺插畫設計工作室"]),
    "A-1010": ("Gyung Studio", "KR", ["Gyung Studio"]),
    "A-1016": ("kimok", "KR", []),
    "A-1101": ("Jelly Land", "KR", []),
    "A-1103": ("HANABI", "KR", ["HANABI"]),
    "A-1113": ("Being With You", "KR", []),
    "A-1204": ("STUMOOH", "TH", ["STUMOOH"]),
    "A-1214": ("UNMELT", "TH", []),
    "B-218": ("酷樂村 Sleepyville Critters X 布漾Bu Young", "TW", []),
    "B-413": ("查高插畫ChaKao", "TW", ["查高插畫ChaKao", "查高ChaKao"]),
    "B-415": ("貓和工作室", "TW", []),
    "B-417": ("一二土作 One Two Ceramic", "TW", []),
    "B-419": ("AA製陶", "TW", []),
    "B-514": ("懶得走鹿Lazydeerrrrr", "TW", []),
    "B-517": ("Wincy Lee", "HK", []),
    "B-702": ("Kazel水彩手繪", "MY", ["Kazel水彩手繪"]),
    "B-1009": ("Myocat_market", "KR", []),
    "B-1107": ("尹先", "TW", ["尹先"]),
    "B-1205": ("BLUE流", "TW", []),
    "C-221": ("梅康米Mekamee", "TW", []),
    "C-322": ("yoshi!", "TW", []),
    "C-519": ("山東饅頭/Sentimental", "TW", ["山東饅頭/Sentimental"]),
    "C-521": ("Corner Islet 隅島", "TW", ["Corner Islet 隅島"]),
    "C-608": ("JINART", "TW", ["JINART"]),
    "C-626": ("楓芸手作文具坊", "TW", []),
    "C-723": ("fafa製造所", "TW", []),
}
# 2026-12-21 從大會官方 IG（@illustration_taipei）介紹貼文內文整理：「攤位號 名稱 @帳號」
# 官方沒標記的：B-1205 BLUE流（用 IG 搜尋名稱完全相同的 comickerblue）
IG = {
    "A-502": "rice_is_beautiful", "A-503": "asakodraws", "A-505": "toballkidrawing", "A-614": "nonhumanmonster",
    "A-716": "amo_0514", "A-905": "noland10231212", "A-1009": "meitzu0813", "A-1010": "gyung_studio",
    "A-1016": "kimokokokok", "A-1101": "jelly_land_192", "A-1103": "hanabi_crayon", "A-1113": "le_being",
    "A-1204": "stumooh", "A-1214": "unmelt", "B-218": "sleepyville_critters", "B-413": "chakao11",
    "B-415": "cat_box_studio", "B-417": "onetwo.ceramic", "B-419": "aa_pottery__", "B-514": "lazydeerrrrr",
    "B-517": "sze_si1", "B-702": "kazel_", "B-1009": "myocat_market", "B-1107": "roxanne21___",
    "B-1205": "comickerblue", "C-221": "mekameeee", "C-322": "yoshi___ooo", "C-519": "sentimentaldraws",
    "C-521": "corner_islet", "C-608": "jinart2018", "C-626": "foryou__diy", "C-723": "fafa_handbook",
}
# 大會官方 IG 介紹這位創作者的貼文
POST = {
    "C-723": "DhC3Gy0E4mV", "C-626": "DhAO254E9uY", "C-608": "Dg9qHRFE64u", "C-521": "Dg7Ip-nEyXw",
    "C-519": "Dg7FTvbExBW", "A-716": "Dg4uLHik1HH", "C-322": "Dg17oBhiK1U", "B-702": "DgxDNeVIOuT",
    "C-221": "Dgw8bSXk1hE", "A-505": "DguecYhoJZZ", "A-1010": "DguecYhoJZZ", "A-1214": "DguecYhoJZZ",
    "B-1205": "DguNVkwE7kT", "B-1107": "Dgrr4yqk4NF", "B-1009": "DgpKhYCE-4f", "B-514": "DgcSo_qoDkL",
    "B-517": "DgcSo_qoDkL", "B-419": "DgZtyUAoKrQ", "B-415": "DgZm5N5E6Yz", "B-417": "DgZm5N5E6Yz",
    "B-413": "DgZm6hAE6km", "B-218": "DgUkMt4CC9H", "A-1204": "DgM10sIoPjq", "A-1113": "DgKRFGiIHG6",
    "A-1101": "DgKKLEoE84m", "A-1103": "DgKKLEoE84m", "A-1016": "DgHvnAnI3JW", "A-1009": "DgHo01lI5f-",
    "A-905": "DgFEDgJo466", "A-614": "Df9VluXoKz0", "A-502": "Df4S2lEoINB", "A-503": "Df4S2lEoINB",
}
ig_url = lambda b: f"https://www.instagram.com/{IG[b]}/" if b in IG else ""
post_url = lambda b: f"https://www.instagram.com/p/{POST[b]}/" if b in POST else ""
# IG 大頭貼（avatars\<攤位號>.jpg，由使用者同意擷取；沒有往年大會 Logo 的才用）
AV = HERE / "avatars"
# 往年場次，越前面越優先（越新）
EVENTS = {
    "2026 台北國際插畫博覽會": "大會 2026 台北場",
    "2025台中國際插畫博覽會": "大會 2025 台中場",
}
FIELDS = ("id,brand_name,booth_number,event_id,exhibitor_type,nationality,brand_introduction,merchandise_service,"
          "brand_logo,instagram,is_ig_public,facebook,is_facebook_public,portfolio_url,is_portfolio_public,"
          + ",".join(f"portfolio_image_{i}" for i in range(1, 7)))


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    key = upd.find_key(); H = {"apikey": key}
    ev_rows = json.loads(upd.get(f"{upd.DB}/rest/v1/events?select=*&limit=50", H))
    ev_name = {}
    for e in ev_rows:
        nm = next((v for k, v in e.items() if "name" in k or "title" in k), "")
        if isinstance(nm, str) and nm.startswith("{"): nm = json.loads(nm)
        ev_name[e["id"]] = (nm.get("zh-TW") if isinstance(nm, dict) else str(nm)).strip()
    rank = {name: i for i, name in enumerate(EVENTS)}

    out = []
    for booth, (name, country, match) in LIST.items():
        rec = None
        for brand in match:
            q = urllib.parse.quote(brand)
            rows = json.loads(upd.get(f"{upd.DB}/rest/v1/portfolios?select={FIELDS}&brand_name=eq.{q}&limit=20", H))
            rows = [r for r in rows if ev_name.get(r["event_id"]) in EVENTS and r["event_id"] != upd.EVENT_ID]
            for r in rows:
                if rec is None or rank[ev_name[r["event_id"]]] < rank[ev_name[rec["event_id"]]]:
                    rec = r
        if rec:
            out.append({
                "id": rec["id"], "n": name, "b": booth,
                "t": "公司" if rec.get("exhibitor_type") == "Company" else "創作者",
                "c": rec.get("nationality") or country,
                "d": (rec.get("brand_introduction") or "").strip(),
                "g": (rec.get("merchandise_service") or "").strip(),
                "logo": upd.short_img(rec.get("brand_logo")),
                "img": [p for p in (upd.short_img(rec.get(f"portfolio_image_{i}")) for i in range(1, 7)) if p],
                "ig": (rec.get("instagram") if rec.get("is_ig_public") else "") or ig_url(booth),
                "fb": rec.get("facebook") if rec.get("is_facebook_public") else "",
                "web": rec.get("portfolio_url") if rec.get("is_portfolio_public") else "",
                "x": 1, "src": EVENTS[ev_name[rec["event_id"]]], "post": post_url(booth),
            })
            print(f"{booth} {name} ← {EVENTS[ev_name[rec['event_id']]]}")
        else:
            out.append({"id": "x-" + booth, "n": name, "b": booth, "t": "創作者", "c": country,
                        "d": "", "g": "", "logo": f"avatars/{booth}.jpg" if (AV / f"{booth}.jpg").exists() else None,
                        "img": [], "ig": ig_url(booth), "fb": "", "web": "",
                        "x": 1, "src": "官方攤位圖", "post": post_url(booth)})
            print(f"{booth} {name}（只有名稱）")

    now = datetime.now(timezone(timedelta(hours=8))).strftime("%Y-%m-%d %H:%M")
    js = ("/* 自動產生，請勿手改；重做請執行 補充資料.py */\n"
          f"window.EXTRA_UPDATED = {json.dumps(now)};\n"
          f"window.EXTRA = {json.dumps(out, ensure_ascii=False, separators=(',', ':'))};\n")
    (HERE / "extra.js").write_text(js, encoding="utf-8")
    print(f"完成：{len(out)} 位（有往年資料 {sum(1 for o in out if o['logo'])} 位），已寫入 extra.js")


if __name__ == "__main__":
    main()
