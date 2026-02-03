from flask import Blueprint, request, jsonify
from app import db
from app.models import User, Car, Booking
from app.utils import require_user

admin_bp = Blueprint('admin', __name__)

@admin_bp.route('/users', methods=['GET'])
def list_users():
    user, payload, err = require_user()
    if err:
        return err[0], err[1]
    if payload.get('role') != 'admin':
        return jsonify({'error': 'Admin access required'}), 403
    users = User.query.all()
    return jsonify([u.to_dict() for u in users])

@admin_bp.route('/users/<int:user_id>', methods=['GET', 'PUT', 'DELETE'])
def user_ops(user_id):
    user, payload, err = require_user()
    if err:
        return err[0], err[1]
    if payload.get('role') != 'admin':
        return jsonify({'error': 'Admin access required'}), 403
    target = User.query.get_or_404(user_id)
    if request.method == 'GET':
        return jsonify(target.to_dict())
    if request.method == 'DELETE':
        if target.role == 'admin':
            return jsonify({'error': 'Cannot delete admin'}), 400
        db.session.delete(target)
        db.session.commit()
        return jsonify({'message': 'User deleted'})
    data = request.get_json() or {}
    if 'balance' in data and target.role == 'customer':
        target.balance = float(data['balance'])
    if 'username' in data:
        target.username = str(data['username']).strip()
    db.session.commit()
    return jsonify(target.to_dict())

@admin_bp.route('/cars', methods=['POST'])
def create_car():
    user, payload, err = require_user()
    if err:
        return err[0], err[1]
    if payload.get('role') != 'admin':
        return jsonify({'error': 'Admin access required'}), 403
    data = request.get_json()
    model = (data.get('model') or '').strip()
    colour = (data.get('colour') or '').strip()
    price_per_day = float(data.get('price_per_day', 0))
    available = data.get('available', True)
    if not model or not colour:
        return jsonify({'error': 'model and colour required'}), 400
    car = Car(model=model, colour=colour, price_per_day=price_per_day, available=available)
    db.session.add(car)
    db.session.commit()
    return jsonify(car.to_dict()), 201

@admin_bp.route('/cars/<int:car_id>', methods=['PUT', 'DELETE'])
def car_ops(car_id):
    user, payload, err = require_user()
    if err:
        return err[0], err[1]
    if payload.get('role') != 'admin':
        return jsonify({'error': 'Admin access required'}), 403
    car = Car.query.get_or_404(car_id)
    if request.method == 'DELETE':
        db.session.delete(car)
        db.session.commit()
        return jsonify({'message': 'Car deleted'})
    data = request.get_json() or {}
    for key in ['model', 'colour', 'price_per_day', 'available']:
        if key in data:
            setattr(car, key, data[key])
    db.session.commit()
    return jsonify(car.to_dict())

@admin_bp.route('/bookings/<int:booking_id>', methods=['PUT', 'DELETE'])
def booking_ops(booking_id):
    user, payload, err = require_user()
    if err:
        return err[0], err[1]
    if payload.get('role') != 'admin':
        return jsonify({'error': 'Admin access required'}), 403
    b = Booking.query.get_or_404(booking_id)
    if request.method == 'DELETE':
        cust = User.query.get(b.user_id)
        if cust:
            cust.balance += b.total_amount
        db.session.delete(b)
        db.session.commit()
        return jsonify({'message': 'Booking cancelled'})
    data = request.get_json() or {}
    if 'status' in data:
        b.status = data['status']
    db.session.commit()
    return jsonify(b.to_dict())
