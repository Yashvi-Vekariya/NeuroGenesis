# toy_main.py
#Runs a simple loop where the robot checks if it's bad, tries small fixes, tests them safely, and keeps good ones.
# Minimal runnable demo of self-evolving loop
import torch, random, json, time, uuid, os, copy
os.makedirs("logs", exist_ok=True)

TRUE_THRESHOLD = 0.6

class SimplePolicy(torch.nn.Module):
    def __init__(self, init=0.5):
        super().__init__()
        self.threshold = torch.nn.Parameter(torch.tensor(float(init)))

    def predict(self, x):
        return 1.0 if x > float(self.threshold) else 0.0


def sample_input():
    return random.random()

def run_episode(policy, n=100):
    successes = 0
    latencies = []
    for _ in range(n):
        x = sample_input()
        t0 = time.time()
        pred = policy.predict(x)
        latency = (time.time() - t0)*1000
        latencies.append(latency)
        success = (pred == (x > TRUE_THRESHOLD))
        successes += int(success)
    return {"success_rate": successes / n, "latency_p50": sorted(latencies)[len(latencies)//2]}

LOGPATH = "logs/toy_run.jsonl"
def log(record):
    record.setdefault("timestamp", time.time())
    record.setdefault("id", str(uuid.uuid4()))
    with open(LOGPATH, "a") as f:
        f.write(json.dumps(record) + "\n")

def analyze_recent(window=1):
    if not os.path.exists(LOGPATH):
        return {"need_improve": True}
    with open(LOGPATH) as f:
        lines = f.readlines()[-window:]
    if not lines:
        return {"need_improve": True}
    recs = [json.loads(l) for l in lines]
    avg = sum(r["metrics"]["success_rate"] for r in recs) / len(recs)
    return {"need_improve": avg < 0.85, "success_rate": avg}

def propose(policy, deltas=[-0.05, 0.05]):
    proposals = []
    for d in deltas:
        new_threshold = float(policy.threshold.detach().item() + d)
        new_threshold = max(0.0, min(1.0, new_threshold))
        proposals.append({"type":"threshold_adjust", "delta": d, "new_threshold": new_threshold})
    return proposals

def sandbox_test(proposal, episodes=200):
    temp_policy = SimplePolicy(init=proposal["new_threshold"])
    metrics = run_episode(temp_policy, n=episodes)
    return {"pass": metrics["success_rate"] >= 0.85, "metrics": metrics}

def apply_update(policy, proposal):
    with torch.no_grad():
        policy.threshold.copy_(torch.tensor(float(proposal["new_threshold"])))
    return policy

def main_loop(iterations=10):
    policy = SimplePolicy(init=0.5)
    for it in range(iterations):
        metrics = run_episode(policy, n=200)
        log({"metrics": metrics, "agent_version": "toy_agent_v0.1"})
        print(f"Iter {it} baseline success_rate={metrics['success_rate']:.3f}")
        analysis = analyze_recent(window=1)
        if analysis.get("need_improve"):
            print("Analyzer requests improvement. Generating proposals...")
            proposals = propose(policy)
            for p in proposals:
                print("Testing proposal:", p)
                sres = sandbox_test(p)
                print("Sandbox result:", sres)
                if sres["pass"]:
                    print("Proposal passed sandbox; applying update.")
                    policy = apply_update(policy, p)
                    log({"action": "apply_update", "proposal": p, "sandbox_metrics": sres["metrics"]})
                    break
                else:
                    print("Proposal failed sandbox; rolling back (no-op).")
                    log({"action": "rejected_in_sandbox", "proposal": p, "sandbox_metrics": sres["metrics"]})
    print("Final policy threshold:", float(policy.threshold.item()))

if __name__ == "__main__":
    main_loop(10)
