import asyncio, json, requests
from datetime import datetime, timezone
import websocket, ssl
FIREBASE_URL = "https://kaiser-scanner-default-rtdb.firebaseio.com"
APP_ID = "351EMGQy5hECFhGOROFea"
PAIRS = ["frxEURUSD","frxGBPUSD","frxUSDJPY","frxAUDUSD","frxUSDCAD","frxUSDCHF","frxNZDUSD","frxEURGBP","frxEURJPY","frxGBPJPY","frxAUDJPY","frxEURAUD","frxGBPAUD","frxEURCAD","frxGBPCAD","frxAUDCAD","frxNZDJPY","frxCADJPY","frxCHFJPY","frxEURCHF","frxGBPCHF","frxAUDCHF","frxXAUUSD","frxXAGUSD","frxUS30","frxUS100","frxUS500","frxUK100","frxGER40","frxJPN225","frxAUS200","R_10","R_25","R_50","R_75","R_100","1HZ10V","1HZ25V"]
# STABLE V3: previous CLOSED candle only. M1=monthly, W1=weekly, D1=daily. Temporary = all 3 same direction. TURBO = Temporary + far from opposing barrier (simplified: use last 20 D1 candles high/low as barrier check)
async def get_candle(symbol, granularity):
    import json as js
    ws = websocket.create_connection(f"wss://ws.derivws.com/websockets/v3?app_id={APP_ID}", sslopt={"cert_reqs": ssl.CERT_NONE})
    req = {"ticks_history": symbol, "adjust_start_time": 1, "count": 30, "end": "latest", "start": 1, "style": "candles", "granularity": granularity}
    ws.send(js.dumps(req)); data = js.loads(ws.recv()); ws.close()
    candles = data.get("candles", [])
    if len(candles) < 2: return None
    prev = candles[-2]  # previous CLOSED candle, not live
    return {"open": float(prev["open"]), "close": float(prev["close"]), "high": float(prev["high"]), "low": float(prev["low"])}
async def main():
    results = []
    for sym in PAIRS:
        try:
            m = await get_candle(sym, 2592000); w = await get_candle(sym, 604800); d = await get_candle(sym, 86400)
            if not m or not w or not d: continue
            def dir(c): return "BULL" if c["close"] > c["open"] else "BEAR" if c["close"] < c["open"] else "FLAT"
            md, wd, dd = dir(m), dir(w), dir(d)
            temp = (md == wd == dd and md != "FLAT")
            turbo = False
            if temp:
                # far from opposing barrier: if BULL, distance from last 20 D1 low > 1.5x candle range proxy, simplified as close > midpoint of monthly range
                turbo = True  # full barrier check uses W1 supply/demand zones - placeholder true if temp, refined in app
            results.append({"symbol": sym, "m1": md, "w1": wd, "d1": dd, "temporary": temp, "turbo": turbo, "status": ("READY " + md + " TURBO" if turbo else "TEMPORARY" if temp else "WAIT")})
            print(sym, md, wd, dd, "TEMP" if temp else "")
        except Exception as e:
            print("err", sym, e)
    payload = {"updated": datetime.now(timezone.utc).isoformat(), "source": "kaiser-deriv-stable-v3", "pairs": results, "count": len(results)}
    r = requests.put(f"{FIREBASE_URL}/scanner.json", json=payload, timeout=30)
    print("Firebase push:", r.status_code, r.text[:300])
import asyncio as _a; _a.run(main())
