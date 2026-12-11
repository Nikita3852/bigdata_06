"""Ночной batch: суточная агрегация на потоке показаний. Стандартная библиотека, данные генерируются."""

import os
import random
import time

BATCH_ROWS = int(os.environ.get("BATCH_ROWS", "200000"))


def main():
    t0 = time.perf_counter()
    totals = [0.0] * 24
    for _ in range(BATCH_ROWS):
        totals[random.randrange(24)] += random.uniform(0.2, 4.0)
    sec = time.perf_counter() - t0
    peak = max(range(24), key=lambda h: totals[h])
    print(f"BATCH_ROWS={BATCH_ROWS}")
    print(f"BATCH_SEC={sec:.2f}")
    print(f"PEAK_HOUR={peak} PEAK_KWH={totals[peak]:.0f}")


if __name__ == "__main__":
    main()
