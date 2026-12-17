# SubnetGuard

**Bittensor subnet health scoring & miner risk flags** — Track 2 (Developer Tools & Infrastructure), 2026 Bittensor Global Hackathon.

Subnet operators, validators, and delegators have no single, explainable number for "is this subnet healthy, and which miners are risky?" SubnetGuard turns raw subnet/miner metrics into a transparent 0–100 health score with grades, alerts, and concentration indices — pure Python stdlib, no chain dependency, runs anywhere.

## What it does

- **Health score (0–100, grade A–F)** per subnet, weighted and explainable:
  uptime 40 · latency 30 · stake concentration 15 · emission concentration 15
- **Alerts** with reasons: low uptime, high latency, stake/emission concentration
- **Concentration (HHI)** for stake and emissions across subnets
- **Miner risk flags**: `OK` / `WATCH` / `RISKY` from response time + error rate
- **Ranked report** as table, JSON, or a local web UI

## Run it (no dependencies, Python 3.10+)

```bash
python3 app.py demo                 # ranked report on data/sample.json
python3 app.py report your.json     # your own export (same shape as data/sample.json)
python3 app.py serve                # web UI + JSON API at http://localhost:8767
python3 -m pytest tests -q          # 9 tests
```

Example output:

```
NETUID  NAME          SCORE   GRADE  ALERTS
1       apex          88.35   A      -
8       taoshi        77.8    B      -
19      nineteen      59.7    C      low uptime 93.0%
64      chutes        39.0    F      low uptime 90.0%; high latency 1800ms; stake concentrated 30.0%; ...
```

## Input format

```json
{"subnets": [{"netuid": 1, "name": "apex", "uptime": 0.99, "latency_ms": 300,
              "stake_share": 0.05, "emission_share": 0.04}],
 "miners":  [{"hotkey": "5FA1", "netuid": 1, "resp_ms": 220, "errors": 1, "total": 100}]}
```

Scoring is a pure function of these rows, so any explorer/API export can be adapted with a thin fetcher; the sample data in `data/sample.json` is synthetic and labelled as such.

## Design choices

- **Explainable over black-box**: every point of the score traces to a named weight; every alert states its threshold and value.
- **Concentration is a health signal**: a subnet can be fast and up, yet fragile if stake/emissions pile into few hands — hence HHI + per-subnet concentration terms.
- **Zero-dependency core**: `subnet_guard.py` imports nothing outside the stdlib, so it embeds in validators, dashboards, or CI checks.

## Roadmap

Live metagraph adapter (subtensor RPC), historical trend + anomaly alerts, validator weight-setting guardrails (cap weight to RISKY miners), hosted dashboard.

## License

MIT — see `LICENSE`. Built solo by Muhammad Wani ([@kriptmwan](https://github.com/kriptmwan)) during the hackathon window; no pre-existing project.
