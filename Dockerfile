FROM python:3.11-slim

WORKDIR /app

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1

RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    curl \
    git \
    libgomp1 \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt /app/requirements.txt

RUN pip install --index-url https://download.pytorch.org/whl/cpu torch && \
    pip install -r /app/requirements.txt

COPY app.py /app/app.py

EXPOSE 4010

CMD ["uvicorn", "app:app", "--host", "0.0.0.0", "--port", "4010"]
