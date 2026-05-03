from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from app import db
from app.models import (
    AccountingReconciliation, AccountingReconciliationItem, AccountingAdjustment,
    MedicalInsuranceSettlement, User
)
from app.routes.auth import permission_required
from datetime import datetime, date
import uuid

accounting_bp = Blueprint('accounting', __name__)

def generate_reconciliation_number():
    date_str = datetime.now().strftime('%Y%m%d')
    uuid_str = uuid.uuid4().hex[:6].upper()
    return f'RC{date_str}{uuid_str}'

def generate_adjustment_number():
    date_str = datetime.now().strftime('%Y%m%d')
    uuid_str = uuid.uuid4().hex[:6].upper()
    return f'ADJ{date_str}{uuid_str}'

@accounting_bp.route('/reconciliations', methods=['GET'])
@jwt_required()
def get_reconciliations():
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 20, type=int)
    status = request.args.get('status')
    start_date = request.args.get('start_date')
    end_date = request.args.get('end_date')
    
    query = AccountingReconciliation.query
    
    if status:
        query = query.filter_by(status=status)
    
    if start_date:
        query = query.filter(AccountingReconciliation.reconciliation_date >= datetime.strptime(start_date, '%Y-%m-%d').date())
    
    if end_date:
        query = query.filter(AccountingReconciliation.reconciliation_date <= datetime.strptime(end_date, '%Y-%m-%d').date())
    
    query = query.order_by(AccountingReconciliation.reconciliation_date.desc())
    pagination = query.paginate(page=page, per_page=per_page, error_out=False)
    
    return jsonify({
        'total': pagination.total,
        'pages': pagination.pages,
        'current_page': page,
        'reconciliations': [{
            'id': recon.id,
            'reconciliation_number': recon.reconciliation_number,
            'reconciliation_date': recon.reconciliation_date.isoformat() if recon.reconciliation_date else None,
            'period_start': recon.period_start.isoformat() if recon.period_start else None,
            'period_end': recon.period_end.isoformat() if recon.period_end else None,
            'insurance_type': recon.insurance_type,
            'system_transactions': recon.system_transactions,
            'system_amount': float(recon.system_amount) if recon.system_amount else 0,
            'center_transactions': recon.center_transactions,
            'center_amount': float(recon.center_amount) if recon.center_amount else 0,
            'difference_transactions': recon.difference_transactions,
            'difference_amount': float(recon.difference_amount) if recon.difference_amount else 0,
            'status': recon.status,
            'operator_name': recon.operator_name,
            'created_at': recon.created_at.isoformat() if recon.created_at else None
        } for recon in pagination.items]
    }), 200

