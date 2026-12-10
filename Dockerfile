FROM python:3.12-slim
WORKDIR /app
COPY score_service.py /app/score_service.py
CMD ["python", "/app/score_service.py"]
