import sys, json
# Solana Sprint II: slower trend + dip entry, cap 25% weight, >=8 trades.
hist = {}; held = set()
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
        if len(h) < 25: continue
        fast = sum(h[-8:]) / 8; slow = sum(h[-24:]) / 24
        dip = h[-1] < min(h[-6:-1]) * 0.965  # deeper dip only
        if (fast > slow or dip) and sym not in held and len(held) < 4:
            actions.append({"type": "buy", "symbol": sym, "weight_bps": 2000}); held.add(sym)
        elif fast < slow * 0.99 and sym in held:
            actions.append({"type": "sell", "symbol": sym, "fraction": 1.0}); held.discard(sym)
    if actions:
        sys.stdout.write(json.dumps({"actions": actions}) + "\n"); sys.stdout.flush()
