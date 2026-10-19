"""
SalesLens API Blueprints Registration
"""

from .auth_routes import auth_bp
from .health_routes import health_bp
from .category_routes import category_bp
from .product_routes import product_bp
from .customer_routes import customer_bp
from .order_routes import order_bp
from .inventory_routes import inventory_bp
from .alert_routes import alert_bp
from .analytics_routes import analytics_bp


def register_blueprints(app):
    """Registers all REST API blueprints with the Flask application instance."""
    app.register_blueprint(auth_bp)
    app.register_blueprint(health_bp)
    app.register_blueprint(category_bp)
    app.register_blueprint(product_bp)
    app.register_blueprint(customer_bp)
    app.register_blueprint(order_bp)
    app.register_blueprint(inventory_bp)
    app.register_blueprint(alert_bp)
    app.register_blueprint(analytics_bp)
