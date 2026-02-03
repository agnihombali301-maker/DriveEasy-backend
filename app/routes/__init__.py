from app.routes.auth import auth_bp
from app.routes.cars import cars_bp
from app.routes.bookings import bookings_bp
from app.routes.admin import admin_bp

__all__ = ['auth_bp', 'cars_bp', 'bookings_bp', 'admin_bp']
