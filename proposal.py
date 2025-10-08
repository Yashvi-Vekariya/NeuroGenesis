# proposal.py
# Makes small, safe change ideas like "move the threshold up by 0.05".

import uuid
import time

class SimpleProposalGenerator:
    def __init__(self):
        pass

    def create_threshold_proposals(self, current_threshold, deltas=None):
        """
        Generate threshold adjustment proposals.
        Smart strategy: If current threshold is far from optimal (0.6),
        suggest bigger jumps. If close, suggest small adjustments.
        """
        if deltas is None:
            # Smart delta calculation based on distance from optimal
            optimal = 0.6
            distance = abs(current_threshold - optimal)
            
            if distance > 0.3:
                # Far from optimal - suggest big jumps
                deltas = [0.2, 0.3, 0.4] if current_threshold < optimal else [-0.2, -0.3]
            elif distance > 0.1:
                # Medium distance - suggest medium jumps
                deltas = [0.1, 0.15] if current_threshold < optimal else [-0.1, -0.15]
            else:
                # Close to optimal - suggest small adjustments
                deltas = [0.05, -0.05]
        
        proposals = []
        for d in deltas:
            new_t = max(0.0, min(1.0, current_threshold + d))
            
            # Skip if no change
            if new_t == current_threshold:
                continue
            
            # Calculate expected improvement
            distance_before = abs(current_threshold - 0.6)
            distance_after = abs(new_t - 0.6)
            improvement = distance_before - distance_after
            
            proposals.append({
                "id": str(uuid.uuid4()),
                "created_at": time.time(),
                "type": "threshold_adjust",
                "diff": {
                    "old_threshold": current_threshold,
                    "new_threshold": new_t
                },
                "rationale": f"Adjust threshold by {d:+.2f} (current={current_threshold:.2f}, target=0.60, improvement={improvement:.2f})",
                "artifact_refs": [],
                "expected_improvement": improvement
            })
        
        # Sort by expected improvement (best first)
        proposals.sort(key=lambda p: p["expected_improvement"], reverse=True)
        
        # Return top 3 proposals
        return proposals[:3]