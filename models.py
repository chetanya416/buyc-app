from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()

class OEM(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100))

class OEMSpecs(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    oem_id = db.Column(db.Integer, db.ForeignKey('oem.id'))
    model_name = db.Column(db.String(100))
    model_year = db.Column(db.Integer)
    list_price = db.Column(db.Float)
    mileage = db.Column(db.Float)
    power_bhp = db.Column(db.Integer)
    max_speed = db.Column(db.Integer)

class OEMColors(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    oem_specs_id = db.Column(db.Integer, db.ForeignKey('oem_specs.id'))
    color = db.Column(db.String(50))

class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String, unique=True)
    password = db.Column(db.String)

class Inventory(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    oem_specs_id = db.Column(db.Integer, db.ForeignKey('oem_specs.id'))
    kms = db.Column(db.Integer)
    price = db.Column(db.Float)
    title = db.Column(db.String(200))
    scratches = db.Column(db.String)
    accidents = db.Column(db.Integer)
    owners = db.Column(db.Integer)
    registration = db.Column(db.String)
    image_url = db.Column(db.String)
    description = db.Column(db.String)