@accounting_bp.route('/reconciliations/<int:reconciliation_id>', methods=['GET'])
@jwt_required()
def get_reconciliation_detail(reconciliation_id):
    recon = AccountingReconciliation.query.get(reconciliation_id)
    
    if not recon:
        return jsonify({'error': '对账记录不存在'}), 404
    
    items = [{
        'id': item.id,
        'settlement_id': item.settlement_id,
        'settlement_number': item.settlement_number,
        'settlement_date': item.settlement_date.isoformat() if item.settlement_date else None,
        'card_number': item.card_number,
        'holder_name': item.holder_name,
        'system_amount': float(item.system_amount) if item.system_amount else 0,
        'system_insurance_payment': float(item.system_insurance_payment) if item.system_insurance_payment else 0,
        'system_personal_payment': float(item.system_personal_payment) if item.system_personal_payment else 0,
        'center_amount': float(item.center_amount) if item.center_amount else 0,
        'center_insurance_payment': float(item.center_insurance_payment) if item.center_insurance_payment else 0,
        'center_personal_payment': float(item.center_personal_payment) if item.center_personal_payment else 0,
        'difference_amount': float(item.difference_amount) if item.difference_amount else 0,
        'difference_insurance_payment': float(item.difference_insurance_payment) if item.difference_insurance_payment else 0,
        'difference_personal_payment': float(item.difference_personal_payment) if item.difference_personal_payment else 0,
        'status': item.status,
        'handle_status': item.handle_status,
        'handle_remark': item.handle_remark
    } for item in recon.items]
    
    return jsonify({
        'id': recon.id,
        'reconciliation_number': recon.reconciliation_number,
        'reconciliation_date': recon.reconciliation_date.isoformat() if recon.reconciliation_date else None,
        'period_start': recon.period_start.isoformat() if recon.period_start else None,
        'period_end': recon.period_end.isoformat() if recon.period_end else None,
        'insurance_type': recon.insurance_type,
        'insurance_company': recon.insurance_company,
        'system_transactions': recon.system_transactions,
        'system_amount': float(recon.system_amount) if recon.system_amount else 0,
        'system_insurance_payment': float(recon.system_insurance_payment) if recon.system_insurance_payment else 0,
        'system_personal_payment': float(recon.system_personal_payment) if recon.system_personal_payment else 0,
        'center_transactions': recon.center_transactions,
        'center_amount': float(recon.center_amount) if recon.center_amount else 0,
        'center_insurance_payment': float(recon.center_insurance_payment) if recon.center_insurance_payment else 0,
        'center_personal_payment': float(recon.center_personal_payment) if recon.center_personal_payment else 0,
        'difference_transactions': recon.difference_transactions,
        'difference_amount': float(recon.difference_amount) if recon.difference_amount else 0,
        'difference_insurance_payment': float(recon.difference_insurance_payment) if recon.difference_insurance_payment else 0,
        'difference_personal_payment': float(recon.difference_personal_payment) if recon.difference_personal_payment else 0,
        'status': recon.status,
        'operator_name': recon.operator_name,
        'reviewed_by': recon.reviewed_by,
        'reviewed_at': recon.reviewed_at.isoformat() if recon.reviewed_at else None,
        'remark': recon.remark,
        'items': items,
        'created_at': recon.created_at.isoformat() if recon.created_at else None
    }), 200

@accounting_bp.route('/reconciliations/create', methods=['POST'])
@jwt_required()
@permission_required('accounting_manage')
def create_reconciliation():
    data = request.get_json()
    user_id = get_jwt_identity()
    user = User.query.get(user_id)
    
    if not data or not data.get('period_start') or not data.get('period_end'):
        return jsonify({'error': '对账周期不能为空'}), 400
    
    try:
        period_start = datetime.strptime(data.get('period_start'), '%Y-%m-%d').date()
        period_end = datetime.strptime(data.get('period_end'), '%Y-%m-%d').date()
    except:
        return jsonify({'error': '日期格式错误'}), 400
    
    start_datetime = datetime.combine(period_start, datetime.min.time())
    end_datetime = datetime.combine(period_end + datetime.timedelta(days=1), datetime.min.time())
    
    settlements = MedicalInsuranceSettlement.query.filter(
        MedicalInsuranceSettlement.settlement_date >= start_datetime,
        MedicalInsuranceSettlement.settlement_date < end_datetime,
        MedicalInsuranceSettlement.is_reconciled == False,
        MedicalInsuranceSettlement.status == 'completed'
    ).all()
    
    if not settlements:
        return jsonify({'error': '该周期内没有未对账的结算记录'}), 400
    
    system_transactions = len(settlements)
    system_amount = sum(float(s.total_amount) for s in settlements)
    system_insurance_payment = sum(float(s.insurance_payment) for s in settlements)
    system_personal_payment = sum(float(s.personal_payment) for s in settlements)
    
    reconciliation_number = generate_reconciliation_number()
    
    recon = AccountingReconciliation(
        reconciliation_number=reconciliation_number,
        reconciliation_date=date.today(),
        period_start=period_start,
        period_end=period_end,
        insurance_type=data.get('insurance_type'),
        insurance_company=data.get('insurance_company'),
        system_transactions=system_transactions,
        system_amount=system_amount,
        system_insurance_payment=system_insurance_payment,
        system_personal_payment=system_personal_payment,
        center_transactions=system_transactions,
        center_amount=system_amount,
        center_insurance_payment=system_insurance_payment,
        center_personal_payment=system_personal_payment,
        difference_transactions=0,
        difference_amount=0,
        status='draft',
        operator_id=user_id,
        operator_name=user.real_name if user else None,
        remark=data.get('remark')
    )
    
    db.session.add(recon)
    db.session.flush()
    
    for settlement in settlements:
        item = AccountingReconciliationItem(
            reconciliation_id=recon.id,
            settlement_id=settlement.id,
            settlement_number=settlement.settlement_number,
            settlement_date=settlement.settlement_date,
            card_number=settlement.card_number,
            holder_name=settlement.holder_name,
            system_amount=settlement.total_amount,
            system_insurance_payment=settlement.insurance_payment,
            system_personal_payment=settlement.personal_payment,
            center_amount=settlement.total_amount,
            center_insurance_payment=settlement.insurance_payment,
            center_personal_payment=settlement.personal_payment,
            difference_amount=0,
            difference_insurance_payment=0,
            difference_personal_payment=0,
            status='matched',
            handle_status='pending'
        )
        db.session.add(item)
        
        settlement.is_reconciled = True
        settlement.reconciliation_id = recon.id
    
    db.session.commit()
    
    return jsonify({
        'message': '对账创建成功',
        'reconciliation': {
            'id': recon.id,
            'reconciliation_number': recon.reconciliation_number,
            'system_transactions': recon.system_transactions,
            'system_amount': float(recon.system_amount)
        }
    }), 201

