"""CloudNote-AI application entry point.

Run the application:
    python run.py

Run with specific environment:
    FLASK_ENV=production python run.py
"""

import os
from app import create_app

config_name = os.environ.get("FLASK_ENV", "development")
app = create_app(config_name)

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    debug = config_name == "development"
    app.run(host="0.0.0.0", port=port, debug=debug)
