import httpx
import logging

class Autoscaler:
    def __init__(self, redis_client):
        self.redis = redis_client
        self.target_latency_sec = 10 # Aim for jobs to start within 10s

    async def check_and_scale(self):
        """
        OPTIMIZATION: Predictive Scaling based on Arrival Rate.
        """
        queue_size = self.redis.llen("high_priority") + self.redis.llen("default")
        # Estimate: If 10 jobs arrive per minute and each takes 4s, 
        # we calculate how many GPUs we need to stay under target_latency.
        
        needed_gpus = self.calculate_needed_nodes(queue_size)
        current_gpus = await self.get_active_gpu_count()

        if needed_gpus > current_gpus:
            logging.info(f"Predictive Scaling: Increasing GPU cluster to {needed_gpus} nodes.")
            await self.trigger_provider_scale(needed_gpus)