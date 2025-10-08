# gate.py
# If the sandbox says "good", auto-accept; otherwise, store the idea so a human can approve it.
import json
import os
import time
import uuid

PENDING_DIR = "registry/pending"
APPROVED_DIR = "registry/approved"
REJECTED_DIR = "registry/rejected"
LOG_PATH = "logs/pending_proposals.jsonl"

class SafeGate:
    def __init__(self, auto_accept_threshold=0.85):
        self.auto_accept_threshold = auto_accept_threshold
        # Create all necessary directories
        os.makedirs("logs", exist_ok=True)
        os.makedirs(PENDING_DIR, exist_ok=True)
        os.makedirs(APPROVED_DIR, exist_ok=True)
        os.makedirs(REJECTED_DIR, exist_ok=True)

    def submit(self, proposal, sandbox_result):
        record = {
            "proposal": proposal,
            "sandbox": sandbox_result,
            "timestamp": time.time(),
            "id": proposal.get("id", str(uuid.uuid4()))
        }
        
        if sandbox_result["metrics"].get("success_rate", 0) >= self.auto_accept_threshold:
            record["status"] = "auto_accepted"
            # Log to JSONL
            with open(LOG_PATH, "a") as f:
                f.write(json.dumps(record) + "\n")
            # Save to approved directory
            approved_file = os.path.join(APPROVED_DIR, f"proposal_{int(time.time())}_{record['id'][:8]}.json")
            with open(approved_file, "w") as f:
                json.dump(record, f, indent=2)
            return {"status": "auto_accepted", "record": record}
        else:
            record["status"] = "pending_human"
            # Log to JSONL
            with open(LOG_PATH, "a") as f:
                f.write(json.dumps(record) + "\n")
            # Save to pending directory for UI to pick up
            pending_file = os.path.join(PENDING_DIR, f"proposal_{int(time.time())}_{record['id'][:8]}.json")
            with open(pending_file, "w") as f:
                json.dump(record, f, indent=2)
            return {"status": "pending_human", "record": record}

    def list_pending(self):
        """List all pending proposals from directory"""
        if not os.path.exists(PENDING_DIR):
            return []
        pending_files = [f for f in os.listdir(PENDING_DIR) if f.endswith('.json')]
        proposals = []
        for filename in pending_files:
            filepath = os.path.join(PENDING_DIR, filename)
            with open(filepath) as f:
                proposals.append(json.load(f))
        return proposals

    def approve(self, proposal_id):
        """Approve a pending proposal by moving it to approved directory"""
        pending_files = [f for f in os.listdir(PENDING_DIR) if f.endswith('.json')]
        for filename in pending_files:
            filepath = os.path.join(PENDING_DIR, filename)
            with open(filepath) as f:
                record = json.load(f)
            
            if record.get("id") == proposal_id or record["proposal"].get("id") == proposal_id:
                # Mark as approved and move
                record["status"] = "human_approved"
                record["approved_at"] = time.time()
                
                # Save to approved directory
                approved_file = os.path.join(APPROVED_DIR, filename)
                with open(approved_file, "w") as f:
                    json.dump(record, f, indent=2)
                
                # Remove from pending
                os.remove(filepath)
                
                # Log the approval
                with open(LOG_PATH, "a") as f:
                    f.write(json.dumps(record) + "\n")
                
                return True
        return False

    def reject(self, proposal_id):
        """Reject a pending proposal by moving it to rejected directory"""
        pending_files = [f for f in os.listdir(PENDING_DIR) if f.endswith('.json')]
        for filename in pending_files:
            filepath = os.path.join(PENDING_DIR, filename)
            with open(filepath) as f:
                record = json.load(f)
            
            if record.get("id") == proposal_id or record["proposal"].get("id") == proposal_id:
                # Mark as rejected and move
                record["status"] = "human_rejected"
                record["rejected_at"] = time.time()
                
                # Save to rejected directory
                rejected_file = os.path.join(REJECTED_DIR, filename)
                with open(rejected_file, "w") as f:
                    json.dump(record, f, indent=2)
                
                # Remove from pending
                os.remove(filepath)
                
                # Log the rejection
                with open(LOG_PATH, "a") as f:
                    f.write(json.dumps(record) + "\n")
                
                return True
        return False