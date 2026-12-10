# Лабораторная работа 6. Стоимость batch

Студент: Билле Никита Андреевич, группа ПИм-251. Вариант 7.

Уникальное требование: cost per job < 0,50 USD.  
Сценарий: прогнозирование спроса, SLA — расчёт короче 2 часов.  
Источник-аналог: https://archive.ics.uci.edu/dataset/235/individual+household+electric+power+consumption

Кластер Kubernetes здесь не поднимается. В репозитории есть манифесты и Dockerfile сервиса оценки. Цифры стоимости считает ноутбук.

## Запуск

```text
pip install -r requirements.txt
jupyter notebook notebook.ipynb
python tests/check_requirements.py
```

## Итог

Фиксированный кластер с оплатой целого часа дороже короткого запуска на 4 vCPU. Выбранный профиль дешевле 0,50 USD.
