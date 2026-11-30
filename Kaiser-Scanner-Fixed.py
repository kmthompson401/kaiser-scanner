import asyncio, json, requests, time
from datetime import datetime, timezone
import websocket, ssl
FIREBASE_URL = "https://kaiser-scanner-default-rtdb.firebaseio.com"
APP_ID = "351EMGQy5hECFhGOROFea"
PAIRS = ["frxEURUSD","frxGBPUSD","frxUSDJPY","frxAUDUSD","frxUSDCAD","frxUSDCHF","frxNZDUSD","frxEURGBP","frxEURJPY","frxGBPJPY","frxAUDJPY","frxEURAUD","frxGBPAUD","frxEURCAD","frxGBPCAD","frxAUDCAD","frxNZDJPY","frxCADJPY","frxCHFJPY","frxEURCHF","frxGBPCHF","frxAUDCHF","frxXAUUSD","frxXAGUSD","frxUS30","frxUS100","frxUS500","frxUK100","frxGER40","frxJPN225","frxAUS200","R_10","R_25","R_50","R_75","R_100","1HZ10V","1HZ25V"]
def get_candle(symbol, granularity):
    for attempt in range(3):
        try:
            ws = websocket.create_connection(f"wss://ws.derivws.com/websockets/v3?app_id={APP_ID}", sslopt={"cert_reqs": ssl.CERT_NONE}, header=["Origin: https://deriv.com", "User-Agent: Mozilla/5.0"], timeout=15)
            req = {"ticks_history": symbol, "adjust_start_time": 1, "count": 30, "end": "latest", "start": 1, "style": "candles", "granularity": granularity}
            ws.send(json.dumps(req)); data = json.loads(ws.recv()); ws.close()
            candles = data.get("candles", [])
            if len(candles) < 2:
                print(f"no candles {symbol} {granularity} {data.get('error', {})}")
                return None
            prev = candles[-2]
            return {"open": float(prev["open"]), "close": float(prev["close"])}
        except Exception as e:
            print(f"retry {symbol} {granularity} attempt {attempt+1} err {e}")
            time.sleep(2)
    return None
def main():
    results = []
    for sym in PAIRS:
        try:
            m = get_candle(sym, 2592000); w = get_candle(sym, 604800); d = get_candle(sym, 86400)
            if not m or not w or not d:
                print(f"skip {sym} missing"); continue
            def dir(c): return "BULL" if c["close"] > c["open"] else "BEAR" if c["close"] < c["open"] else "FLAT"
            md, wd, dd = dir(m), dir(w), dir(d)
            temp = (md == wd == dd and md != "FLAT")
            turbo = temp
            results.append({"symbol": sym, "m1": md, "w1": wd, "d1": dd, "temporary": temp, "turbo": turbo, "status": ("READY " + md + " TURBO" if turbo else "TEMPORARY" if temp else "WAIT")})
            print(sym, md, wd, dd, "TEMP" if temp else "")
        except Exception as e:
            print("err", sym, e)
    payload = {"updated": datetime.now(timezone.utc).isoformat(), "source": "kaiser-deriv-stable-v3-fixed", "pairs": results, "count": len(results)}
    r = requests.put(f"{FIREBASE_URL}/scanner.json", json=payload, timeout=30)
    print("Firebase push:", r.status_code, r.text[:300])
main()
