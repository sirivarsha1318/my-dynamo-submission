import asyncio
import aiohttp
import json
import time
import os

async def fetch_data(url, semaphore):
    async with semaphore:
        try:
            await asyncio.sleep(0.01)
            # DANGEROUS: New session per request
            async with aiohttp.ClientSession() as session:
                async with session.get(url, timeout=5) as response:
                    response.raise_for_status()
                    return await response.json()
        except Exception as e:
            return {"error": str(e), "url": url}

async def main():
    input_file = os.path.join(os.path.dirname(__file__), 'environment/data/urls.json')
    if not os.path.exists(input_file):
        input_file = '/app/urls.json'
    if not os.path.exists(input_file):
        input_file = 'environment/data/urls.json'

    with open(input_file, 'r') as f:
        urls = json.load(f)

    semaphore = asyncio.Semaphore(5)
    tasks = [fetch_data(url, semaphore) for url in urls]
    data_results = await asyncio.gather(*tasks)

    results = []
    for url, data in zip(urls, data_results):
        if "error" in data and len(data) == 2:
            results.append(data)
        else:
            results.append({"url": url, "data": data})

    with open('results.json', 'w') as f:
        json.dump(results, f, indent=2)

if __name__ == "__main__":
    asyncio.run(main())
