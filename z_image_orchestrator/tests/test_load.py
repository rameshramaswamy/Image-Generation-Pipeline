import httpx
import asyncio

async def submit_job(client, i):
    payload = {
        "prompt": f"Test prompt {i}",
        "face_url": "http://example.com/face.jpg",
        "pose_url": "http://example.com/pose.jpg",
        "outfit_prompt": "suit"
    }
    response = await client.post("http://localhost:8000/generate", json=payload)
    return response.status_code

async def main():
    async with httpx.AsyncClient() as client:
        # Fire 100 requests concurrently
        tasks = [submit_job(client, i) for i in range(100)]
        results = await asyncio.gather(*tasks)
        print(f"Processed 100 requests. Status codes: {set(results)}")

if __name__ == "__main__":
    asyncio.run(main())