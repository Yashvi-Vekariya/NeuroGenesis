# tests/test_pipeline.py
#Runs the boss loop a few times to make sure pieces don't crash.

from main import main_loop
import threading

def test_main_loop_runs():
    # Run short main loop in thread to avoid blocking pytest
    t = threading.Thread(target=main_loop, kwargs={"iterations": 4})
    t.start()
    t.join(timeout=10)
    assert not t.is_alive()
