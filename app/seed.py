from app import db
from app.models import User, Car

def seed_database():
    if User.query.filter_by(username='admin').first():
        return
    admin = User(username='admin', role='admin')
    admin.set_password('admin123')
    db.session.add(admin)
    
    cars_data = [
        ('Toyota Innova', 'White', 3500),
        ('Toyota Innova', 'Silver', 3500),
        ('Honda City', 'Black', 2200),
        ('Honda City', 'White', 2200),
        ('Maruti Swift', 'Red', 1500),
        ('Maruti Swift', 'Blue', 1500),
        ('Hyundai Creta', 'White', 4000),
        ('Hyundai Creta', 'Black', 4000),
        ('Mahindra XUV700', 'Grey', 5500),
        ('Toyota Fortuner', 'White', 7500),
        ('Mercedes E-Class', 'Black', 12000),
        ('BMW 3 Series', 'White', 11000),
    ]
    for model, colour, price in cars_data:
        car = Car(model=model, colour=colour, price_per_day=price, available=True)
        db.session.add(car)
    db.session.commit()
