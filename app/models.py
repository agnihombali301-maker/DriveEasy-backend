from datetime import datetime
from app import db
import bcrypt

class User(db.Model):
    __tablename__ = 'users'
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    password_hash = db.Column(db.String(128), nullable=False)
    role = db.Column(db.String(20), nullable=False)
    balance = db.Column(db.Float, default=0)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    q1 = db.Column(db.String(200))
    q2 = db.Column(db.String(200))
    q3 = db.Column(db.String(200))
    a1_hash = db.Column(db.String(128))
    a2_hash = db.Column(db.String(128))
    a3_hash = db.Column(db.String(128))
    
    def set_password(self, password):
        self.password_hash = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
    
    def check_password(self, password):
        return bcrypt.checkpw(password.encode('utf-8'), self.password_hash.encode('utf-8'))
    
    def set_answer(self, idx, answer):
        h = bcrypt.hashpw(answer.strip().lower().encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
        if idx == 1: self.a1_hash = h
        elif idx == 2: self.a2_hash = h
        else: self.a3_hash = h
    
    def check_answer(self, idx, answer):
        h = getattr(self, f'a{idx}_hash')
        if not h: return False
        return bcrypt.checkpw(answer.strip().lower().encode('utf-8'), h.encode('utf-8'))
    
    def to_dict(self):
        d = {'id': self.id, 'username': self.username, 'role': self.role, 'created_at': self.created_at.isoformat() if self.created_at else None}
        if self.role == 'customer':
            d['balance'] = self.balance
            d['q1'] = self.q1
            d['q2'] = self.q2
            d['q3'] = self.q3
        return d


class Car(db.Model):
    __tablename__ = 'cars'
    id = db.Column(db.Integer, primary_key=True)
    model = db.Column(db.String(100), nullable=False)
    colour = db.Column(db.String(50), nullable=False)
    price_per_day = db.Column(db.Float, nullable=False)  # INR
    available = db.Column(db.Boolean, default=True)
    image_url = db.Column(db.String(500), nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def to_dict(self):
        return {
            'id': self.id, 'model': self.model, 'colour': self.colour,
            'price_per_day': self.price_per_day, 'available': self.available,
            'image_url': self.image_url,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }


class Booking(db.Model):
    __tablename__ = 'bookings'
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    car_id = db.Column(db.Integer, db.ForeignKey('cars.id'), nullable=False)
    from_date = db.Column(db.Date, nullable=False)
    to_date = db.Column(db.Date, nullable=False)
    total_amount = db.Column(db.Float, nullable=False)
    status = db.Column(db.String(20), default='confirmed')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    user = db.relationship('User', backref=db.backref('bookings', lazy=True))
    car = db.relationship('Car', backref=db.backref('bookings', lazy=True))
    
    def to_dict(self):
        return {
            'id': self.id, 'user_id': self.user_id, 'car_id': self.car_id,
            'from_date': self.from_date.isoformat() if self.from_date else None,
            'to_date': self.to_date.isoformat() if self.to_date else None,
            'total_amount': self.total_amount, 'status': self.status,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'car': self.car.to_dict() if self.car else None
        }