@accounting_bp.route('/reconciliations/<int:reconciliation_id>/import-center', methods=['POST'])
@jwt_required()
@permission_required('accounting_manage')
def import_center_data(reconciliation_id):
    recon = AccountingReconciliation.query.get(reconciliation_id)
    
    if not recon:
        return jsonify({'error': '对账记录不存在'}), 404
    
    if recon.status != 'draft':
        return jsonify({'error': '对账状态不正确，无法导入中心数据'}), 400
    
    data = request.get_json()
    
    if not data or not data.get('items'):
        return jsonify({'error': '中心数据不能为空'}), 400
    
    center_items = data.get('items')
    
    matched_count = 0
    unmatched_count = 0
    
    for center_item in center_items:
        settlement_number = center_item.get('settlement_number')
        
        item = AccountingReconciliationItem.query.filter_by(
            reconciliation_id=recon.id,
            settlement_number=settlement_number
        ).first()
        
        if item:
            center_amount = center_item.get('amount', 0)
            center_insurance = center_item.get('insurance_payment', 0)
            center_personal = center_item.get('personal_payment', 0)
            
            item.center_amount = center_amount
            item.center_insurance_payment = center_insurance
            item.center_personal_payment = center_personal
            
            system_amount = float(item.system_amount) if item.system_amount else 0
            system_insurance = float(item.system_insurance_payment) if item.system_insurance_payment else 0
            system_personal = float(item.system_personal_payment) if item.system_personal_payment else 0
            
            diff_amount = system_amount - float(center_amount)
            diff_insurance = system_insurance - float(center_insurance)
            diff_personal = system_personal - float(center_personal)
            
            item.difference_amount = diff_amount
            item.difference_insurance_payment = diff_insurance
            item.difference_personal_payment = diff_personal
            
            if abs(diff_amount) < 0.01:
                item.status = 'matched'
            else:
                item.status = 'unmatched'
                unmatched_count += 1
            
            matched_count += 1
        else:
            new_item = AccountingReconciliationItem(
                reconciliation_id=recon.id,
                settlement_number=center_item.get('settlement_number'),
                card_number=center_item.get('card_number'),
                holder_name=center_item.get('holder_name'),
                center_amount=center_item.get('amount', 0),
                center_insurance_payment=center_item.get('insurance_payment', 0),
                center_personal_payment=center_item.get('personal_payment', 0),
                system_amount=0,
                system_insurance_payment=0,
                system_personal_payment=0,
                difference_amount=-float(center_item.get('amount', 0)),
                difference_insurance_payment=-float(center_item.get('insurance_payment', 0)),
                difference_personal_payment=-float(center_item.get('personal_payment', 0)),
                status='missing_in_system',
                handle_status='pending'
            )
            db.session.add(new_item)
            unmatched_count += 1
    
    all_items = AccountingReconciliationItem.query.filter_by(reconciliation_id=recon.id).all()
    
    recon.center_transactions = sum(1 for i in all_items if i.center_amount and i.center_amount > 0)
    recon.center_amount = sum(float(i.center_amount) for i in all_items if i.center_amount)
    recon.center_insurance_payment = sum(float(i.center_insurance_payment) for i in all_items if i.center_insurance_payment)
    recon.center_personal_payment = sum(float(i.center_personal_payment) for i in all_items if i.center_personal_payment)
    
    recon.difference_transactions = sum(1 for i in all_items if i.status != 'matched')
    recon.difference_amount = sum(float(i.difference_amount) for i in all_items if i.difference_amount)
    recon.difference_insurance_payment = sum(float(i.difference_insurance_payment) for i in all_items if i.difference_insurance_payment)
    recon.difference_personal_payment = sum(float(i.difference_personal_payment) for i in all_items if i.difference_personal_payment)
    
    db.session.commit()
    
    return jsonify({
        'message': '中心数据导入成功',
        'matched_count': matched_count,
        'unmatched_count': unmatched_count,
        'reconciliation': {
            'id': recon.id,
            'difference_transactions': recon.difference_transactions,
            'difference_amount': float(recon.difference_amount)
        }
    }), 200

