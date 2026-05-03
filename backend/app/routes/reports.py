from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from app import db
from app.models import (
    DailyReport, SalesReport, SalesReportItem, InventoryReport,
    MedicalInsuranceSettlement, Prescription, User, Drug, Inventory
)
from app.routes.auth import permission_required
from datetime import datetime, date, timedelta
from sqlalchemy import func
import uuid

reports_bp = Blueprint('reports', __name__)

def generate_report_number():
    date_str = datetime.now().strftime('%Y%m%d')
    uuid_str = uuid.uuid4().hex[:6].upper()
    return f'RPT{date_str}{uuid_str}'

@reports_bp.route('/daily/generate', methods=['POST'])
@jwt_required()
@permission_required('report_manage')
def generate_daily_report():
    data = request.get_json()
    user_id = get_jwt_identity()
    
    report_date = date.today()
    if data and data.get('report_date'):
        try:
            report_date = datetime.strptime(data.get('report_date'), '%Y-%m-%d').date()
        except:
            pass
    
    existing = DailyReport.query.filter_by(report_date=report_date).first()
    if existing:
        return jsonify({'error': '该日期的日报已存在'}), 400
    
    start_datetime = datetime.combine(report_date, datetime.min.time())
    end_datetime = datetime.combine(report_date + timedelta(days=1), datetime.min.time())
    
    settlements = MedicalInsuranceSettlement.query.filter(
        MedicalInsuranceSettlement.settlement_date >= start_datetime,
        MedicalInsuranceSettlement.settlement_date < end_datetime,
        MedicalInsuranceSettlement.status == 'completed'
    ).all()
    
    total_transactions = len(settlements)
    total_amount = sum(float(s.total_amount) for s in settlements)
    insurance_transactions = sum(1 for s in settlements if s.insurance_payment > 0)
    insurance_amount = sum(float(s.insurance_payment) for s in settlements)
    insurance_payment_total = sum(float(s.insurance_payment) for s in settlements)
    personal_payment_total = sum(float(s.personal_payment) for s in settlements)
    
    report = DailyReport(
        report_date=report_date,
        total_transactions=total_transactions,
        total_amount=total_amount,
        insurance_transactions=insurance_transactions,
        insurance_amount=insurance_amount,
        insurance_payment=insurance_payment_total,
        personal_payment=personal_payment_total,
        total_cost=0,
        total_profit=0,
        is_generated=True,
        generated_at=datetime.now(),
        generated_by=user_id
    )
    
    db.session.add(report)
    db.session.commit()
    
    return jsonify({
        'message': '日报生成成功',
        'report': {
            'id': report.id,
            'report_date': report.report_date.isoformat(),
            'total_transactions': report.total_transactions,
            'total_amount': float(report.total_amount)
        }
    }), 201

@reports_bp.route('/daily', methods=['GET'])
@jwt_required()
def get_daily_reports():
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 20, type=int)
    start_date = request.args.get('start_date')
    end_date = request.args.get('end_date')
    
    query = DailyReport.query
    
    if start_date:
        query = query.filter(DailyReport.report_date >= datetime.strptime(start_date, '%Y-%m-%d').date())
    
    if end_date:
        query = query.filter(DailyReport.report_date <= datetime.strptime(end_date, '%Y-%m-%d').date())
    
    query = query.order_by(DailyReport.report_date.desc())
    pagination = query.paginate(page=page, per_page=per_page, error_out=False)
    
    return jsonify({
        'total': pagination.total,
        'pages': pagination.pages,
        'current_page': page,
        'reports': [{
            'id': report.id,
            'report_date': report.report_date.isoformat() if report.report_date else None,
            'total_transactions': report.total_transactions,
            'total_amount': float(report.total_amount) if report.total_amount else 0,
            'insurance_transactions': report.insurance_transactions,
            'insurance_amount': float(report.insurance_amount) if report.insurance_amount else 0,
            'insurance_payment': float(report.insurance_payment) if report.insurance_payment else 0,
            'personal_payment': float(report.personal_payment) if report.personal_payment else 0,
            'cash_amount': float(report.cash_amount) if report.cash_amount else 0,
            'total_cost': float(report.total_cost) if report.total_cost else 0,
            'total_profit': float(report.total_profit) if report.total_profit else 0,
            'is_generated': report.is_generated,
            'created_at': report.created_at.isoformat() if report.created_at else None
        } for report in pagination.items]
    }), 200

