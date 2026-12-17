FROM python:3.12-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY workspace/ ./workspace/
COPY solution/ ./solution/
COPY sample_memory/ ./sample_memory/

EXPOSE 8080

ENV LAB_STAGE=0
ENV PYTHONUNBUFFERED=1

CMD ["uvicorn", "workspace.app:app", "--host", "0.0.0.0", "--port", "8080"]
