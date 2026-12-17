"""SubnetGuard CLI + local web UI (stdlib only).
  python3 app.py demo          # print ranked report for data/sample.json
  python3 app.py report FILE   # report for your JSON export
  python3 app.py serve         # http://localhost:8767  (+ /api/report)
"""
import json, sys
from http.server import BaseHTTPRequestHandler, HTTPServer
from subnet_guard import report, load

def demo(path="data/sample.json"):
    d = load(path); r = report(d.get("subnets",[]), d.get("miners",[]))
    print(f"{'NETUID':<8}{'NAME':<14}{'SCORE':<8}{'GRADE':<7}ALERTS")
    for s in r["subnets"]:
        print(f"{s['netuid']:<8}{s['name']:<14}{s['score']:<8}{s['grade']:<7}{'; '.join(s['alerts']) or '-'}")
    print(f"\nStake HHI {r['stake_hhi']}  Emission HHI {r['emission_hhi']}  Summary {r['summary']}")
    for m in r["miners"]: print(f"miner {m['hotkey']} netuid={m['netuid']} -> {m['flag']}")
    return r

HTML = """<!doctype html><title>SubnetGuard</title>
<style>body{font-family:system-ui;background:#0b1020;color:#e8ecf8;margin:2rem}table{border-collapse:collapse}td,th{padding:.4rem .8rem;border-bottom:1px solid #334}.A{color:#4ade80}.B{color:#a3e635}.C{color:#facc15}.D{color:#fb923c}.F{color:#f87171}</style>
<h1>SubnetGuard</h1><p>Bittensor subnet health & miner risk — sample data, swap in a live export via <code>report FILE</code>.</p>
<div id=app>loading…</div><script>
fetch('/api/report').then(r=>r.json()).then(r=>{
 let h='<table><tr><th>NetUID<th>Name<th>Score<th>Grade<th>Alerts</tr>';
 for(const s of r.subnets) h+=`<tr><td>${s.netuid}<td>${s.name}<td>${s.score}<td class=${s.grade}>${s.grade}<td>${s.alerts.join('; ')||'-'}</tr>`;
 h+='</table><p>Stake HHI '+r.stake_hhi+' · Emission HHI '+r.emission_hhi+'</p><ul>';
 for(const m of r.miners) h+=`<li>miner ${m.hotkey} (netuid ${m.netuid}) — <b>${m.flag}</b></li>`;
 document.getElementById('app').innerHTML=h+'</ul>';});
</script>"""

class H(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == "/api/report":
            d = load("data/sample.json"); body = json.dumps(report(d["subnets"], d["miners"])).encode(); ct="application/json"
        else:
            body = HTML.encode(); ct="text/html"
        self.send_response(200); self.send_header("Content-Type", ct); self.end_headers(); self.wfile.write(body)
    def log_message(self, *a): pass

if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv)>1 else "demo"
    if cmd == "demo": demo()
    elif cmd == "report": demo(sys.argv[2])
    elif cmd == "serve":
        print("http://localhost:8767"); HTTPServer(("127.0.0.1",8767), H).serve_forever()
    else: print(__doc__); sys.exit(2)
