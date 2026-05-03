from datetime import datetime
from app import db

class DailyReport(db.Model):
    __tablename__ = 'daily_reports'
    
    id = db.Column(db.Integer, primary_key=True)
    report_date = db.Column(db.Date, unique=True, nullable=False)
    
    total_transactions = db.Column(db.Integer, default=0)
    total_amount = db.Column(db.Numeric(10, 2), default=0.00)
    
    insurance_transactions = db.Column(db.Integer, default=0)
    insurance_amount = db.Column(db.Numeric(10, 2), default=0.00)
    insurance_payment = db.Column(db.Numeric(10, 2), default=0.00)
    personal_payment = db.Column(db.Numeric(10, 2), default=0.00)
    
    cash_transactions = db.Column(db.Integer, default=0)
    cash_amount = db.Column(db.Numeric(10, 2), default=0.00)
    
    wechat_transactions = db.Column(db.Integer, default=0)
    wechat_amount = db.Column(db.Numeric(10, 2), default=0.00)
    
    alipay_transactions = db.Column(db.Integer, default=0)
    alipay_amount = db.Column(db.Numeric(10, 2), default=0.00)
    
    total_items_sold = db.Column(db.Integer, default=0)
    total_quantity_sold = db.Column(db.Numeric(10, 2), default=0.00)
    
    prescription_transactions = db.Column(db.Integer, default=0)
    prescription_amount = db.Column(db.Numeric(10, 2), default=0.00)
    
    total_cost = db.Column(db.Numeric(10, 2), default=0.00)
    total_profit = db.Column(db.Numeric(10, 2), default=0.00)
    profit_margin = db.Column(db.Numeric(5, 2), default=0.00)
    
    is_generated = db.Column(db.Boolean, default=False)
    generated_at = db.Column(db.DateTime)
    generated_by = db.Column(db.Integer, db.ForeignKey('users.id'))
    
    remark = db.Column(db.Text)
    
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def __repr__(self):
        return f'<DailyReport {self.report_date}>'

class SalesReport(db.Model):
    __tablename__ = 'sales_reports'
    
    id = db.Column(db.Integer, primary_key=True)
    report_type = db.Column(db.String(20), nullable=False)
    start_date = db.Column(db.Date, nullable=False)
    end_date = db.Column(db.Date, nullable=False)
    
    total_transactions = db.Column(db.Integer, default=0)
    total_amount = db.Column(db.Numeric(10, 2), default=0.00)
    total_cost = db.Column(db.Numeric(10, 2), default=0.00)
    total_profit = db.Column(db.Numeric(10, 2), default=0.00)
    
    insurance_amount = db.Column(db.Numeric(10, 2), default=0.00)
    cash_amount = db.Column(db.Numeric(10, 2), default=0.00)
    electronic_amount = db.Column(db.Numeric(10, 2), default=0.00)
    
    is_generated = db.Column(db.Boolean, default=False)
    generated_at = db.Column(db.DateTime)
    generated_by = db.Column(db.Integer, db.ForeignKey('users.id'))
    
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    items = db.relationship('SalesReportItem', backref='report', lazy='dynamic', cascade='all, delete-orphan')
    
    def __repr__(self):
        return f'<SalesReport {self.report_type} {self.start_date}-{self.end_date}>'

class SalesReportItem(db.Model):
    __tablename__ = 'sales_report_items'
    
    id = db.Column(db.Integer, primary_key=True)
    report_id = db.Column(db.Integer, db.ForeignKey('sales_reports.id'), nullable=False)
    
    drug_id = db.Column(db.Integer, db.ForeignKey('drugs.id'))
    drug_name = db.Column(db.String(200), nullable=False)
    specification = db.Column(db.String(100))
    category_name = db.Column(db.String(100))
    
    total_quantity = db.Column(db.Numeric(10, 2), default=0.00)
    total_amount = db.Column(db.Numeric(10, 2), default=0.00)
    total_cost = db.Column(db.Numeric(10, 2), default=0.00)
    total_profit = db.Column(db.Numeric(10, 2), default=0.00)
    
    rank = db.Column(db.Integer)
    
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def __repr__(self):
        return f'<SalesReportItem {self.drug_name}>'

class InventoryReport(db.Model):
    __tablename__ = 'inventory_reports'
    
    id = db.Column(db.Integer, primary_key=True)
    report_date = db.Column(db.Date, nullable=False)
    
    total_items = db.Column(db.Integer, default=0)
    total_quantity = db.Column(db.Numeric(10, 2), default=0.00)
    total_value = db.Column(db.Numeric(10, 2), default=0.00)
    
    low_stock_items = db.Column(db.Integer, default=0)
    expired_items = db.Column(db.Integer, default=0)
    near_expired_items = db.Column(db.Integer, default=0)
    
    is_generated = db.Column(db.Boolean, default=False)
    generated_at = db.Column(db.DateTime)
    generated_by = db.Column(db.Integer, db.ForeignKey('users.id'))
    
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def __repr__(self):
        return f'<InventoryReport {self.report_date}>'
