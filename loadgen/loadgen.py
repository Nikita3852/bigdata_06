"""Генератор нагрузки: поток запросов к /score и сводка по доступности и задержке."""

import json
import os
import random
import time
from urllib.request import urlopen

TARGET = os.environ.get("TARGET_URL", "http://127.0.0.1:8000")
DURATION = float(os.environ.get("DURATION_SEC", "30"))
INTERVAL = float(os.environ.get("INTERVAL_MS", "20")) / 1000.0


def main():
    deadline = time.monotonic() + DURATION
    ok = err = 0
    latencies = []
    while time.monotonic() < deadline:
        hour = random.randrange(24)
        lag = round(random.uniform(0.5, 2.0), 2)
        t0 = time.perf_counter()
        try:
            with urlopen(f"{TARGET}/score?hour={hour}&lag={lag}", timeout=5) as r:
                body = json.loads(r.read().decode())
            if "score" in body:
                ok += 1
            else:
                err += 1
        except Exception:
            err += 1
        latencies.append(time.perf_counter() - t0)
        time.sleep(INTERVAL)
    latencies.sort()

    def pct(q):
        return latencies[min(len(latencies) - 1, int(q * len(latencies)))]

    total = ok + err
    print(f"LOADGEN_REQUESTS={total}")
    print(f"LOADGEN_ERRORS={err}")
    print(f"AVAILABILITY={ok / total if total else 0:.4f}")
    print(f"LOADGEN_P50_MS={pct(0.5) * 1000:.1f}")
    print(f"LOADGEN_P95_MS={pct(0.95) * 1000:.1f}")


if __name__ == "__main__":
    main()
