# Двухэтапная сборка: builder ставит prometheus-client, runtime забирает только site-packages.
FROM python:3.12-slim AS builder
RUN pip install --no-cache-dir --prefix=/install prometheus-client==0.26.0

FROM python:3.12-slim
WORKDIR /app
COPY --from=builder /install /usr/local
COPY score_service.py batch_job.py /app/
ENV PORT=8000
EXPOSE 8000
CMD ["python", "score_service.py"]
