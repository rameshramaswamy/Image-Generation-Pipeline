from prometheus_client import Counter, Histogram, Gauge

# Business Metrics
JOBS_TOTAL = Counter('platform_jobs_total', 'Total jobs submitted', ['status'])
INFERENCE_LATENCY = Histogram('platform_inference_seconds', 'Time spent on GPU')
QUEUE_DEPTH = Gauge('platform_queue_depth', 'Current jobs in Redis')

# Usage:
# JOBS_TOTAL.labels(status='success').inc()
# with INFERENCE_LATENCY.time():
#    ... generate ...