from flask import Flask, jsonify, request
from models import db, OEM, OEMSpecs, OEMColors, Inventory, User
from flask_cors import CORS

app = Flask(__name__)
CORS(app)

# ✅ Force DB inside instance folder
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///db.sqlite3'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db.init_app(app)

# ---------------- CREATE DB ----------------
with app.app_context():
    db.create_all()

# ---------------- HOME ----------------
@app.route('/')
def home():
    return "Backend is running!"

# ---------------- SEED ----------------
@app.route('/seed')
def seed():
    if OEM.query.first():
        return "Already seeded!"

    honda = OEM(name="Honda")
    db.session.add(honda)
    db.session.commit()

    city = OEMSpecs(
        oem_id=honda.id,
        model_name="City",
        model_year=2015,
        list_price=800000,
        mileage=18,
        power_bhp=118,
        max_speed=190
    )
    db.session.add(city)
    db.session.commit()

    for c in ["White", "Black", "Silver"]:
        db.session.add(OEMColors(oem_specs_id=city.id, color=c))

    db.session.commit()

    return "Data Seeded!"

# ---------------- COUNT OEM ----------------
@app.route('/oem/count')
def count_models():
    return jsonify({"count": OEMSpecs.query.count()})

# ---------------- SEARCH OEM ----------------
@app.route('/oem/search')
def search():
    brand = request.args.get('brand')
    model = request.args.get('model')
    year = request.args.get('year')

    if not brand or not model or not year:
        return {"error": "Missing params"}, 400

    result = db.session.query(OEMSpecs).join(OEM).filter(
        OEM.name == brand,
        OEMSpecs.model_name == model,
        OEMSpecs.model_year == int(year)
    ).first()

    if not result:
        return {"error": "Not found"}, 404

    colors = OEMColors.query.filter_by(oem_specs_id=result.id).all()

    return jsonify({
        "brand": brand,
        "model": result.model_name,
        "year": result.model_year,
        "price": result.list_price,
        "mileage": result.mileage,
        "power": result.power_bhp,
        "max_speed": result.max_speed,
        "colors": [c.color for c in colors]
    })

# ---------------- ADD INVENTORY ----------------
@app.route('/inventory/add', methods=['POST'])
def add_inventory():
    data = request.get_json()

    if not data:
        return {"error": "No JSON body"}, 400

    item = Inventory(
        oem_specs_id=data['oem_specs_id'],
        kms=data['kms'],
        price=data['price'],
        title=data['title'],
        scratches=data.get('scratches'),
        accidents=data.get('accidents'),
        owners=data.get('owners'),
        registration=data.get('registration'),
        image_url=data.get('image_url'),
        description=data.get('description')
    )

    db.session.add(item)
    db.session.commit()

    return {"message": "Car added!"}

# ---------------- GET INVENTORY (WITH FILTERS) ----------------
@app.route('/inventory')
def get_inventory():
    min_price = request.args.get('min_price')
    max_price = request.args.get('max_price')
    min_kms = request.args.get('min_kms')
    max_kms = request.args.get('max_kms')
    color = request.args.get('color')

    query = Inventory.query

    if min_price:
        query = query.filter(Inventory.price >= float(min_price))
    if max_price:
        query = query.filter(Inventory.price <= float(max_price))
    if min_kms:
        query = query.filter(Inventory.kms >= int(min_kms))
    if max_kms:
        query = query.filter(Inventory.kms <= int(max_kms))

    # ✅ COLOR FILTER
    if color:
        query = query.join(OEMSpecs).join(OEMColors).filter(OEMColors.color == color)

    items = query.all()

    result = []
    for item in items:
        spec = db.session.get(OEMSpecs, item.oem_specs_id)

        result.append({
            "id": item.id,
            "title": item.title,
            "price": item.price,
            "kms": item.kms,
            "model": spec.model_name,
            "year": spec.model_year,
            "scratches": item.scratches,
            "accidents": item.accidents,
            "owners": item.owners,
            "registration": item.registration,
            "image_url": item.image_url,
            "description": item.description
        })

    return jsonify(result)

# ---------------- DELETE INVENTORY ----------------
@app.route('/inventory/delete', methods=['DELETE'])
def delete_inventory():
    data = request.get_json()
    ids = data.get('ids', [])

    for id in ids:
        item = db.session.get(Inventory, id)
        if item:
            db.session.delete(item)

    db.session.commit()

    return {"message": "Deleted successfully"}




@app.route('/signup', methods=['POST'])
def signup():
    data = request.get_json()

    user = User(
        username=data['username'],
        password=data['password']
    )

    db.session.add(user)
    db.session.commit()

    return {"message": "User created!"}



@app.route('/login', methods=['POST'])
def login():
    data = request.get_json()

    user = User.query.filter_by(
        username=data['username'],
        password=data['password']
    ).first()

    if not user:
        return {"error": "Invalid credentials"}, 401

    return {
        "message": "Login successful",
        "user_id": user.id
    }




# ---------------- UPDATE INVENTORY ----------------
@app.route('/inventory/update/<int:id>', methods=['PUT'])
def update_inventory(id):
    data = request.get_json()

    item = db.session.get(Inventory, id)

    if not item:
        return {"error": "Not found"}, 404

    item.price = data.get('price', item.price)
    item.kms = data.get('kms', item.kms)
    item.title = data.get('title', item.title)
    item.image_url = data.get('image_url', item.image_url)
    item.description = data.get('description', item.description)

    db.session.commit()

    return {"message": "Updated successfully"}

# ---------------- RUN ----------------
if __name__ == '__main__':
    app.run(debug=True)