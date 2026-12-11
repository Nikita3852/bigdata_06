"""Автопроверки варианта 7 и обязательный блок ## METRICS ##.

Стоимость считается по формуле ноутбука от измеренного времени агрегации,
доступность меряется на живом HTTP-сервисе из score_service.py,
дрейф — PSI между двумя половинами синтетического ряда.
"""

import json
import sys
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

import duckdb
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from score_service import make_server  # noqa: E402

SEED = 67247
USD_PER_VCPU_HOUR = 1.92 / 80


def build_frame(n=80_000):
    rng = np.random.default_rng(SEED)
    return pd.DataFrame({
        "region": rng.choice(["Кемерово", "Новокузнецк", "Прокопьевск"], size=n),
        "hour": rng.integers(0, 24, size=n),
        "kwh": rng.uniform(0.2, 4, size=n),
    })


def measure_prod_seconds(n=80_000):
    frame = build_frame(n)
    con = duckdb.connect()
    con.register("pilot", frame)
    t0 = time.perf_counter()
    con.execute("SELECT region, hour, count(*), avg(kwh) FROM pilot GROUP BY 1, 2").df()
    local_sec = time.perf_counter() - t0
    return local_sec * (200_000 / 80)


def batch_cost(prod_seconds, vcpu=4):
    wall = prod_seconds / (vcpu * 0.65) + 120
    return vcpu * (wall / 3600) * USD_PER_VCPU_HOUR, wall


def naive_cost(prod_seconds, vcpu=32):
    wall = prod_seconds / (vcpu * 0.65)
    billed = max(1.0, wall / 3600)
    return vcpu * billed * USD_PER_VCPU_HOUR


def psi(reference, current, bins=10):
    edges = np.quantile(reference, np.linspace(0, 1, bins + 1))
    edges[0], edges[-1] = -np.inf, np.inf
    p = np.histogram(reference, edges)[0] / len(reference)
    q = np.histogram(current, edges)[0] / len(current)
    p, q = np.clip(p, 1e-6, None), np.clip(q, 1e-6, None)
    return float(np.sum((p - q) * np.log(p / q)))


def measure_availability(total=40):
    server = make_server("127.0.0.1", 0)
    port = server.server_address[1]
    threading.Thread(target=server.serve_forever, daemon=True).start()
    ok = 0
    for i in range(total):
        query = urllib.parse.urlencode({"hour": i % 24, "lag": 1.2}) if i % 4 else urllib.parse.urlencode({"hour": "x"})
        url = f"http://127.0.0.1:{port}/score?{query}"
        try:
            with urllib.request.urlopen(url, timeout=5) as r:
                json.loads(r.read().decode())
            ok += 1
        except urllib.error.HTTPError as exc:
            if exc.code == 400:  # корректный отказ — сервис жив
                ok += 1
    server.shutdown()
    return ok / total


def test_cost():
    prod_sec = measure_prod_seconds()
    usd, wall = batch_cost(prod_sec)
    naive = naive_cost(prod_sec)
    assert usd < 0.50, usd
    assert wall < 7200, wall
    assert naive - usd >= naive - 0.50  # сэкономили как минимум до порога
    return {"prod_sec": prod_sec, "naive": naive, "usd": usd, "wall": wall}


def test_availability():
    avail = measure_availability()
    assert avail >= 0.99, avail
    return avail


def test_drift():
    frame = build_frame()
    half = len(frame) // 2
    score = psi(frame["kwh"][:half].to_numpy(), frame["kwh"][half:].to_numpy())
    assert score < 0.3, score
    return score


if __name__ == "__main__":
    cost = test_cost()
    avail = test_availability()
    drift = test_drift()
    naive, usd = cost["naive"], cost["usd"]
    print("## METRICS ##")
    print(f"REQUIRED_COST_SAVINGS={naive - 0.50:.4f}")
    print(f"ACHIEVED_COST_SAVINGS={naive - usd:.4f}")
    print(f"SYSTEM_AVAILABILITY={avail:.4f}")
    print(f"COST_PER_JOB={usd:.4f}")
    print(f"DATA_DRIFT_SCORE={drift:.4f}")
    print("OK")
