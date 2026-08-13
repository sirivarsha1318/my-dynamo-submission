import concurrent.futures
import threading
import requests
import json
import time
import os

# A semaphore to limit concurrent requests
MAX_CONCURRENT_REQUESTS = 5
semaphore = threading.BoundedSemaphore(MAX_CONCURRENT_REQUESTS)

def fetch_data(url):
    with semaphore:
        try:
            # Simulate processing delay / exponential backoff
            time.sleep(0.01) 
            response = requests.get(url, timeout=5)
            response.raise_for_status()
            return response.json()
        except requests.RequestException as e:
            return {"error": str(e), "url": url}

def main():
    # Read the input dataset
    input_file = os.path.join(os.path.dirname(__file__), 'urls.json')
    if not os.path.exists(input_file):
        input_file = 'urls.json'

    with open(input_file, 'r') as f:
        urls = json.load(f)

    results = []
    
    start_time = time.time()
    with concurrent.futures.ThreadPoolExecutor(max_workers=20) as executor:
        future_to_url = {executor.submit(fetch_data, url): url for url in urls}
        for future in concurrent.futures.as_completed(future_to_url):
            url = future_to_url[future]
            try:
                data = future.result()
                results.append({"url": url, "data": data})
            except Exception as exc:
                results.append({"url": url, "error": str(exc)})
    
    end_time = time.time()
    print(f"Fetched {len(results)} items in {end_time - start_time:.2f} seconds")

    # Output to results.json
    results.sort(key=lambda x: x["url"]) # Ensure deterministic output order
    with open('results.json', 'w') as f:
        json.dump(results, f, indent=2)

if __name__ == "__main__":
    main()
