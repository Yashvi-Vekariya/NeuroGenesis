# agent_core.py
# This is the robot's brain manager: it can do tasks, save itself, or load another brain.

import torch
import json
import os
import time
import uuid

MODEL_DIR = "models"
os.makedirs(MODEL_DIR, exist_ok=True)

# Move SimplePolicy to top level so it can be pickled
class SimplePolicy(torch.nn.Module):
    """Simple threshold-based policy"""
    def __init__(self, init=0.05):
        super().__init__()
        self.threshold = torch.nn.Parameter(torch.tensor(float(init)))
    
    def predict(self, x):
        return float(x > float(self.threshold))

class AgentCore:
    def __init__(self, model_path=None):
        # If model_path provided, load; else create default small policy
        self.model_path = model_path
        if model_path and os.path.exists(model_path):
            self.policy = torch.load(model_path)
            self.model_version = os.path.basename(model_path)
        else:
            self.policy = self._default_policy()
            self.model_version = "model_v0.0.0"

    def _default_policy(self):
        """Create default policy with low threshold to trigger improvements"""
        return SimplePolicy(init=0.05)

    def act(self, x):
        t0 = time.time()
        with torch.no_grad():
            pred = self.policy.predict(x)
        latency_ms = (time.time() - t0) * 1000
        out = {
            "pred": pred,
            "latency_ms": latency_ms,
            "model_version": self.model_version
        }
        return out

    def save(self, tag=None):
        """Save the policy model"""
        tag = tag or f"model_v{int(time.time())}"
        path = os.path.join(MODEL_DIR, f"{tag}.pt")
        
        # Save the entire policy state dict instead of the object
        torch.save({
            'model_state_dict': self.policy.state_dict(),
            'threshold': float(self.policy.threshold.item()),
            'model_class': 'SimplePolicy'
        }, path)
        
        self.model_version = os.path.basename(path)
        return path

    def load(self, path):
        """Load a saved policy model"""
        checkpoint = torch.load(path)
        
        # Create new policy and load state
        self.policy = SimplePolicy(init=checkpoint['threshold'])
        self.policy.load_state_dict(checkpoint['model_state_dict'])
        
        self.model_version = os.path.basename(path)
        
        return self.policy