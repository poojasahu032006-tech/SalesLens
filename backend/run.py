"""
SalesLens Application Entry Point
Starts the Flask development server.
"""

import os
from app import create_app

app = create_app(os.getenv("FLASK_ENV", "development"))

if __name__ == "__main__":
    host = os.getenv("FLASK_RUN_HOST", "127.0.0.1")
    port = int(os.getenv("FLASK_RUN_PORT", 5000))
    debug = os.getenv("FLASK_DEBUG", "1") in ["1", "true", "True"]

    print("=" * 70)
    print(" SalesLens REST API Server Starting")
    print(f" URL: http://{host}:{port}")
    print(f" Health check: http://{host}:{port}/api/health")
    print("=" * 70)

    app.run(host=host, port=port, debug=debug)
