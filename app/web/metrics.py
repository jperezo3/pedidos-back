import json
import os
import time

from flask import g, request


def register_metrics(app):
    @app.before_request
    def start_request_timer():
        g.request_started_at = time.perf_counter()

    @app.after_request
    def publish_request_metrics(response):
        duration_ms = (time.perf_counter() - g.request_started_at) * 1000
        metrics = {
            "_aws": {
                "Timestamp": int(time.time() * 1000),
                "CloudWatchMetrics": [{
                    "Namespace": "Pedidos/API",
                    "Dimensions": [["Service", "Route"]],
                    "Metrics": [
                        {"Name": "RequestCount", "Unit": "Count"},
                        {"Name": "RequestLatencyMs", "Unit": "Milliseconds"},
                        {"Name": "ServerErrorCount", "Unit": "Count"},
                    ],
                }],
            },
            "Service": os.getenv("SERVICE_NAME", "api-pedidos"),
            "Route": request.url_rule.rule if request.url_rule else "unmatched",
            "RequestCount": 1,
            "RequestLatencyMs": round(duration_ms, 2),
            "ServerErrorCount": int(response.status_code >= 500),
        }
        print(json.dumps(metrics), flush=True)
        return response
