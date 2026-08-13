import json
import os
import subprocess
import time
import requests
import pytest
import sys

@pytest.fixture(scope="session", autouse=True)
def setup_mock_server():
    """Starts the mock server in the background for the entire test session."""
    server_script = os.path.join(os.path.dirname(__file__), 'mock_server.py')
    proc = subprocess.Popen([sys.executable, server_script], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    
    # Wait for server to be ready
    server_ready = False
    for _ in range(100):
        try:
            res = requests.get("http://localhost:8081/metrics")
            if res.status_code == 200:
                server_ready = True
                break
        except requests.exceptions.ConnectionError:
            time.sleep(0.2)
            
    if not server_ready:
        proc.terminate()
        stdout, stderr = proc.communicate()
        pytest.fail(f"Mock server failed to start. stdout: {stdout.decode('utf-8')}, stderr: {stderr.decode('utf-8')}")
        
    yield
    
    proc.terminate()
    proc.wait()

def test_pipeline_execution():
    """
    Runs the agent's pipeline.py and verifies execution time.
    If the event loop is blocked (e.g. using time.sleep instead of asyncio.sleep),
    the execution will take > 3 seconds (20 requests * 0.15s delay = 3s sequential).
    With a concurrency limit of 5, it should take ~ (20/5) * 0.15 = 0.6 seconds.
    We set a strict timeout of 2.0 seconds.
    """
    # Clean up previous results if any
    if os.path.exists('/app/results.json'):
        os.remove('/app/results.json')
    
    # We copy the pipeline.py to /app/pipeline.py in the Dockerfile
    # and the agent edits it there.
    script_path = 'pipeline_partial.py'
    
    start_time = time.time()
    result = subprocess.run([sys.executable, script_path], capture_output=True, text=True)
    end_time = time.time()
    
    # Check if the script executed successfully
    assert result.returncode == 0, f"Script failed with error:\n{result.stderr}"
    
    execution_time = end_time - start_time
    assert execution_time < 2.0, f"Execution took {execution_time:.2f}s (max 2.0s). The event loop is likely blocked (e.g. using time.sleep) or concurrency is broken."

def test_results_output():
    """
    Verifies that the generated results.json matches the expected output exactly.
    """
    results_path = '/app/results.json' if os.path.exists('/app/results.json') else 'results.json'
    if not os.path.exists(results_path):
        results_path = 'results.json'
    assert os.path.exists(results_path), "results.json was not created"
    
    with open(results_path, 'r') as f:
        results = json.load(f)
        
    assert len(results) == 20, f"Expected 20 results, got {len(results)}"
    
    for i, item in enumerate(results):
        expected_url = f"http://localhost:8081/api/users/{i+1}"
        assert item["url"] == expected_url, f"Item {i} url mismatch"
        assert "data" in item, f"Item {i} missing 'data' key"
        assert item["data"]["id"] == str(i+1)

def test_server_metrics():
    """
    Verifies that the agent correctly implemented connection pooling and concurrency limits.
    """
    # Fetch metrics from the mock server
    res = requests.get("http://localhost:8081/metrics")
    assert res.status_code == 200
    metrics = res.json()
    
    # Connection pooling: if a new ClientSession is created per request,
    # unique_connections will be ~20. With one session, it should be 1-2.
    assert metrics["unique_connections"] <= 5, f"Too many unique connections ({metrics['unique_connections']}). You must reuse a single aiohttp.ClientSession."
    
    # Concurrency limit: the semaphore should restrict max concurrent active requests to 5.
    assert metrics["max_concurrent_requests"] <= 5, f"Concurrency limit exceeded. Max concurrent requests was {metrics['max_concurrent_requests']}, expected 5."
    assert metrics["total_requests"] == 20, f"Expected 20 total requests, got {metrics['total_requests']}"
