from datetime import datetime
from app import db

class DrugCategory(db.Model):
    __tablename__ = 'drug_categories'
    
    id = db.Column(db.Integer, primary_key=True)
    code = db.Column(db.String(20), unique=True, nullable=False)
    name = db.Column(db.String(100), nullable=False)
    description = db.Column(db.String(256))
    parent_id = db.Column(db.Integer, db.ForeignKey('drug_categories.id'))
    is_medical_insurance = db.Column(db.Boolean, default=False)
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    parent = db.relationship('DrugCategory', remote_side=[id], backref='children')
    drugs = db.relationship('Drug', backref='category', lazy='dynamic')
    
    def __repr__(self):
        return f'<DrugCategory {self.name}>'

class Drug(db.Model):
    __tablename__ = 'drugs'
    
    id = db.Column(db.Integer, primary_key=True)
    drug_code = db.Column(db.String(50), unique=True, nullable=False)
    generic_name = db.Column(db.String(200), nullable=False)
    brand_name = db.Column(db.String(200))
    specification = db.Column(db.String(100))
    dosage_form = db.Column(db.String(50))
    manufacturer = db.Column(db.String(200))
    approval_number = db.Column(db.String(50))
    category_id = db.Column(db.Integer, db.ForeignKey('drug_categories.id'), nullable=False)
    
    unit = db.Column(db.String(20), default='盒')
    packing_spec = db.Column(db.String(100))
    storage_condition = db.Column(db.String(200))
    valid_days = db.Column(db.Integer)
    
    is_medical_insurance = db.Column(db.Boolean, default=False)
    medical_insurance_code = db.Column(db.String(50))
    medical_insurance_type = db.Column(db.String(20))
    medical_insurance_ratio = db.Column(db.Float, default=0.0)
    
    unit_price = db.Column(db.Numeric(10, 2), nullable=False)
    cost_price = db.Column(db.Numeric(10, 2))
    retail_price = db.Column(db.Numeric(10, 2))
    member_price = db.Column(db.Numeric(10, 2))
    
    is_active = db.Column(db.Boolean, default=True)
    is_prescription = db.Column(db.Boolean, default=False)
    description = db.Column(db.Text)
    
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    inventories = db.relationship('Inventory', backref='drug', lazy='dynamic')
    prescription_items = db.relationship('PrescriptionItem', backref='drug', lazy='dynamic')
    settlement_items = db.relationship('MedicalInsuranceSettlementItem', backref='drug', lazy='dynamic')
    
    def __repr__(self):
        return f'<Drug {self.generic_name} - {self.drug_code}>'
