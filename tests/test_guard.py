import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from subnet_guard import health_score, flag_miner, rank, grade, concentration, report, evaluate_subnet

def test_perfect(): assert health_score(1,0,0,0)==100
def test_worst(): assert health_score(0,9999,1,1)==0
def test_flag(): assert flag_miner(100,0,10)=="OK" and flag_miner(4000,0,10)=="RISKY" and flag_miner(1600,0,10)=="WATCH"
def test_flag_error_rate(): assert flag_miner(100,3,10)=="RISKY" and flag_miner(100,0,0)=="OK"
def test_rank():
    rows=[{"netuid":2,"uptime":.5,"latency_ms":1900,"stake_share":.4,"emission_share":.4},
          {"netuid":1,"uptime":.99,"latency_ms":200,"stake_share":.02,"emission_share":.02}]
    assert rank(rows)[0]["netuid"]==1
def test_grade(): assert grade(90)=="A" and grade(10)=="F"
def test_hhi(): assert concentration([1.0])==1.0 and concentration([.5,.5])==0.5
def test_alerts():
    r=evaluate_subnet({"netuid":9,"name":"x","uptime":.8,"latency_ms":2000,"stake_share":.3,"emission_share":.3})
    assert len(r.alerts)==4 and r.grade in "DF"
def test_report_summary():
    d={"subnets":[{"netuid":1,"uptime":.99,"latency_ms":200,"stake_share":.02,"emission_share":.02}],
       "miners":[{"hotkey":"a","netuid":1,"resp_ms":4000,"errors":5,"total":10}]}
    r=report(d["subnets"], d["miners"]); assert r["summary"]["risky_miners"]==1 and r["summary"]["healthy_A_B"]==1
