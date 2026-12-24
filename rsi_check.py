"""เช็ค RSI และ % เปลี่ยนแปลงของราคาล่าสุดเทียบราคาปิดวันก่อนหน้า

ติดตั้ง:  pip install yfinance pandas
ใช้งาน:   python rsi_check.py AAPL NVDA PTT.BK
"""
import sys

import pandas as pd
import yfinance as yf

RSI_PERIOD = 14
WATCHLIST = "AMA.BK COM7.BK ERW.BK III.BK ILM.BK KLINIQ.BK STA.BK SYNEX.BK WHA.BK".split()


def rsi(close: pd.Series, period: int = RSI_PERIOD) -> float:
    """RSI แบบ Wilder"""
    delta = close.diff().dropna()
    gain = delta.clip(lower=0)
    loss = -delta.clip(upper=0)

    def wilder(s: pd.Series) -> float:
        avg = s.iloc[:period].mean()          # ค่าเริ่มต้น = ค่าเฉลี่ยธรรมดา
        for value in s.iloc[period:]:
            avg = (avg * (period - 1) + value) / period
        return avg

    avg_gain, avg_loss = wilder(gain), wilder(loss)
    if avg_loss == 0:
        return 100.0 if avg_gain > 0 else 50.0
    return 100 - 100 / (1 + avg_gain / avg_loss)


def check(symbol: str) -> None:
    data = yf.Ticker(symbol).history(period="1y", interval="1d", auto_adjust=False)
    close = data["Close"].dropna() if not data.empty else pd.Series(dtype=float)
    if len(close) <= RSI_PERIOD:
        print(f"{symbol}: ไม่พบข้อมูลหรือข้อมูลไม่พอ")
        return

    last, prev = close.iloc[-1], close.iloc[-2]
    change = (last - prev) / prev * 100
    value = rsi(close)

    direction = "ขึ้น" if change > 0 else "ลง" if change < 0 else "ไม่เปลี่ยน"
    zone = "Overbought" if value >= 70 else "Oversold" if value <= 30 else "ปกติ"

    print(f"{symbol} (ข้อมูลวันที่ {close.index[-1]:%Y-%m-%d})")
    print(f"  ราคาล่าสุด   : {last:,.2f}")
    print(f"  ราคาปิดก่อนหน้า: {prev:,.2f}")
    print(f"  เปลี่ยนแปลง   : {direction} {abs(change):.2f}%")
    print(f"  RSI({RSI_PERIOD})      : {value:.2f} ({zone})\n")


if __name__ == "__main__":
    symbols = sys.argv[1:] or WATCHLIST
    for s in symbols:
        try:
            check(s.upper())
        except Exception as e:
            print(f"{s}: เกิดข้อผิดพลาด - {e}")