@reports_bp.route('/daily/<int:report_id>', methods=['GET'])
@jwt_required()
def get_daily_report_detail(report_id):
    report = DailyReport.query.get(report_id)
    
    if not report:
        return jsonify({'error': '日报不存在'}), 404
    
    return jsonify({
        'id': report.id,
        'report_date': report.report_date.isoformat() if report.report_date else None,
        'total_transactions': report.total_transactions,
        'total_amount': float(report.total_amount) if report.total_amount else 0,
        'insurance_transactions': report.insurance_transactions,
        'insurance_amount': float(report.insurance_amount) if report.insurance_amount else 0,
        'insurance_payment': float(report.insurance_payment) if report.insurance_payment else 0,
        'personal_payment': float(report.personal_payment) if report.personal_payment else 0,
        'cash_transactions': report.cash_transactions,
        'cash_amount': float(report.cash_amount) if report.cash_amount else 0,
        'wechat_transactions': report.wechat_transactions,
        'wechat_amount': float(report.wechat_amount) if report.wechat_amount else 0,
        'alipay_transactions': report.alipay_transactions,
        'alipay_amount': float(report.alipay_amount) if report.alipay_amount else 0,
        'total_items_sold': report.total_items_sold,
        'total_quantity_sold': float(report.total_quantity_sold) if report.total_quantity_sold else 0,
        'prescription_transactions': report.prescription_transactions,
        'prescription_amount': float(report.prescription_amount) if report.prescription_amount else 0,
        'total_cost': float(report.total_cost) if report.total_cost else 0,
        'total_profit': float(report.total_profit) if report.total_profit else 0,
        'profit_margin': float(report.profit_margin) if report.profit_margin else 0,
        'is_generated': report.is_generated,
        'generated_at': report.generated_at.isoformat() if report.generated_at else None,
        'remark': report.remark,
        'created_at': report.created_at.isoformat() if report.created_at else None
    }), 200

@reports_bp.route('/sales/generate', methods=['POST'])
@jwt_required()
@permission_required('report_manage')
def generate_sales_report():
    data = request.get_json()
    user_id = get_jwt_identity()
    
    if not data or not data.get('start_date') or not data.get('end_date'):
        return jsonify({'error': '开始日期和结束日期不能为空'}), 400
    
    try:
        start_date = datetime.strptime(data.get('start_date'), '%Y-%m-%d').date()
        end_date = datetime.strptime(data.get('end_date'), '%Y-%m-%d').date()
    except:
        return jsonify({'error': '日期格式错误'}), 400
    
    report_type = data.get('report_type', 'custom')
    
    start_datetime = datetime.combine(start_date, datetime.min.time())
    end_datetime = datetime.combine(end_date + timedelta(days=1), datetime.min.time())
    
    settlements = MedicalInsuranceSettlement.query.filter(
        MedicalInsuranceSettlement.settlement_date >= start_datetime,
        MedicalInsuranceSettlement.settlement_date < end_datetime,
        MedicalInsuranceSettlement.status == 'completed'
    ).all()
    
    total_transactions = len(settlements)
    total_amount = sum(float(s.total_amount) for s in settlements)
    insurance_amount = sum(float(s.insurance_payment) for s in settlements)
    
    report = SalesReport(
        report_type=report_type,
        start_date=start_date,
        end_date=end_date,
        total_transactions=total_transactions,
        total_amount=total_amount,
        insurance_amount=insurance_amount,
        is_generated=True,
        generated_at=datetime.now(),
        generated_by=user_id
    )
    
    db.session.add(report)
    db.session.commit()
    
    return jsonify({
        'message': '销售报表生成成功',
        'report': {
            'id': report.id,
            'start_date': report.start_date.isoformat(),
            'end_date': report.end_date.isoformat(),
            'total_transactions': report.total_transactions,
            'total_amount': float(report.total_amount)
        }
    }), 201

@reports_bp.route('/sales', methods=['GET'])
@jwt_required()
def get_sales_reports():
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 20, type=int)
    report_type = request.args.get('report_type')
    
    query = SalesReport.query
    
    if report_type:
        query = query.filter_by(report_type=report_type)
    
    query = query.order_by(SalesReport.created_at.desc())
    pagination = query.paginate(page=page, per_page=per_page, error_out=False)
    
    return jsonify({
        'total': pagination.total,
        'pages': pagination.pages,
        'current_page': page,
        'reports': [{
            'id': report.id,
            'report_type': report.report_type,
            'start_date': report.start_date.isoformat() if report.start_date else None,
            'end_date': report.end_date.isoformat() if report.end_date else None,
            'total_transactions': report.total_transactions,
            'total_amount': float(report.total_amount) if report.total_amount else 0,
            'insurance_amount': float(report.insurance_amount) if report.insurance_amount else 0,
            'is_generated': report.is_generated,
            'created_at': report.created_at.isoformat() if report.created_at else None
        } for report in pagination.items]
    }), 200

