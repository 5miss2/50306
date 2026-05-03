from datetime import datetime
from app import db

class Prescription(db.Model):
    __tablename__ = 'prescriptions'
    
    id = db.Column(db.Integer, primary_key=True)
    prescription_number = db.Column(db.String(50), unique=True, nullable=False)
    patient_name = db.Column(db.String(64), nullable=False)
    patient_id_card = db.Column(db.String(18))
    patient_gender = db.Column(db.String(10))
    patient_age = db.Column(db.Integer)
    patient_phone = db.Column(db.String(20))
    
    medical_insurance_card = db.Column(db.String(50))
    medical_insurance_type = db.Column(db.String(20))
    
    diagnosis = db.Column(db.Text)
    doctor_name = db.Column(db.String(64))
    doctor_department = db.Column(db.String(100))
    hospital_name = db.Column(db.String(200))
    
    prescription_date = db.Column(db.DateTime, nullable=False)
    valid_days = db.Column(db.Integer, default=3)
    is_urgent = db.Column(db.Boolean, default=False)
    
    status = db.Column(db.String(20), default='pending')
    created_by = db.Column(db.Integer, db.ForeignKey('users.id'))
    reviewed_by = db.Column(db.Integer, db.ForeignKey('users.id'))
    reviewed_at = db.Column(db.DateTime)
    review_remark = db.Column(db.Text)
    
    settlement_id = db.Column(db.Integer, db.ForeignKey('medical_insurance_settlements.id'))
    
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    items = db.relationship('PrescriptionItem', backref='prescription', lazy='dynamic', cascade='all, delete-orphan')
    
    def __repr__(self):
        return f'<Prescription {self.prescription_number}>'

class PrescriptionItem(db.Model):
    __tablename__ = 'prescription_items'
    
    id = db.Column(db.Integer, primary_key=True)
    prescription_id = db.Column(db.Integer, db.ForeignKey('prescriptions.id'), nullable=False)
    drug_id = db.Column(db.Integer, db.ForeignKey('drugs.id'), nullable=False)
    
    drug_name = db.Column(db.String(200), nullable=False)
    specification = db.Column(db.String(100))
    unit = db.Column(db.String(20))
    quantity = db.Column(db.Numeric(10, 2), nullable=False)
    
    dosage = db.Column(db.String(100))
    frequency = db.Column(db.String(100))
    usage = db.Column(db.String(100))
    days = db.Column(db.Integer)
    
    unit_price = db.Column(db.Numeric(10, 2), nullable=False)
    total_amount = db.Column(db.Numeric(10, 2), nullable=False)
    
    is_medical_insurance = db.Column(db.Boolean, default=False)
    
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def __repr__(self):
        return f'<PrescriptionItem {self.drug_name} x {self.quantity}>'
