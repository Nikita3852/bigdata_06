# Лабораторная работа 6. DevOps: стоимость batch, стенд и мониторинг

Студент: Билле Никита Андреевич, группа ПИм-251. Вариант 7.

Уникальное требование: cost per job < 0,50 USD.
Сценарий: прогноз спроса готов к 06:00 — расчёт короче 2 часов, MAPE < 15%, SLA доступности 99%.
Источник-аналог: https://archive.ics.uci.edu/dataset/235/individual+household+electric+power+consumption

## Состав

- `score_service.py` — HTTP-сервис `/score`, `/health`, `/metrics` (латентность и коды через prometheus_client);
- `batch_job.py` — ночной batch-агрегат, запускается как Kubernetes Job;
- `Dockerfile` — двухэтапная сборка: builder ставит prometheus-client, runtime забирает только site-packages;
- `docker-compose.yml` — сервис, генератор нагрузки, Prometheus, Grafana; у контейнеров лимиты CPU/памяти;
- `monitoring/` — scrape-конфиг, правила алертов (p95 и доля ошибок), provisioning Grafana с дашбордом;
- `k8s/` — Deployment с пробами, Service, HPA 2–4 реплик, Job ночного batch, gpu-job с RAPIDS-плагином, PrometheusRule;
- `.github/workflows/ci.yml` — тесты, yaml-проверка всех манифестов, kubeconform, сборка образа;
- `tests/check_requirements.py` — автопроверки стоимости, доступности и дрейфа + блок `## METRICS ##`.

## Запуск

```text
pip install -r requirements.txt
jupyter notebook notebook.ipynb
python tests/check_requirements.py
```

Стенд:

```text
docker compose up --build -d
curl http://localhost:8000/health
docker compose logs loadgen        # LOADGEN_REQUESTS, AVAILABILITY, LOADGEN_P50_MS/P95_MS
docker compose down -v
```

Prometheus: http://localhost:9090 (метрики `score_latency_seconds_*`, `score_requests_total`), Grafana: http://localhost:3001, анонимный viewer.

Манифесты: CI гоняет kubeconform (оффлайн-валидация схем, `-ignore-missing-schemas` пропускает PrometheusRule без установленного CRD). На живом кластере:

```text
kubectl apply --dry-run=server -f k8s/
```

## Что честно, а что нет

Kubernetes-кластер локально не поднимается: манифесты валидируются dry-run, живой контур — docker compose. `gpu-job.yaml` рассчитан на пул с NVIDIA GPU (RAPIDS-плагин), без GPU он не запустится — так и задумано, обычный batch идёт через `job.yaml`.

## Итог

dynamic-4 дешевле целого часа фиксированного кластера: COST_PER_JOB на два порядка ниже порога 0,50 USD. Пять обязательных метрик варианта печатает ноутбук и `tests/check_requirements.py` в блоке `## METRICS ##`.
