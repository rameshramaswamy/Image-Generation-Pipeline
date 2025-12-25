import os
from celery import Celery
from kombu import Exchange, Queue

celery_app = Celery("image_tasks", broker=os.getenv("REDIS_URL"))

# Define Priority Queues
celery_app.conf.task_queues = [
    Queue("high_priority", Exchange("high"), routing_key="high"),
    Queue("default", Exchange("default"), routing_key="default"),
]

celery_app.conf.task_default_queue = "default"

# Task routing logic
celery_app.conf.task_routes = {
    'tasks.z_image_turbo_gen': {'queue': 'z_image_warm_nodes'},
    'tasks.general_cleanup': {'queue': 'cpu_nodes'}
}