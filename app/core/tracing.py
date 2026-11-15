import time
import json
from contextlib import contextmanager


@contextmanager
def trace_step(collector, node_name, input_data=None):
    """Time one step, record its outcome (ok/error), and re-raise on failure."""
    start = time.time()
    try:
        yield
    except Exception as e:
        collector.log_step(node_name, input_data, {"ok": False, "error": str(e)}, (time.time() - start) * 1000)
        raise
    else:
        collector.log_step(node_name, input_data, {"ok": True}, (time.time() - start) * 1000)


class TraceCollector:

    def __init__(self):
        self.steps = []
        self.start_time = time.time()

    def log_step(self, node_name, input_data, output_data, duration):

        self.steps.append({
            "node": node_name,
            "input": input_data,
            "output": output_data,
            "duration_ms": duration
        })

    def get_trace(self):
        return json.dumps(self.steps, indent=2)

    def get_duration(self):
        return time.time() - self.start_time


if __name__ == "__main__":
    c = TraceCollector()
    with trace_step(c, "ok_step", {"x": 1}):
        pass
    try:
        with trace_step(c, "bad_step", {"x": 2}):
            raise ValueError("boom")
    except ValueError:
        pass
    assert len(c.steps) == 2, c.steps
    assert c.steps[0]["output"]["ok"] is True
    assert c.steps[1]["output"]["ok"] is False
    assert c.steps[1]["output"]["error"] == "boom"
    print("trace self-check ok")