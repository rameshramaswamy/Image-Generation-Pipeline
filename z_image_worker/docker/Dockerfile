# Stage 1: Runtime Base
FROM nvidia/cuda:12.1.1-cudnn8-runtime-ubuntu22.04

# Security: Non-root user setup
RUN groupadd -r worker && useradd -r -g worker worker
ENV HOME=/home/worker
RUN mkdir -p $HOME && chown worker:worker $HOME

# System Dependencies
RUN apt-get update && apt-get install -y \
    python3-pip python3-dev git libgl1-mesa-glx libglib2.0-0 \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Install Dependencies as root
COPY requirements.txt .
RUN pip3 install --no-cache-dir --upgrade pip && \
    pip3 install --no-cache-dir -r requirements.txt

RUN python3 -c "from diffusers import ... ; # download logic"

# Copy platform code
COPY ./z_image_engine /app/z_image_engine
COPY ./z_image_worker /app/z_image_worker

# Bake weights (Run as root to write to shared cache)
ENV HF_HOME=/app/model_cache
RUN python3 /app/z_image_worker/scripts/download_weights.py && \
    chown -R worker:worker /app/model_cache

# Switch to Secure User
USER worker

ENV PYTHONUNBUFFERED=1
ENV PYTHONPATH="/app:/app/z_image_engine:/app/z_image_worker"

# Healthcheck for Orchestrator
HEALTHCHECK --interval=30s --timeout=10s --start-period=60s \
  CMD python3 -c "import torch; exit(0 if torch.cuda.is_available() else 1)"

CMD ["python3", "-u", "/app/z_image_worker/worker_main.py"]