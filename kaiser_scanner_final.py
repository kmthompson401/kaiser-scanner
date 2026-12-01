import json, requests, time
from datetime import datetime, timezone
FIREBASE_URL = "https://kaiser-scanner-default-rtdb.firebaseio.com"
# Yahoo Finance mapping: Kaiser symbol -> Yahoo ticker
MAP = {
"frxEURUSD":"EURUSD=X","frxGBPUSD":"GBPUSD=X","frxUSDJPY":"USDJPY=X","frxAUDUSD":"AUDUSD=X","frxUSDCAD":"USDCAD=X","frxUSDCHF":"USDCHF=X","frxNZDUSD":"NZDUSD=X","frxEURGBP":"EURGBP=X","frxEURJPY":"EURJPY=X","frxGBPJPY":"GBPJPY=X","frxAUDJPY":"AUDJPY=X","frxEURAUD":"EURAUD=X","frxGBPAUD":"GBPAUD=X","frxEURCAD":"EURCAD=X","frxGBPCAD":"GBPCAD=X","frxAUDCAD":"AUDCAD=X","frxNZDJPY":"NZDJPY=X","frxCADJPY":"CADJPY=X","frxCHFJPY":"CHFJPY=X","frxEURCHF":"EURCHF=X","frxGBPCHF":"GBPCHF=X","frxAUDCHF":"AUDCHF=X","frxXAUUSD":"GC=F","frxXAGUSD":"SI=F","frxUS30":"^DJI","frxUS100":"^NDX","frxUS500":"^GSPC","frxUK100":"^FTSE","frxGER40":"^GDAXI","frxJPN225":"^N225","frxAUS200":"^AXJO",
}
HEAD = {"User-Agent":"Mozilla/5.0"}
def yahoo_candle(ticker, interval):
    try:
        url = f"https://query1.finance.yahoo.com/v8/finance/chart/{ticker}?range=5y&interval={interval}"
        r = requests.get(url, headers=HEAD, timeout=20)
        j = r.json(); res = j["chart"]["result"][0]
        q = res["indicators"]["quote"][0]
        opens, closes = q["open"], q["close"]
        # find last closed candle (last non-None)
        idx = -1
        while idx >= -len(closes) and closes[idx] is None: idx -= 1
        prev_idx = idx-1
        while prev_idx >= -len(closes) and closes[prev_idx] is None: prev_idx -= 1
        return {"open": float(opens[prev_idx]), "close": float(closes[prev_idx])}
    except Exception as e:
        print(f"yahoo err {ticker} {interval} {e}"); return None
results=[]
for sym, ticker in MAP.items():
    m = yahoo_candle(ticker, "1mo"); w = yahoo_candle(ticker, "1wk"); d = yahoo_candle(ticker, "1d")
    if not m or not w or not d: print(f"skip {sym}"); continue
    def dir(c): return "BULL" if c["close"]>c["open"] else "BEAR" if c["close"]<c["open"] else "FLAT"
    md, wd, dd = dir(m), dir(w), dir(d)
    temp = (md==wd==dd and md!="FLAT")
    results.append({"symbol": sym, "m1": md, "w1": wd, "d1": dd, "temporary": temp, "turbo": temp, "status": ("READY "+md+" TURBO" if temp else "WAIT")})
    print(sym, md, wd, dd, "TEMP" if temp else "")
    time.sleep(0.2)
payload={"updated": datetime.now(timezone.utc).isoformat(), "source":"kaiser-yahoo-stable-v3", "pairs": results, "count": len(results), "note":"Synthetics skipped - Deriv blocks Railway IP (Cloudflare 520). Forex/Gold/Indices via Yahoo."}
r=requests.put(f"{FIREBASE_URL}/scanner.json", json=payload, timeout=30)
print("Firebase push:", r.status_code, r.text[:300])