@accounting_bp.route('/reconciliations/<int:reconciliation_id>/confirm', methods=['POST'])
@jwt_required()
@permission_required('accounting_manage')
def confirm_reconciliation(reconciliation_id):
    recon = AccountingReconciliation.query.get(reconciliation_id)
    user_id = get_jwt_identity()
    user = User.query.get(user_id)
    
    if not recon:
        return jsonify({'error': '对账记录不存在'}), 404
    
    if recon.status != 'draft':
        return jsonify({'error': '对账状态不正确'}), 400
    
    recon.status = 'confirmed'
    recon.reviewed_by = user_id
    recon.reviewed_at = datetime.now()
    
    db.session.commit()
    
    return jsonify({
        'message': '对账确认成功',
        'status': recon.status
    }), 200

@accounting_bp.route('/adjustments', methods=['GET'])
@jwt_required()
def get_adjustments():
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 20, type=int)
    status = request.args.get('status')
    
    query = AccountingAdjustment.query
    
    if status:
        query = query.filter_by(status=status)
    
    query = query.order_by(AccountingAdjustment.adjustment_date.desc())
    pagination = query.paginate(page=page, per_page=per_page, error_out=False)
    
    return jsonify({
        'total': pagination.total,
        'pages': pagination.pages,
        'current_page': page,
        'adjustments': [{
            'id': adj.id,
            'adjustment_number': adj.adjustment_number,
            'adjustment_date': adj.adjustment_date.isoformat() if adj.adjustment_date else None,
            'adjustment_type': adj.adjustment_type,
            'before_amount': float(adj.before_amount) if adj.before_amount else 0,
            'adjust_amount': float(adj.adjust_amount) if adj.adjust_amount else 0,
            'after_amount': float(adj.after_amount) if adj.after_amount else 0,
            'status': adj.status,
            'operator_name': adj.operator_name,
            'created_at': adj.created_at.isoformat() if adj.created_at else None
        } for adj in pagination.items]
    }), 200
