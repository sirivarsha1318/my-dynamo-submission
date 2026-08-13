from aiohttp import web
import asyncio
import json
import socket

# Global state to track metrics
active_requests = 0
max_concurrent_requests = 0
unique_ports = set()
total_requests = 0

async def handle_user(request):
    global active_requests, max_concurrent_requests, unique_ports, total_requests
    
    # Track the remote port to count unique TCP connections (session reuse)
    # request.transport can be None in some edge cases, so we check
    if request.transport:
        peername = request.transport.get_extra_info('peername')
        if peername:
            unique_ports.add(peername[1])

    active_requests += 1
    total_requests += 1
    if active_requests > max_concurrent_requests:
        max_concurrent_requests = active_requests

    try:
        # Inject delay to test event loop blocking vs concurrency
        await asyncio.sleep(0.15)
        
        user_id = request.match_info.get('id', 'unknown')
        data = {"id": user_id, "name": f"User {user_id}", "status": "active"}
        return web.json_response(data)
    finally:
        active_requests -= 1

async def handle_metrics(request):
    """Endpoint for the verifier to fetch metrics"""
    return web.json_response({
        "max_concurrent_requests": max_concurrent_requests,
        "unique_connections": len(unique_ports),
        "total_requests": total_requests
    })

async def init_app():
    app = web.Application()
    app.router.add_get('/api/users/{id}', handle_user)
    app.router.add_get('/metrics', handle_metrics)
    return app

if __name__ == '__main__':
    web.run_app(init_app(), host='localhost', port=8081)
