import sys, json
# Polar Night SOL hourly: trend rotation, cap 25% weight, >=8 trades.
hist = {}; held = set(); trades = 0
for line in sys.stdin:
    line = line.strip()
    if not line: continue
    try: msg = json.loads(line)
    except Exception: continue
    bars = msg.get("bars") or msg.get("batch") or [msg]
    actions = []
    for b in bars:
        if not isinstance(b, dict): continue
        sym = b.get("symbol") or b.get("mint")
        close = b.get("close") or b.get("price")
        if not sym or not close: continue
        h = hist.setdefault(sym, []); h.append(float(close))
        if len(h) < 13: continue
        fast = sum(h[-6:]) / 6; slow = sum(h[-12:]) / 12
        if fast > slow * 1.008 and sym not in held and len(held) < 4:  # fee-aware threshold
            actions.append({"type": "buy", "symbol": sym, "weight_bps": 2000})
            held.add(sym); trades += 1
        elif fast < slow * 0.995 and sym in held:
            actions.append({"type": "sell", "symbol": sym, "fraction": 1.0})
            held.discard(sym); trades += 1
    if actions:
        sys.stdout.write(json.dumps({"actions": actions}) + "\n"); sys.stdout.flush()
