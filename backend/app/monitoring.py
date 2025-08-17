
from prometheus_client import Counter, Histogram, generate_latest, CONTENT_TYPE_LATEST
from fastapi import Response
from time import time

REQUEST_COUNT = Counter("api_requests_total", "Total API requests", ["endpoint", "method", "status"])
REQUEST_LATENCY = Histogram("api_request_latency_seconds", "Latency", ["endpoint", "method"])

def track_request(endpoint: str, method: str, status: int, start: float):
    REQUEST_COUNT.labels(endpoint=endpoint, method=method, status=str(status)).inc()
    REQUEST_LATENCY.labels(endpoint=endpoint, method=method).observe(max(0, time() - start))

def metrics_response():
    return Response(generate_latest(), media_type=CONTENT_TYPE_LATEST)
