FROM python:3.12-slim

RUN apt-get update && apt-get install -y --no-install-recommends \
    ffmpeg \
    fonts-liberation \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . /app

ENV PYTHONUNBUFFERED=1
ENV ECOCHAT_DATA_DIR=/app/data
ENV ECOCHAT_TOOLS_DIR=/app/tools
EXPOSE 10000

CMD ["python", "-u", "server.py"]
