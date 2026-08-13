import asyncio
import aiohttp
import json
import time
import os

async def fetch_data(session, url, semaphore):
    async with semaphore:
        try:
            # Replaced time.sleep with asyncio.sleep
            await asyncio.sleep(0.01)
            async with session.get(url, timeout=5) as response:
                response.raise_for_status()
                return await response.json()
        except aiohttp.ClientError as e:
            return {"error": str(e), "url": url}
        except asyncio.TimeoutError:
            return {"error": "Timeout", "url": url}

async def main():
    input_file = os.path.join(os.path.dirname(__file__), '../environment/data/urls.json')
    if not os.path.exists(input_file):
        input_file = os.path.join(os.path.dirname(__file__), 'environment/data/urls.json')
    if not os.path.exists(input_file):
        input_file = '/app/urls.json'
    if not os.path.exists(input_file):
        input_file = 'environment/data/urls.json'
    
    with open(input_file, 'r') as f:
        urls = json.load(f)

    start_time = time.time()
    
    # Correctly instantiated semaphore inside the event loop
    semaphore = asyncio.Semaphore(5)
    
    # Correctly using a single ClientSession
    async with aiohttp.ClientSession() as session:
        tasks = [fetch_data(session, url, semaphore) for url in urls]
        data_results = await asyncio.gather(*tasks)

    results = []
    for url, data in zip(urls, data_results):
        if "error" in data and len(data) == 2: # heuristic to check if it's our error dict
            results.append(data)
        else:
            results.append({"url": url, "data": data})
            
    end_time = time.time()
    print(f"Fetched {len(results)} items in {end_time - start_time:.2f} seconds")

    output_file = '/app/results.json' if os.path.exists('/app') else 'results.json'
    with open(output_file, 'w') as f:
        json.dump(results, f, indent=2)

if __name__ == "__main__":
    asyncio.run(main())
