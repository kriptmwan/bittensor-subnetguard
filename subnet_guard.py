"""SubnetGuard — Bittensor subnet health scoring & miner risk flags.

Track 2 (Developer Tools & Infrastructure), 2026 Bittensor Global Hackathon.
Stdlib only. Input is plain JSON rows so any explorer/API export can be adapted
without a chain dependency; live fetching is an adapter concern, scoring is pure.
"""
from __future__ import annotations
import json, math
from dataclasses import dataclass, asdict

def _clamp(x, lo=0.0, hi=1.0): return max(lo, min(hi, float(x)))

def health_score(uptime, latency_ms, stake_share, emission_share):
    """0-100. Weights: uptime 40, latency 30, stake concentration 15, emission concentration 15."""
    s = (40*_clamp(uptime)
         + 30*_clamp(1 - float(latency_ms)/2000)
         + 15*(1 - _clamp(float(stake_share)*5))
         + 15*(1 - _clamp(float(emission_share)*5)))
    return round(s, 2)

def grade(score):
    return "A" if score>=85 else "B" if score>=70 else "C" if score>=55 else "D" if score>=40 else "F"

def flag_miner(resp_ms, errors, total):
    rate = errors/total if total else 0.0
    if rate > 0.20 or resp_ms > 3000: return "RISKY"
    if rate > 0.05 or resp_ms > 1500: return "WATCH"
    return "OK"

def concentration(shares):
    """Herfindahl index 0..1 over shares; >0.25 = highly concentrated."""
    return round(sum(float(s)**2 for s in shares), 4)

@dataclass
class SubnetReport:
    netuid: int; name: str; score: float; grade: str
    alerts: list
    def to_dict(self): return asdict(self)

def evaluate_subnet(row):
    score = health_score(row["uptime"], row["latency_ms"], row["stake_share"], row["emission_share"])
    alerts = []
    if row["uptime"] < 0.95: alerts.append(f"low uptime {row['uptime']:.1%}")
    if row["latency_ms"] > 1500: alerts.append(f"high latency {row['latency_ms']}ms")
    if row["stake_share"] > 0.15: alerts.append(f"stake concentrated {row['stake_share']:.1%}")
    if row["emission_share"] > 0.15: alerts.append(f"emission concentrated {row['emission_share']:.1%}")
    return SubnetReport(int(row["netuid"]), str(row.get("name", f"subnet-{row['netuid']}")), score, grade(score), alerts)

def rank(subnets):
    return sorted(subnets, key=lambda x: health_score(x["uptime"], x["latency_ms"], x["stake_share"], x["emission_share"]), reverse=True)

def report(subnets, miners=()):
    ranked = [evaluate_subnet(s) for s in rank(subnets)]
    flags = [{"hotkey": m.get("hotkey","?"), "netuid": m.get("netuid"),
              "flag": flag_miner(m["resp_ms"], m["errors"], m["total"])} for m in miners]
    return {
        "subnets": [r.to_dict() for r in ranked],
        "stake_hhi": concentration([s["stake_share"] for s in subnets]),
        "emission_hhi": concentration([s["emission_share"] for s in subnets]),
        "miners": flags,
        "summary": {
            "subnets": len(ranked),
            "healthy_A_B": sum(1 for r in ranked if r.grade in "AB"),
            "at_risk_D_F": sum(1 for r in ranked if r.grade in "DF"),
            "risky_miners": sum(1 for f in flags if f["flag"]=="RISKY"),
        },
    }

def load(path):
    with open(path) as f: return json.load(f)

if __name__ == "__main__":
    import sys
    data = load(sys.argv[1]) if len(sys.argv) > 1 else load("data/sample.json")
    print(json.dumps(report(data.get("subnets", []), data.get("miners", [])), indent=2))
