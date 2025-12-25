import hashlib

def calculate_request_hash(params: dict) -> str:
    """
    OPTIMIZATION: Generates a unique finger-print for the generation.
    Saves thousands of dollars in GPU costs for redundant requests.
    """
    input_str = f"{params['prompt']}-{params['face_url']}-{params['pose_url']}-{params.get('seed')}"
    return hashlib.sha256(input_str.encode()).hexdigest()

# In API logic:
# request_hash = calculate_request_hash(request.dict())
# existing_result = db.query(GenerationJob).filter(job_hash == request_hash, status == 'COMPLETED').first()
# if existing_result: return {"image_url": existing_result.output_url, "cached": True}