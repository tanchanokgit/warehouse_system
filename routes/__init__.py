from .auth_routes import register_auth_routes
from .admin_routes import register_admin_routes
from .user_routes import register_user_routes
from .cart_routes import register_cart_routes
from .request_routes import register_request_routes


def register_routes(app):

    register_auth_routes(app)
    register_admin_routes(app)
    register_user_routes(app)
    register_cart_routes(app)
    register_request_routes(app)