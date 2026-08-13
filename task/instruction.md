# Migrate Python Pipeline to Asyncio

The provided script at `/app/pipeline.py` fetches data from a list of URLs concurrently and writes the aggregated results to `/app/results.json`. Currently, it uses `concurrent.futures.ThreadPoolExecutor` and `requests`.

Your task is to refactor `/app/pipeline.py` to use `asyncio` and `aiohttp` instead, to improve its performance and efficiency.

## Requirements
1. **Use `asyncio` and `aiohttp`**: Refactor the script to use modern Python asynchronous programming. 
2. **Concurrency Limit**: The API server cannot handle too many concurrent requests. The original script limited concurrency to 5. You must maintain this exact concurrency limit of 5 in your async implementation.
3. **Connection Pooling**: Do not instantiate a new `aiohttp.ClientSession` for every request. You must reuse a single session across all requests to avoid exhausting TCP sockets.
4. **Non-blocking**: Ensure that your asynchronous implementation does not block the event loop. The original script uses `time.sleep()` for a simulated delay. You must replace it with the appropriate non-blocking async alternative.
5. **Output**: Write the fetched data to `/app/results.json`. Sort the list of results by the `url` key (alphabetically) before writing to ensure deterministic output, exactly as the original script does.

**Note**: You do not need to change the URLs in `urls.json`. You must keep the timeout of 5 seconds on the HTTP requests.

You have 30 minutes to complete this task.
