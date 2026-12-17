import sys, json
# Pump.fun 6H paper sprint: small diversified momentum, hard exits.
# Guardrails: >=20 distinct mints round-trip >=0.01 SOL, DD<=50%, max 5 open.
positions = {}
seen = {}
traded = set()
def emit(actions):
    if actions:
        sys.stdout.write(json.dumps({"actions": actions}) + "\n"); sys.stdout.flush()
for line in sys.stdin:
    line = line.strip()
    if not line: continue
    try: msg = json.loads(line)
    except Exception: continue
    events = msg.get("events") or msg.get("batch") or [msg]
    actions = []
    for e in events:
        if not isinstance(e, dict): continue
        mint = e.get("mint") or e.get("coin") or e.get("token")
        price = e.get("price") or e.get("price_sol") or e.get("sol_price")
        if not mint or not price: continue
        try: price = float(price)
        except Exception: continue
        hist = seen.setdefault(mint, [])
        hist.append(price)
        if mint in positions:
            entry = positions[mint]
            chg = price / entry - 1
            if chg >= 0.35 or chg <= -0.18:
                actions.append({"type": "sell", "mint": mint, "fraction": 1.0})
                del positions[mint]
        elif len(positions) < 5 and len(hist) >= 3:
            mom = hist[-1] / hist[-3] - 1
            if 0.05 <= mom <= 0.50:  # avoid chasing vertical pumps
                actions.append({"type": "buy", "mint": mint, "lamports": 20000000})
                positions[mint] = price; traded.add(mint)
    emit(actions)
