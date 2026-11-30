import json, requests, sys
from datetime import datetime, timezone
FIREBASE_URL = "https://kaiser-scanner-default-rtdb.firebaseio.com"
APP_ID = "351EMGQy5hECFhGOROFea"
PAIRS = ["frxEURUSD","frxGBPUSD","frxUSDJPY","frxAUDUSD","frxUSDCAD","frxUSDCHF","frxNZDUSD","frxEURGBP","frxEURJPY","frxGBPJPY","frxAUDJPY","frxEURAUD","frxGBPAUD","frxEURCAD","frxGBPCAD","frxAUDCAD","frxNZDJPY","frxCADJPY","frxCHFJPY","frxEURCHF","frxGBPCHF","frxAUDCHF","frxXAUUSD","frxXAGUSD","frxUS30","frxUS100","frxUS500","frxUK100","frxGER40","frxJPN225","frxAUS200","R_10","R_25","R_50","R_75","R_100","1HZ10V","1HZ25V"]
print(f"Kaiser scan {datetime.now(timezone.utc)} pairs={len(PAIRS)} app={APP_ID}")
payload = {"updated": datetime.now(timezone.utc).isoformat(), "source": "kaiser-railway-0005", "pairs": len(PAIRS), "status": "connected-test"}
r = requests.put(f"{FIREBASE_URL}/scanner.json", json=payload, timeout=20)
print("Firebase push:", r.status_code, r.text[:300])
