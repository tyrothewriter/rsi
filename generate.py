"""สร้างหน้าเว็บ site/index.html จากรายชื่อหุ้นใน rsi_check.py"""
from datetime import datetime, timedelta, timezone
from pathlib import Path

import yfinance as yf

from rsi_check import WATCHLIST, rsi


def table(rows):
    if not rows:
        return "<p>ไม่มี</p>"
    body = "".join(
        f"<tr><td>{s.replace('.BK', '')}<br><small>{d}</small></td><td>{p:,.2f}</td>"
        f"<td class='{'red' if c <= -5 else ''}'>{c:+.2f}%</td>"
        f"<td class='{'red' if r < 30 else ''}'>{r:.1f}</td></tr>"
        for s, p, c, r, d in rows)
    return f"<table><tr><th>หุ้น</th><th>ราคา</th><th>เปลี่ยน</th><th>RSI</th></tr>{body}</table>"


rows, failed = [], []
for s in WATCHLIST:
    try:
        close = yf.Ticker(s).history(period="1y", auto_adjust=False)["Close"].dropna()
        last, prev = close.iloc[-1], close.iloc[-2]
        rows.append((s, last, (last / prev - 1) * 100, rsi(close), f"{close.index[-1]:%d/%m}"))
    except Exception as e:
        failed.append(s)
        print(s, e)

if not rows:
    raise SystemExit("ดึงข้อมูลไม่ได้เลย")  # หน้าเว็บเดิมจะยังอยู่

rows.sort(key=lambda x: x[2])
hit = [x for x in rows if x[3] < 30 or x[2] <= -5]
rest = [x for x in rows if x not in hit]
now = datetime.now(timezone(timedelta(hours=7)))
html = f"""<!doctype html><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>สแกนหุ้น</title>
<style>
body{{font-family:sans-serif;max-width:520px;margin:auto;padding:16px}}
table{{width:100%;border-collapse:collapse}}
td,th{{padding:8px;border-bottom:1px solid #ccc;text-align:right}}
td:first-child,th:first-child{{text-align:left}}
.red{{color:#c00;font-weight:bold}}
</style>
<h1>สแกนหุ้น</h1>
<p>อัปเดต {now:%d/%m/%Y %H:%M} น. (เวลาไทย)</p>
<h2>RSI ต่ำกว่า 30 หรือลงตั้งแต่ 5% ({len(hit)})</h2>{table(hit)}
<h2>ตัวอื่น</h2>{table(rest)}
<p>{'ดึงข้อมูลไม่ได้: ' + ', '.join(failed) if failed else ''}</p>"""

Path("site").mkdir(exist_ok=True)
Path("site/index.html").write_text(html, encoding="utf-8")
