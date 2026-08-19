FROM python:3.12-slim

ENV PYTHONUNBUFFERED=1
ENV PYTHONDONTWRITEBYTECODE=1

RUN apt-get update && \
    apt-get install -y --no-install-recommends ffmpeg curl && \
    rm -rf /var/lib/apt/lists/*

RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir "fastmcp>=2.0.0"

WORKDIR /app
COPY rtsp_snapshot_mcp.py .

# По умолчанию — stdio
CMD ["python", "rtsp_snapshot_mcp.py"]
