# sandbox/validator.py
#A safe room runs many test tries with the proposed change and reports if it meets success thresholds.

import time
import torch
from agent_core import AgentCore
from toy_main import run_episode  # reuse run logic
import tempfile, os, json

class SandboxValidator:
    def __init__(self, episodes=200):
        self.episodes = episodes

    def test_threshold_proposal(self, proposal):
        # Construct a temporary policy with proposed threshold and test
        new_threshold = proposal["diff"]["new_threshold"]
        # Using AgentCore's default policy class
        ac = AgentCore()
        
        # Save old threshold and set new one
        old_threshold = ac.policy.threshold.data.clone()
        ac.policy.threshold.data = torch.tensor(float(new_threshold))
        
        try:
            # Run episodes to test the new threshold
            successes = 0
            for _ in range(self.episodes):
                import random
                x = random.random()
                pred = float(x > float(new_threshold))
                real = (x > 0.6)
                successes += int(pred == real)
            success_rate = successes / self.episodes
            return {"pass": success_rate >= 0.85, "metrics": {"success_rate": success_rate}}
        finally:
            # Restore old threshold
            ac.policy.threshold.data = old_threshold

    def test(self, proposal):
        if proposal["type"] == "threshold_adjust":
            return self.test_threshold_proposal(proposal)
        return {"pass": False, "metrics": {}}