# tests/test_logger.py
#Checks that the robot's diary writes and reads entries correctly.

import tempfile, os, json
from logger import JSONLogger

def test_logger_write_read(tmp_path):
    p = tmp_path / "run.jsonl"
    logger = JSONLogger(str(p))
    logger.log({"foo": "bar"})
    lines = logger.tail(10)
    assert len(lines) == 1
    assert lines[0]["foo"] == "bar"
