# Сервис одной оценки. Коэффициенты учебные, ряд данных в образ не копируется.


def score(hour, lag):
    return 0.4 + 0.02 * hour + 0.8 * lag


if __name__ == "__main__":
    value = score(19, 1.2)
    assert value > 0
    print(f"score={value:.3f}")
