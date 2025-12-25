class WorkerRegistry:
    """
    OPTIMIZATION: Workers check-in with their 'Model-State' and 'Region'.
    Allows the Orchestrator to route a Z-Image job to a worker that
    ALREADY has the model loaded in that specific region.
    """
    def worker_heartbeat(self, worker_id, region, loaded_models: list):
        redis.hset(f"worker_meta:{worker_id}", mapping={
            "region": region,
            "models": ",".join(loaded_models),
            "last_seen": time.time()
        })