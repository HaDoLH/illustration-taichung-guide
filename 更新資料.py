# -*- coding: utf-8 -*-
"""
更新資料.py — 抓「2026 台中國際插畫博覽會」最新展商資料，存成 data.js

用法：在這個資料夾雙擊，或在終端機執行  python 更新資料.py
原理：官網(illustrationtaipei.com)本身就是從 Supabase 資料庫「公開唯讀」抓展商資料，
      我們用同樣的方式(只讀、不寫入)抓一份快照，存到 data.js 讓網頁離線也能用。
隱私：只保留展商自己設定為「公開」的 IG / FB / 作品集網址；email 一律不收。
"""
import json
import re
import sys
import urllib.request
from datetime import datetime, timezone, timedelta
from pathlib import Path

SITE = "https://illustrationtaipei.com"
DB = "https://wbazcfeclouabkeqmfgc.supabase.co"
EVENT_ID = "68f1b00f-b149-4620-bb55-70adbdcf0907"   # 2026 台中國際插畫博覽會
IMG_PREFIX = DB + "/storage/v1/object/public/"      # 圖片網址共同開頭，存檔時拿掉省空間
HERE = Path(__file__).resolve().parent
UA = {"User-Agent": "Mozilla/5.0"}


def get(url, headers=None):
    req = urllib.request.Request(url, headers={**UA, **(headers or {})})
    with urllib.request.urlopen(req, timeout=60) as r:
        return r.read().decode("utf-8")


def find_key():
    """官網的公開金鑰(anon key)寫在主程式 JS 裡，每次改版檔名會變，所以每次重找"""
    html = get(SITE + "/taichung/exhibitors")
    js = re.search(r'/assets/index-[^"]+\.js', html).group(0)
    code = get(SITE + js)
    return re.search(r"eyJ[\w-]{20,}\.[\w-]{20,}\.[\w-]{20,}", code).group(0)


def short_img(u):
    """圖片網址只留後半段；網頁會再接上縮圖服務"""
    if u and u.startswith(IMG_PREFIX):
        return u[len(IMG_PREFIX):]
    return None


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    key = find_key()
    fields = ",".join([
        "id", "brand_name", "booth_number", "exhibitor_type", "nationality",
        "brand_introduction", "merchandise_service", "brand_logo",
        "instagram", "is_ig_public", "facebook", "is_facebook_public",
        "portfolio_url", "is_portfolio_public",
    ] + [f"portfolio_image_{i}" for i in range(1, 7)])
    url = f"{DB}/rest/v1/portfolios?select={fields}&event_id=eq.{EVENT_ID}&limit=3000"
    rows = json.loads(get(url, {"apikey": key}))

    out = []
    for r in rows:
        booth = (r.get("booth_number") or "").strip().upper()
        out.append({
            "id": r["id"],
            "n": (r.get("brand_name") or "").strip(),
            "b": booth,
            "t": "公司" if r.get("exhibitor_type") == "Company" else "創作者",
            "c": r.get("nationality") or "",
            "d": (r.get("brand_introduction") or "").strip(),
            "g": (r.get("merchandise_service") or "").strip(),
            "logo": short_img(r.get("brand_logo")),
            "img": [p for p in (short_img(r.get(f"portfolio_image_{i}")) for i in range(1, 7)) if p],
            # 只收「展商自己勾選公開」的連結
            "ig": r.get("instagram") if r.get("is_ig_public") else "",
            "fb": r.get("facebook") if r.get("is_facebook_public") else "",
            "web": r.get("portfolio_url") if r.get("is_portfolio_public") else "",
        })
    out.sort(key=lambda x: x["b"])

    now = datetime.now(timezone(timedelta(hours=8))).strftime("%Y-%m-%d %H:%M")
    js = ("/* 自動產生，請勿手改；重抓請執行 更新資料.py */\n"
          f"window.UPDATED = {json.dumps(now)};\n"
          f"window.EXHIBITORS = {json.dumps(out, ensure_ascii=False, separators=(',', ':'))};\n")
    (HERE / "data.js").write_text(js, encoding="utf-8")
    print(f"完成：{len(out)} 個展商，更新時間 {now}，已寫入 data.js")


if __name__ == "__main__":
    main()
