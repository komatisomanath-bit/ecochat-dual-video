FROM python:3.12-slim

RUN apt-get update && apt-get install -y --no-install-recommends \
    ffmpeg \
    fonts-liberation \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . /app

ENV ECOCHAT_DATA_DIR=/app/data
ENV ECOCHAT_TOOLS_DIR=/app/tools
EXPOSE 5200

CMD ["python", "server.py"]
