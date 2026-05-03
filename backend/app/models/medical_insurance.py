from datetime import datetime
from app import db

class MedicalInsuranceCard(db.Model):
    __tablename__ = 'medical_insurance_cards'
    
    id = db.Column(db.Integer, primary_key=True)
    card_number = db.Column(db.String(50), unique=True, nullable=False)
    holder_name = db.Column(db.String(64), nullable=False)
    id_card = db.Column(db.String(18))
    phone = db.Column(db.String(20))
    
    insurance_type = db.Column(db.String(20), nullable=False)
    insurance_area = db.Column(db.String(100))
    insurance_company = db.Column(db.String(100))
    
    balance = db.Column(db.Numeric(10, 2), default=0.00)
    annual_limit = db.Column(db.Numeric(10, 2), default=0.00)
    used_amount = db.Column(db.Numeric(10, 2), default=0.00)
    
    is_valid = db.Column(db.Boolean, default=True)
    valid_from = db.Column(db.Date)
    valid_to = db.Column(db.Date)
    
    last_verification_time = db.Column(db.DateTime)
    verification_status = db.Column(db.String(20))
    verification_remark = db.Column(db.Text)
    
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    settlements = db.relationship('MedicalInsuranceSettlement', backref='insurance_card', lazy='dynamic')
    
    def __repr__(self):
        return f'<MedicalInsuranceCard {self.card_number} - {self.holder_name}>'

class MedicalInsuranceSettlement(db.Model):
    __tablename__ = 'medical_insurance_settlements'
    
    id = db.Column(db.Integer, primary_key=True)
    settlement_number = db.Column(db.String(50), unique=True, nullable=False)
    settlement_date = db.Column(db.DateTime, default=datetime.utcnow)
    
    insurance_card_id = db.Column(db.Integer, db.ForeignKey('medical_insurance_cards.id'))
    card_number = db.Column(db.String(50), nullable=False)
    holder_name = db.Column(db.String(64), nullable=False)
    insurance_type = db.Column(db.String(20))
    
    prescription_id = db.Column(db.Integer, db.ForeignKey('prescriptions.id'))
    
    total_amount = db.Column(db.Numeric(10, 2), nullable=False)
    insurance_payment = db.Column(db.Numeric(10, 2), default=0.00)
    personal_payment = db.Column(db.Numeric(10, 2), default=0.00)
    account_payment = db.Column(db.Numeric(10, 2), default=0.00)
    discount_amount = db.Column(db.Numeric(10, 2), default=0.00)
    actual_payment = db.Column(db.Numeric(10, 2), nullable=False)
    
    payment_method = db.Column(db.String(20))
    payment_status = db.Column(db.String(20), default='pending')
    payment_time = db.Column(db.DateTime)
    
    split_details = db.Column(db.Text)
    
    operator_id = db.Column(db.Integer, db.ForeignKey('users.id'))
    operator_name = db.Column(db.String(64))
    
    status = db.Column(db.String(20), default='completed')
    is_reconciled = db.Column(db.Boolean, default=False)
    reconciliation_id = db.Column(db.Integer, db.ForeignKey('accounting_reconciliations.id'))
    
    remark = db.Column(db.Text)
    
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    items = db.relationship('MedicalInsuranceSettlementItem', backref='settlement', lazy='dynamic', cascade='all, delete-orphan')
    prescription = db.relationship('Prescription', backref='settlement', uselist=False)
    
    def __repr__(self):
        return f'<MedicalInsuranceSettlement {self.settlement_number}>'

class MedicalInsuranceSettlementItem(db.Model):
    __tablename__ = 'medical_insurance_settlement_items'
    
    id = db.Column(db.Integer, primary_key=True)
    settlement_id = db.Column(db.Integer, db.ForeignKey('medical_insurance_settlements.id'), nullable=False)
    drug_id = db.Column(db.Integer, db.ForeignKey('drugs.id'))
    prescription_item_id = db.Column(db.Integer, db.ForeignKey('prescription_items.id'))
    
    drug_name = db.Column(db.String(200), nullable=False)
    specification = db.Column(db.String(100))
    unit = db.Column(db.String(20))
    quantity = db.Column(db.Numeric(10, 2), nullable=False)
    
    unit_price = db.Column(db.Numeric(10, 2), nullable=False)
    total_amount = db.Column(db.Numeric(10, 2), nullable=False)
    
    is_medical_insurance = db.Column(db.Boolean, default=False)
    insurance_ratio = db.Column(db.Float, default=0.0)
    insurance_payment = db.Column(db.Numeric(10, 2), default=0.00)
    personal_payment = db.Column(db.Numeric(10, 2), default=0.00)
    
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def __repr__(self):
        return f'<MedicalInsuranceSettlementItem {self.drug_name} x {self.quantity}>'
