#  Z-Image Turbo Platform

**Enterprise-Grade Multi-Stage Image Generation Service**

A production-ready, API-driven inference platform built for high-consistency identity anchoring, precise pose control, and automated clothing refinement. This platform leverages the **Z-Image-Turbo (Tongyi-MAI)** DiT architecture and a specialized 7-stage inference pipeline to deliver studio-quality results in seconds.

---

##  System Architecture

The platform is designed with a decoupled, asynchronous microservices architecture:

1.  **The Shell (API Gateway):** FastAPI-based entry point handling JWT/API-Key auth, rate limiting, and request validation.
2.  **The Nervous System (Orchestrator):** Redis and Celery-based task management with persistent job state tracking in PostgreSQL.
3.  **The Unit (GPU Worker):** Containerized inference engine optimized for serverless GPU providers (RunPod/K8s) featuring baked-in weights and CUDA optimizations.
4.  **The Science (Core Engine):** A custom 7-stage diffusion pipeline using Z-Image-Turbo, IP-Adapter reinforcement, and SCHP human parsing.

---

##  The 7-Stage Pipeline

Unlike standard "Text-to-Image" scripts, this engine executes a compound workflow to ensure professional results:

1.  **Identity Anchoring:** Extracting facial features via IP-Adapter-Plus.
2.  **Pose Conditioning:** Injecting structural constraints via Z-Image ControlNet.
3.  **Base Generation:** Initial 4-step Turbo DiT pass for high-speed layout.
4.  **Img2Img Refinement:** High-resolution detail tightening.
5.  **Automatic Masking:** SCHP (Self-Correction Human Parsing) isolates clothing items.
6.  **Masked Inpainting:** Targeted outfit application while preserving human anatomy.
7.  **Final Quality Pass:** Micro-denoising pass with identity reinforcement "Face-Lock."

---

##  Tech Stack

| Layer | Technologies |
| :--- | :--- |
| **ML Framework** | PyTorch, Diffusers, HuggingFace Accelerate |
| **Models** | Z-Image-Turbo (DiT), ControlNet, IP-Adapter, SCHP |
| **API/Backend** | FastAPI, Pydantic v2, Python 3.10+ |
| **Task Queue** | Celery, Redis |
| **Database** | PostgreSQL (Metadata), Redis (Status Cache) |
| **Infra/DevOps** | Docker, Terraform, Kubernetes (KEDA), RunPod |
| **Performance** | Flash Attention 2, torch.compile, TCMalloc, FP16/FP8 |

---

##  Project Structure

```text
.
├── z_image_engine/          # Phase 1: Core Inference Logic
│   ├── src/pipeline/        # 7-stage Orchestrator
│   ├── src/processors/      # SCHP Segmentor & Identity Reinforcer
│   └── src/models/          # Model Loaders & VRAM Managers
├── z_image_worker/          # Phase 2: Containerization & S3 I/O
│   ├── src/adapter/         # RunPod/Serverless Handlers
│   └── scripts/             # Weight Baking Scripts
├── z_image_orchestrator/    # Phase 3: Task Management
│   ├── src/tasks/           # Celery Tasks
│   └── src/services/        # State Machine & Webhooks
├── z_image_api_shell/       # Phase 4: Security & API
│   ├── src/api/v1/          # Endpoints (/generate, /status)
│   └── src/core/            # Auth, JWT, Rate Limiting
└── deploy/                  # Phase 5: IaC & K8s Manifests
    ├── terraform/           # AWS S3, RDS, ElastiCache
    └── k8s/                 # Deployments & KEDA Autoscalers
```

---

##  Quick Start

### 1. Prerequisites
*   NVIDIA GPU (16GB+ VRAM recommended for 1024px)
*   Docker & NVIDIA Container Toolkit
*   Redis & PostgreSQL instances

### 2. Environment Setup
```bash
# Clone the repository
git clone https://github.com/your-org/z-image-turbo-platform.git
cd z-image-turbo-platform

# Install dependencies
pip install -r requirements.txt
```

### 3. Local Development
```bash
# Start the API Shell
uvicorn z_image_api_shell.main:app --reload --port 8000

# In a separate terminal, start the Celery Worker
celery -A z_image_orchestrator.src.core.celery_app worker --loglevel=info
```

### 4. Docker Build (Production)
```bash
docker build -t z-image-worker:latest -f z_image_worker/docker/Dockerfile .
```

---

##  API Usage

### Generate an Image
**Endpoint:** `POST /v1/generate`  
**Headers:** `Authorization: Bearer <JWT>`, `X-Idempotency-Key: <UUID>`

```json
{
  "face_url": "https://assets.com/user_face.jpg",
  "pose_url": "https://assets.com/target_pose.png",
  "prompt": "Professional cinematic portrait, 8k",
  "outfit_prompt": "Navy blue bespoke suit",
  "seed": 42,
  "target_part": "upper"
}
```

### Check Job Status
**Endpoint:** `GET /v1/jobs/{job_id}`

```json
{
  "job_id": "job_uuid_123",
  "status": "INPAINTING",
  "progress": 80,
  "output_url": null
}
```

---

##  Performance & Hardening

*   **VRAM Optimization:** Uses VAE Tiling and Sequential CPU Offloading to support 1024x1024 generation on mid-tier GPUs.
*   **Latency:** `torch.compile` and CUDA Graph Capture reduce the 4-step Turbo pass overhead to milliseconds.
*   **Scalability:** KEDA-based autoscaling triggers new GPU nodes based on Redis queue depth.
*   **Reliability:** Exponential backoff on S3 I/O and SHA-256 HMAC-signed webhooks for secure status delivery.
*   **Determinism:** Strict seed management across all 7 stages ensures identical results for identical parameters.

---

##  Security
*   **M2M Support:** X-API-Key headers for machine integration.
*   **Audit Trails:** Asynchronous logging of all generation metadata.
*   **Rate Limiting:** Sliding window limits via Redis to prevent cost spikes.
*   **Non-Root Containers:** Docker containers run as unprivileged users for K8s security compliance.
