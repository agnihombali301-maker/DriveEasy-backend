from flask import Blueprint, request, jsonify
from datetime import datetime
from app import db
from app.models import Booking, Car, User
from app.utils import require_user

bookings_bp = Blueprint('bookings', __name__)

@bookings_bp.route('/', methods=['GET'])
def list_bookings():
    user, payload, err = require_user()
    if err:
        return err[0], err[1]
    if payload.get('role') == 'admin':
        bookings = Booking.query.order_by(Booking.created_at.desc()).all()
    else:
        bookings = Booking.query.filter_by(user_id=user.id).order_by(Booking.created_at.desc()).all()
    return jsonify([b.to_dict() for b in bookings])

@bookings_bp.route('/', methods=['POST'])
def create_booking():
    user, payload, err = require_user()
    if err:
        return err[0], err[1]
    if payload.get('role') != 'customer':
        return jsonify({'error': 'Only customers can book cars'}), 403
    data = request.get_json(silent=True) or {}
    if not isinstance(data, dict):
        return jsonify({'error': 'Invalid request body'}), 400
    car_id = data.get('car_id')
    from_date_str = data.get('from_date')
    to_date_str = data.get('to_date')
    if not car_id or not from_date_str or not to_date_str:
        return jsonify({'error': 'car_id, from_date and to_date required'}), 400
    try:
        from_date = datetime.strptime(from_date_str, '%Y-%m-%d').date()
        to_date = datetime.strptime(to_date_str, '%Y-%m-%d').date()
    except ValueError:
        return jsonify({'error': 'Invalid date format (YYYY-MM-DD)'}), 400
    if from_date >= to_date:
        return jsonify({'error': 'to_date must be after from_date'}), 400
    days = (to_date - from_date).days
    if days < 1:
        return jsonify({'error': 'Minimum 1 day rental'}), 400
    car = Car.query.get(car_id)
    if not car:
        return jsonify({'error': 'Car not found'}), 404
    if not car.available:
        return jsonify({'error': 'Car not available'}), 400
    total_amount = car.price_per_day * days
    if user.balance < total_amount:
        return jsonify({'error': 'Insufficient balance', 'required': total_amount, 'balance': user.balance}), 400
    booking = Booking(user_id=user.id, car_id=car.id, from_date=from_date, to_date=to_date, total_amount=total_amount, status='confirmed')
    user.balance -= total_amount
    db.session.add(booking)
    db.session.commit()
    return jsonify({'message': 'Booking confirmed', 'booking': booking.to_dict(), 'new_balance': user.balance}), 201

@bookings_bp.route('/<int:booking_id>', methods=['GET'])
def get_booking(booking_id):
    user, payload, err = require_user()
    if err:
        return err[0], err[1]
    b = Booking.query.get_or_404(booking_id)
    if payload.get('role') != 'admin' and b.user_id != user.id:
        return jsonify({'error': 'Forbidden'}), 403
    return jsonify(b.to_dict())
