from datetime import datetime
from app import db

class AccountingReconciliation(db.Model):
    __tablename__ = 'accounting_reconciliations'
    
    id = db.Column(db.Integer, primary_key=True)
    reconciliation_number = db.Column(db.String(50), unique=True, nullable=False)
    reconciliation_date = db.Column(db.Date, nullable=False)
    
    period_start = db.Column(db.Date, nullable=False)
    period_end = db.Column(db.Date, nullable=False)
    
    insurance_type = db.Column(db.String(20))
    insurance_company = db.Column(db.String(100))
    
    system_transactions = db.Column(db.Integer, default=0)
    system_amount = db.Column(db.Numeric(10, 2), default=0.00)
    system_insurance_payment = db.Column(db.Numeric(10, 2), default=0.00)
    system_personal_payment = db.Column(db.Numeric(10, 2), default=0.00)
    
    center_transactions = db.Column(db.Integer, default=0)
    center_amount = db.Column(db.Numeric(10, 2), default=0.00)
    center_insurance_payment = db.Column(db.Numeric(10, 2), default=0.00)
    center_personal_payment = db.Column(db.Numeric(10, 2), default=0.00)
    
    difference_transactions = db.Column(db.Integer, default=0)
    difference_amount = db.Column(db.Numeric(10, 2), default=0.00)
    difference_insurance_payment = db.Column(db.Numeric(10, 2), default=0.00)
    difference_personal_payment = db.Column(db.Numeric(10, 2), default=0.00)
    
    status = db.Column(db.String(20), default='draft')
    
    operator_id = db.Column(db.Integer, db.ForeignKey('users.id'))
    operator_name = db.Column(db.String(64))
    reviewed_by = db.Column(db.Integer, db.ForeignKey('users.id'))
    reviewed_at = db.Column(db.DateTime)
    
    remark = db.Column(db.Text)
    
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    items = db.relationship('AccountingReconciliationItem', backref='reconciliation', lazy='dynamic', cascade='all, delete-orphan')
    settlements = db.relationship('MedicalInsuranceSettlement', backref='reconciliation', lazy='dynamic')
    
    def __repr__(self):
        return f'<AccountingReconciliation {self.reconciliation_number}>'

class AccountingReconciliationItem(db.Model):
    __tablename__ = 'accounting_reconciliation_items'
    
    id = db.Column(db.Integer, primary_key=True)
    reconciliation_id = db.Column(db.Integer, db.ForeignKey('accounting_reconciliations.id'), nullable=False)
    
    settlement_id = db.Column(db.Integer, db.ForeignKey('medical_insurance_settlements.id'))
    settlement_number = db.Column(db.String(50))
    settlement_date = db.Column(db.DateTime)
    
    card_number = db.Column(db.String(50))
    holder_name = db.Column(db.String(64))
    
    system_amount = db.Column(db.Numeric(10, 2), default=0.00)
    system_insurance_payment = db.Column(db.Numeric(10, 2), default=0.00)
    system_personal_payment = db.Column(db.Numeric(10, 2), default=0.00)
    
    center_amount = db.Column(db.Numeric(10, 2), default=0.00)
    center_insurance_payment = db.Column(db.Numeric(10, 2), default=0.00)
    center_personal_payment = db.Column(db.Numeric(10, 2), default=0.00)
    
    difference_amount = db.Column(db.Numeric(10, 2), default=0.00)
    difference_insurance_payment = db.Column(db.Numeric(10, 2), default=0.00)
    difference_personal_payment = db.Column(db.Numeric(10, 2), default=0.00)
    
    status = db.Column(db.String(20), default='matched')
    handle_status = db.Column(db.String(20), default='pending')
    handle_remark = db.Column(db.Text)
    
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def __repr__(self):
        return f'<AccountingReconciliationItem {self.settlement_number}>'

class AccountingAdjustment(db.Model):
    __tablename__ = 'accounting_adjustments'
    
    id = db.Column(db.Integer, primary_key=True)
    adjustment_number = db.Column(db.String(50), unique=True, nullable=False)
    adjustment_date = db.Column(db.DateTime, default=datetime.utcnow)
    
    reconciliation_item_id = db.Column(db.Integer, db.ForeignKey('accounting_reconciliation_items.id'))
    
    adjustment_type = db.Column(db.String(20), nullable=False)
    adjustment_reason = db.Column(db.Text, nullable=False)
    
    before_amount = db.Column(db.Numeric(10, 2), default=0.00)
    adjust_amount = db.Column(db.Numeric(10, 2), default=0.00)
    after_amount = db.Column(db.Numeric(10, 2), default=0.00)
    
    operator_id = db.Column(db.Integer, db.ForeignKey('users.id'))
    operator_name = db.Column(db.String(64))
    approved_by = db.Column(db.Integer, db.ForeignKey('users.id'))
    approved_at = db.Column(db.DateTime)
    
    status = db.Column(db.String(20), default='pending')
    remark = db.Column(db.Text)
    
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def __repr__(self):
        return f'<AccountingAdjustment {self.adjustment_number}>'
