# Порог варианта 7: один batch дешевле 0,50 USD и короче 2 часов.


def job_cost(prod_seconds=120.0, vcpu=4, usd_per_vcpu_hour=1.92 / 80):
    wall = prod_seconds / (vcpu * 0.65) + 120
    return vcpu * (wall / 3600) * usd_per_vcpu_hour, wall


def test_cost():
    usd, wall = job_cost()
    assert usd < 0.50, usd
    assert wall < 7200, wall
    print(f"CHOSEN_USD={usd:.4f}")


if __name__ == "__main__":
    test_cost()
    print("OK")
