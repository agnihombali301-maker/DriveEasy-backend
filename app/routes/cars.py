from flask import Blueprint, request, jsonify
from app.models import Car

cars_bp = Blueprint('cars', __name__)

@cars_bp.route('/', methods=['GET'])
def list_cars():
    model = (request.args.get('model') or '').strip()
    colour = (request.args.get('colour') or '').strip()
    available = request.args.get('available')
    q = Car.query
    if model:
        q = q.filter(Car.model.ilike(f'%{model}%'))
    if colour:
        q = q.filter(Car.colour.ilike(f'%{colour}%'))
    if available is not None:
        q = q.filter(Car.available == (available.lower() == 'true'))
    cars = q.all()
    return jsonify([c.to_dict() for c in cars])

@cars_bp.route('/<int:car_id>', methods=['GET'])
def get_car(car_id):
    car = Car.query.get_or_404(car_id)
    return jsonify(car.to_dict())

@cars_bp.route('/models', methods=['GET'])
def models():
    models_list = [r[0] for r in Car.query.with_entities(Car.model).distinct().all()]
    colours = [r[0] for r in Car.query.with_entities(Car.colour).distinct().all()]
    return jsonify({'models': models_list, 'colours': colours})
