import os

class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'car-rental-secret-key-2026'
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL') or 'sqlite:///car_rental.db'
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    # Must be at least 32 bytes for HS256 (RFC 7518)
    JWT_SECRET_KEY = os.environ.get('JWT_SECRET_KEY') or 'car-rental-jwt-secret-key-2026-demo-32bytes'
    JWT_ACCESS_TOKEN_EXPIRES = 604800  # 7 days (robust for demos)
    DEFAULT_CUSTOMER_BALANCE = 10000000  # INR
    CORS_HEADERS = 'Content-Type'