@reports_bp.route('/inventory/summary', methods=['GET'])
@jwt_required()
def get_inventory_summary():
    total_items = Inventory.query.filter_by(is_active=True).count()
    
    total_quantity = db.session.query(
        func.sum(Inventory.quantity)
    ).filter_by(is_active=True).scalar() or 0
    
    total_value = db.session.query(
        func.sum(Inventory.total_cost)
    ).filter_by(is_active=True).scalar() or 0
    
    low_stock_count = Inventory.query.filter(
        Inventory.is_active == True,
        Inventory.quantity <= Inventory.min_stock
    ).count()
    
    today = date.today()
    near_expiry_date = today + timedelta(days=90)
    
    near_expired_count = Inventory.query.filter(
        Inventory.is_active == True,
        Inventory.expiry_date <= near_expiry_date,
        Inventory.expiry_date >= today
    ).count()
    
    expired_count = Inventory.query.filter(
        Inventory.is_active == True,
        Inventory.expiry_date < today
    ).count()
    
    return jsonify({
        'total_items': total_items,
        'total_quantity': float(total_quantity),
        'total_value': float(total_value),
        'low_stock_items': low_stock_count,
        'near_expired_items': near_expired_count,
        'expired_items': expired_count,
        'report_date': today.isoformat()
    }), 200

@reports_bp.route('/dashboard', methods=['GET'])
@jwt_required()
def get_dashboard_data():
    today = date.today()
    start_datetime = datetime.combine(today, datetime.min.time())
    end_datetime = datetime.combine(today + timedelta(days=1), datetime.min.time())
    
    today_settlements = MedicalInsuranceSettlement.query.filter(
        MedicalInsuranceSettlement.settlement_date >= start_datetime,
        MedicalInsuranceSettlement.settlement_date < end_datetime,
        MedicalInsuranceSettlement.status == 'completed'
    ).all()
    
    today_transactions = len(today_settlements)
    today_amount = sum(float(s.total_amount) for s in today_settlements)
    today_insurance = sum(float(s.insurance_payment) for s in today_settlements)
    
    yesterday = today - timedelta(days=1)
    start_yesterday = datetime.combine(yesterday, datetime.min.time())
    end_yesterday = datetime.combine(today, datetime.min.time())
    
    yesterday_settlements = MedicalInsuranceSettlement.query.filter(
        MedicalInsuranceSettlement.settlement_date >= start_yesterday,
        MedicalInsuranceSettlement.settlement_date < end_yesterday,
        MedicalInsuranceSettlement.status == 'completed'
    ).all()
    
    yesterday_amount = sum(float(s.total_amount) for s in yesterday_settlements)
    
    week_start = today - timedelta(days=today.weekday())
    week_start_datetime = datetime.combine(week_start, datetime.min.time())
    
    week_settlements = MedicalInsuranceSettlement.query.filter(
        MedicalInsuranceSettlement.settlement_date >= week_start_datetime,
        MedicalInsuranceSettlement.status == 'completed'
    ).all()
    
    week_amount = sum(float(s.total_amount) for s in week_settlements)
    
    month_start = today.replace(day=1)
    month_start_datetime = datetime.combine(month_start, datetime.min.time())
    
    month_settlements = MedicalInsuranceSettlement.query.filter(
        MedicalInsuranceSettlement.settlement_date >= month_start_datetime,
        MedicalInsuranceSettlement.status == 'completed'
    ).all()
    
    month_amount = sum(float(s.total_amount) for s in month_settlements)
    
    pending_prescriptions = Prescription.query.filter_by(status='pending').count()
    
    low_stock_count = Inventory.query.filter(
        Inventory.is_active == True,
        Inventory.quantity <= Inventory.min_stock
    ).count()
    
    return jsonify({
        'today': {
            'date': today.isoformat(),
            'transactions': today_transactions,
            'amount': today_amount,
            'insurance': today_insurance
        },
        'comparison': {
            'yesterday_amount': yesterday_amount,
            'week_amount': week_amount,
            'month_amount': month_amount
        },
        'pending': {
            'pending_prescriptions': pending_prescriptions,
            'low_stock_items': low_stock_count
        }
    }), 200
