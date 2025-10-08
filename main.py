# main.py
#The boss runs the worker many times, checks the diary, asks for fixes, tests them safely, and applies good fixes.

import time, random, json, torch
from agent_core import AgentCore
from logger import JSONLogger
from analyzer import SimpleAnalyzer
from proposal import SimpleProposalGenerator
from sandbox.validator import SandboxValidator
from gate import SafeGate
from registry.upload import publish_model

LOGPATH = "logs/run.jsonl"

def sample_input():
    return random.random()

def main_loop(iterations=20):
    print("=" * 60)
    print("Starting Self-Evolving Agent")
    print("=" * 60)
    
    logger = JSONLogger(LOGPATH)
    agent = AgentCore()
    analyzer = SimpleAnalyzer(logger)
    proposer = SimpleProposalGenerator()
    sandbox = SandboxValidator(episodes=200)
    gate = SafeGate(auto_accept_threshold=0.86)
    
    for i in range(iterations):
        x = sample_input()
        out = agent.act(x)
        # Determine success using true threshold hidden = 0.6
        success = (out["pred"] == float(x > 0.75))
        metrics = {"success": success, "success_rate": 1.0 if success else 0.0, "latency_ms": out["latency_ms"]}
        logger.log({"input": x, "output": out, "metrics": metrics, "agent_version": agent.model_version})
        print(f"[iter {i}] input={x:.3f} pred={out['pred']} success={success}")
        
        # Check every 5 iterations (including iteration 5, 10, 15, etc.)
        if (i + 1) % 5 == 0 and i >= 4:
            report = analyzer.run()
            print("Analyzer report:", report)
            if report["need_improve"]:
                # generate proposals based on agent policy param if available
                try:
                    current_threshold = float(agent.policy.threshold.item())
                except Exception:
                    current_threshold = 0.5
                    
                props = proposer.create_threshold_proposals(current_threshold)
                print(f"Generated {len(props)} proposals")
                
                for p in props:
                    sres = sandbox.test(p)
                    print("Sandbox result:", sres)
                    gate_res = gate.submit(p, sres)
                    print("Gate result:", gate_res["status"])
                    
                    if gate_res["status"] == "auto_accepted":
                        # Apply update: in prototype, directly change agent
                        new_t = p["diff"]["new_threshold"]
                        with torch.no_grad():
                            agent.policy.threshold.copy_(torch.tensor(new_t))
                        # save artifact
                        model_path = agent.save(tag=f"model_t{int(new_t*100)}")
                        publish_model(model_path, name=f"model_t{int(new_t*100)}.pt", metadata={"applied_by":"auto"})
                        print(f"✓ Applied update: threshold {current_threshold:.3f} → {new_t:.3f}")
                        print(f"✓ Published model: {model_path}")
        
        time.sleep(0.2)
    
    print("\n" + "=" * 60)
    print("Agent evolution complete!")
    print("Check logs/ for detailed logs")
    print("Check models/ for saved models")
    print("=" * 60)

if __name__ == "__main__":
    main_loop(40)