#A simple diary writer and reader for the robot.

# logger.py
import json, os, time, uuid
from typing import Dict, List

class JSONLogger:
    def __init__(self, path="logs/run.jsonl"):
        self.path = path
        os.makedirs(os.path.dirname(path), exist_ok=True)

    def log(self, record: Dict):
        record.setdefault("timestamp", time.time())
        record.setdefault("id", str(uuid.uuid4()))
        with open(self.path, "a", encoding="utf-8") as f:
            f.write(json.dumps(record) + "\n")

    def tail(self, n=100):
        if not os.path.exists(self.path):
            return []
        with open(self.path, "r", encoding="utf-8") as f:
            lines = f.readlines()[-n:]
        return [json.loads(l) for l in lines]

    def read_all(self):
        if not os.path.exists(self.path):
            return []
        with open(self.path, "r", encoding="utf-8") as f:
            return [json.loads(l) for l in f]
