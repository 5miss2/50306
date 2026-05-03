from datetime import datetime
from app import db

class Inventory(db.Model):
    __tablename__ = 'inventory'
    
    id = db.Column(db.Integer, primary_key=True)
    drug_id = db.Column(db.Integer, db.ForeignKey('drugs.id'), nullable=False)
    
    batch_number = db.Column(db.String(50), nullable=False)
    production_date = db.Column(db.Date)
    expiry_date = db.Column(db.Date)
    
    warehouse = db.Column(db.String(100), default='主仓库')
    location = db.Column(db.String(100))
    
    quantity = db.Column(db.Numeric(10, 2), nullable=False, default=0)
    reserved_quantity = db.Column(db.Numeric(10, 2), default=0)
    min_stock = db.Column(db.Numeric(10, 2), default=0)
    max_stock = db.Column(db.Numeric(10, 2), default=0)
    
    unit_cost = db.Column(db.Numeric(10, 2))
    total_cost = db.Column(db.Numeric(10, 2))
    
    status = db.Column(db.String(20), default='normal')
    is_active = db.Column(db.Boolean, default=True)
    
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    records = db.relationship('InventoryRecord', backref='inventory', lazy='dynamic')
    
    __table_args__ = (db.UniqueConstraint('drug_id', 'batch_number', 'warehouse'),)
    
    def is_expired(self):
        if self.expiry_date:
            return self.expiry_date < datetime.now().date()
        return False
    
    def is_low_stock(self):
        return self.quantity <= self.min_stock
    
    def __repr__(self):
        return f'<Inventory Drug:{self.drug_id} Batch:{self.batch_number} Qty:{self.quantity}>'

class InventoryRecord(db.Model):
    __tablename__ = 'inventory_records'
    
    id = db.Column(db.Integer, primary_key=True)
    inventory_id = db.Column(db.Integer, db.ForeignKey('inventory.id'), nullable=False)
    drug_id = db.Column(db.Integer, db.ForeignKey('drugs.id'), nullable=False)
    
    record_type = db.Column(db.String(20), nullable=False)
    reference_type = db.Column(db.String(50))
    reference_id = db.Column(db.Integer)
    reference_number = db.Column(db.String(50))
    
    batch_number = db.Column(db.String(50))
    warehouse = db.Column(db.String(100))
    
    before_quantity = db.Column(db.Numeric(10, 2), nullable=False)
    change_quantity = db.Column(db.Numeric(10, 2), nullable=False)
    after_quantity = db.Column(db.Numeric(10, 2), nullable=False)
    
    unit_cost = db.Column(db.Numeric(10, 2))
    total_cost = db.Column(db.Numeric(10, 2))
    
    operator_id = db.Column(db.Integer, db.ForeignKey('users.id'))
    operator_name = db.Column(db.String(64))
    
    remark = db.Column(db.Text)
    
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def __repr__(self):
        return f'<InventoryRecord {self.record_type} {self.change_quantity}>'

class InventoryCheck(db.Model):
    __tablename__ = 'inventory_checks'
    
    id = db.Column(db.Integer, primary_key=True)
    check_number = db.Column(db.String(50), unique=True, nullable=False)
    check_date = db.Column(db.DateTime, default=datetime.utcnow)
    
    warehouse = db.Column(db.String(100))
    check_type = db.Column(db.String(20), default='full')
    
    total_items = db.Column(db.Integer, default=0)
    abnormal_items = db.Column(db.Integer, default=0)
    total_profit = db.Column(db.Numeric(10, 2), default=0.00)
    total_loss = db.Column(db.Numeric(10, 2), default=0.00)
    
    status = db.Column(db.String(20), default='draft')
    operator_id = db.Column(db.Integer, db.ForeignKey('users.id'))
    operator_name = db.Column(db.String(64))
    approved_by = db.Column(db.Integer, db.ForeignKey('users.id'))
    approved_at = db.Column(db.DateTime)
    
    remark = db.Column(db.Text)
    
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    items = db.relationship('InventoryCheckItem', backref='check', lazy='dynamic', cascade='all, delete-orphan')
    
    def __repr__(self):
        return f'<InventoryCheck {self.check_number}>'

class InventoryCheckItem(db.Model):
    __tablename__ = 'inventory_check_items'
    
    id = db.Column(db.Integer, primary_key=True)
    check_id = db.Column(db.Integer, db.ForeignKey('inventory_checks.id'), nullable=False)
    drug_id = db.Column(db.Integer, db.ForeignKey('drugs.id'), nullable=False)
    
    drug_name = db.Column(db.String(200), nullable=False)
    specification = db.Column(db.String(100))
    batch_number = db.Column(db.String(50))
    warehouse = db.Column(db.String(100))
    
    system_quantity = db.Column(db.Numeric(10, 2), nullable=False)
    actual_quantity = db.Column(db.Numeric(10, 2), nullable=False)
    difference_quantity = db.Column(db.Numeric(10, 2), nullable=False)
    
    unit_cost = db.Column(db.Numeric(10, 2))
    difference_amount = db.Column(db.Numeric(10, 2))
    
    status = db.Column(db.String(20), default='normal')
    remark = db.Column(db.Text)
    
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def __repr__(self):
        return f'<InventoryCheckItem {self.drug_name}>'
