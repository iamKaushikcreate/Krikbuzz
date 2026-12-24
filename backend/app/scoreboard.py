def scoreboard(balls):
    runs = sum(b.runs + (1 if b.extras in ("wide", "noball") else 0) for b in balls)
    wickets = sum(b.wicket for b in balls)
    legal = sum(b.is_legal for b in balls)
    overs = legal // 6 + (legal % 6) / 10
    rr = round(runs / (legal / 6), 2) if legal else 0.0
    return {"runs": runs, "wickets": wickets, "overs": round(overs, 1), "run_rate": rr}