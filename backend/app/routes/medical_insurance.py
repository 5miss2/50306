from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from app import db
from app.models import (
    MedicalInsuranceCard, MedicalInsuranceSettlement, MedicalInsuranceSettlementItem,
    Prescription, PrescriptionItem, Drug, Inventory, InventoryRecord, User
)
from app.routes.auth import permission_required
from datetime import datetime
import uuid
import json

medical_insurance_bp = Blueprint('medical_insurance', __name__)

def generate_settlement_number():
    date_str = datetime.now().strftime('%Y%m%d')
    uuid_str = uuid.uuid4().hex[:8].upper()
    return f'YB{date_str}{uuid_str}'

def verify_insurance_card(card_number, holder_name=None):
    card = MedicalInsuranceCard.query.filter_by(card_number=card_number).first()
    
    if not card:
        return {
            'valid': False,
            'message': '医保卡不存在',
            'card': None
        }
    
    if not card.is_valid:
        return {
            'valid': False,
            'message': '医保卡已失效',
            'card': card
        }
    
    if card.valid_to and card.valid_to < datetime.now().date():
        return {
            'valid': False,
            'message': '医保卡已过期',
            'card': card
        }
    
    if holder_name and card.holder_name != holder_name:
        return {
            'valid': False,
            'message': '持卡人姓名不匹配',
            'card': card
        }
    
    card.last_verification_time = datetime.now()
    card.verification_status = 'valid'
    db.session.commit()
    
    return {
        'valid': True,
        'message': '验证通过',
        'card': {
            'id': card.id,
            'card_number': card.card_number,
            'holder_name': card.holder_name,
            'insurance_type': card.insurance_type,
            'insurance_area': card.insurance_area,
            'balance': float(card.balance) if card.balance else 0,
            'annual_limit': float(card.annual_limit) if card.annual_limit else 0,
            'used_amount': float(card.used_amount) if card.used_amount else 0
        }
    }

def calculate_insurance_split(items, insurance_card):
    total_amount = 0
    insurance_payment = 0
    personal_payment = 0
    account_payment = 0
    
    split_details = []
    
    for item in items:
        drug = Drug.query.get(item.get('drug_id'))
        if not drug:
            continue
        
        quantity = item.get('quantity', 1)
        unit_price = item.get('unit_price', drug.unit_price)
        total_item = quantity * float(unit_price)
        
        item_detail = {
            'drug_id': drug.id,
            'drug_name': drug.generic_name,
            'quantity': quantity,
            'unit_price': float(unit_price),
            'total_amount': total_item,
            'is_medical_insurance': False,
            'insurance_ratio': 0,
            'insurance_payment': 0,
            'personal_payment': total_item
        }
        
        if drug.is_medical_insurance:
            ratio = drug.medical_insurance_ratio or 0.7
            insurance_amount = total_item * ratio
            personal_amount = total_item - insurance_amount
            
            item_detail['is_medical_insurance'] = True
            item_detail['insurance_ratio'] = ratio
            item_detail['insurance_payment'] = insurance_amount
            item_detail['personal_payment'] = personal_amount
            
            insurance_payment += insurance_amount
            personal_payment += personal_amount
        else:
            personal_payment += total_item
        
        total_amount += total_item
        split_details.append(item_detail)
    
    return {
        'total_amount': total_amount,
        'insurance_payment': insurance_payment,
        'personal_payment': personal_payment,
        'account_payment': account_payment,
        'split_details': split_details
    }

def deduct_inventory(items, operator_id, reference_id, reference_number):
    operator = User.query.get(operator_id)
    operator_name = operator.real_name if operator else None
    
    for item in items:
        drug_id = item.get('drug_id')
        quantity = item.get('quantity', 1)
        
        inventories = Inventory.query.filter_by(
            drug_id=drug_id,
            is_active=True
        ).order_by(Inventory.expiry_date.asc()).all()
        
        remaining_quantity = quantity
        
        for inventory in inventories:
            if remaining_quantity <= 0:
                break
            
            if inventory.quantity >= remaining_quantity:
                before_quantity = inventory.quantity
                inventory.quantity -= remaining_quantity
                after_quantity = inventory.quantity
                
                record = InventoryRecord(
                    inventory_id=inventory.id,
                    drug_id=drug_id,
                    record_type='out',
                    reference_type='settlement',
                    reference_id=reference_id,
                    reference_number=reference_number,
                    batch_number=inventory.batch_number,
                    warehouse=inventory.warehouse,
                    before_quantity=before_quantity,
                    change_quantity=remaining_quantity,
                    after_quantity=after_quantity,
                    unit_cost=inventory.unit_cost,
                    total_cost=inventory.unit_cost * remaining_quantity if inventory.unit_cost else None,
                    operator_id=operator_id,
                    operator_name=operator_name,
                    remark=f'医保结算出库：{reference_number}'
                )
                db.session.add(record)
                
                remaining_quantity = 0
            else:
                before_quantity = inventory.quantity
                change_quantity = inventory.quantity
                inventory.quantity = 0
                after_quantity = 0
                
                record = InventoryRecord(
                    inventory_id=inventory.id,
                    drug_id=drug_id,
                    record_type='out',
                    reference_type='settlement',
                    reference_id=reference_id,
                    reference_number=reference_number,
                    batch_number=inventory.batch_number,
                    warehouse=inventory.warehouse,
                    before_quantity=before_quantity,
                    change_quantity=change_quantity,
                    after_quantity=after_quantity,
                    unit_cost=inventory.unit_cost,
                    total_cost=inventory.unit_cost * change_quantity if inventory.unit_cost else None,
                    operator_id=operator_id,
                    operator_name=operator_name,
                    remark=f'医保结算出库：{reference_number}'
                )
                db.session.add(record)
                
                remaining_quantity -= change_quantity
        
        if remaining_quantity > 0:
            return False, f'药品ID {drug_id} 库存不足'
    
    return True, None

@medical_insurance_bp.route('/cards/verify', methods=['POST'])
@jwt_required()
@permission_required('insurance_verify')
def verify_card():
    data = request.get_json()
    
    if not data or not data.get('card_number'):
        return jsonify({'error': '医保卡卡号不能为空'}), 400
    
    result = verify_insurance_card(
        data.get('card_number'),
        data.get('holder_name')
    )
    
    return jsonify(result), 200

@medical_insurance_bp.route('/cards', methods=['GET'])
@jwt_required()
def get_cards():
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 20, type=int)
    keyword = request.args.get('keyword', '')
    is_valid = request.args.get('is_valid')
    
    query = MedicalInsuranceCard.query
    
    if keyword:
        query = query.filter(
            db.or_(
                MedicalInsuranceCard.card_number.contains(keyword),
                MedicalInsuranceCard.holder_name.contains(keyword)
            )
        )
    
    if is_valid is not None:
        query = query.filter_by(is_valid=is_valid.lower() == 'true')
    
    pagination = query.paginate(page=page, per_page=per_page, error_out=False)
    
    return jsonify({
        'total': pagination.total,
        'pages': pagination.pages,
        'current_page': page,
        'cards': [{
            'id': card.id,
            'card_number': card.card_number,
            'holder_name': card.holder_name,
            'id_card': card.id_card,
            'phone': card.phone,
            'insurance_type': card.insurance_type,
            'insurance_area': card.insurance_area,
            'balance': float(card.balance) if card.balance else 0,
            'is_valid': card.is_valid,
            'valid_from': card.valid_from.isoformat() if card.valid_from else None,
            'valid_to': card.valid_to.isoformat() if card.valid_to else None,
            'last_verification_time': card.last_verification_time.isoformat() if card.last_verification_time else None,
            'created_at': card.created_at.isoformat() if card.created_at else None
        } for card in pagination.items]
    }), 200

@medical_insurance_bp.route('/cards', methods=['POST'])
@jwt_required()
@permission_required('insurance_manage')
def create_card():
    data = request.get_json()
    
    if not data or not data.get('card_number') or not data.get('holder_name') or not data.get('insurance_type'):
        return jsonify({'error': '医保卡信息不完整'}), 400
    
    if MedicalInsuranceCard.query.filter_by(card_number=data.get('card_number')).first():
        return jsonify({'error': '医保卡卡号已存在'}), 400
    
    valid_from = None
    if data.get('valid_from'):
        try:
            valid_from = datetime.strptime(data.get('valid_from'), '%Y-%m-%d').date()
        except:
            pass
    
    valid_to = None
    if data.get('valid_to'):
        try:
            valid_to = datetime.strptime(data.get('valid_to'), '%Y-%m-%d').date()
        except:
            pass
    
    card = MedicalInsuranceCard(
        card_number=data.get('card_number'),
        holder_name=data.get('holder_name'),
        id_card=data.get('id_card'),
        phone=data.get('phone'),
        insurance_type=data.get('insurance_type'),
        insurance_area=data.get('insurance_area'),
        insurance_company=data.get('insurance_company'),
        balance=data.get('balance', 0),
        annual_limit=data.get('annual_limit', 0),
        used_amount=data.get('used_amount', 0),
        is_valid=data.get('is_valid', True),
        valid_from=valid_from,
        valid_to=valid_to
    )
    
    db.session.add(card)
    db.session.commit()
    
    return jsonify({
        'message': '创建成功',
        'card': {
            'id': card.id,
            'card_number': card.card_number,
            'holder_name': card.holder_name
        }
    }), 201

@medical_insurance_bp.route('/settlements/calculate', methods=['POST'])
@jwt_required()
@permission_required('insurance_settle')
def calculate_settlement():
    data = request.get_json()
    
    if not data or not data.get('card_number') or not data.get('items'):
        return jsonify({'error': '结算信息不完整'}), 400
    
    verify_result = verify_insurance_card(data.get('card_number'))
    if not verify_result['valid']:
        return jsonify(verify_result), 400
    
    split_result = calculate_insurance_split(data.get('items'), verify_result['card'])
    
    return jsonify({
        'card_info': verify_result['card'],
        'split_result': split_result
    }), 200

@medical_insurance_bp.route('/settlements', methods=['POST'])
@jwt_required()
@permission_required('insurance_settle')
def create_settlement():
    data = request.get_json()
    user_id = get_jwt_identity()
    user = User.query.get(user_id)
    
    if not data or not data.get('card_number') or not data.get('items'):
        return jsonify({'error': '结算信息不完整'}), 400
    
    verify_result = verify_insurance_card(data.get('card_number'))
    if not verify_result['valid']:
        return jsonify(verify_result), 400
    
    card = verify_result['card']
    
    prescription_id = data.get('prescription_id')
    prescription = None
    if prescription_id:
        prescription = Prescription.query.get(prescription_id)
        if prescription:
            if prescription.status != 'approved':
                return jsonify({'error': '处方未审核通过'}), 400
            if prescription.settlement_id:
                return jsonify({'error': '处方已结算'}), 400
    
    split_result = calculate_insurance_split(data.get('items'), card)
    
    settlement_number = generate_settlement_number()
    
    settlement = MedicalInsuranceSettlement(
        settlement_number=settlement_number,
        settlement_date=datetime.now(),
        insurance_card_id=card['id'],
        card_number=card['card_number'],
        holder_name=card['holder_name'],
        insurance_type=card['insurance_type'],
        prescription_id=prescription_id,
        total_amount=split_result['total_amount'],
        insurance_payment=split_result['insurance_payment'],
        personal_payment=split_result['personal_payment'],
        account_payment=split_result['account_payment'],
        discount_amount=data.get('discount_amount', 0),
        actual_payment=split_result['total_amount'] - data.get('discount_amount', 0),
        payment_method=data.get('payment_method'),
        payment_status='completed',
        payment_time=datetime.now(),
        split_details=json.dumps(split_result['split_details'], ensure_ascii=False),
        operator_id=user_id,
        operator_name=user.real_name if user else None,
        status='completed',
        remark=data.get('remark')
    )
    
    db.session.add(settlement)
    db.session.flush()
    
    deduct_success, deduct_error = deduct_inventory(
        data.get('items'),
        user_id,
        settlement.id,
        settlement_number
    )
    
    if not deduct_success:
        db.session.rollback()
        return jsonify({'error': deduct_error}), 400
    
    for detail in split_result['split_details']:
        item = MedicalInsuranceSettlementItem(
            settlement_id=settlement.id,
            drug_id=detail.get('drug_id'),
            drug_name=detail.get('drug_name'),
            quantity=detail.get('quantity'),
            unit_price=detail.get('unit_price'),
            total_amount=detail.get('total_amount'),
            is_medical_insurance=detail.get('is_medical_insurance'),
            insurance_ratio=detail.get('insurance_ratio'),
            insurance_payment=detail.get('insurance_payment'),
            personal_payment=detail.get('personal_payment')
        )
        db.session.add(item)
    
    if prescription:
        prescription.settlement_id = settlement.id
        prescription.status = 'settled'
    
    db.session.commit()
    
    return jsonify({
        'message': '结算成功',
        'settlement': {
            'id': settlement.id,
            'settlement_number': settlement.settlement_number,
            'total_amount': float(settlement.total_amount),
            'insurance_payment': float(settlement.insurance_payment),
            'personal_payment': float(settlement.personal_payment),
            'actual_payment': float(settlement.actual_payment)
        }
    }), 201

@medical_insurance_bp.route('/settlements', methods=['GET'])
@jwt_required()
def get_settlements():
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 20, type=int)
    keyword = request.args.get('keyword', '')
    start_date = request.args.get('start_date')
    end_date = request.args.get('end_date')
    is_reconciled = request.args.get('is_reconciled')
    
    query = MedicalInsuranceSettlement.query
    
    if keyword:
        query = query.filter(
            db.or_(
                MedicalInsuranceSettlement.settlement_number.contains(keyword),
                MedicalInsuranceSettlement.card_number.contains(keyword),
                MedicalInsuranceSettlement.holder_name.contains(keyword)
            )
        )
    
    if start_date:
        query = query.filter(MedicalInsuranceSettlement.settlement_date >= datetime.strptime(start_date, '%Y-%m-%d'))
    
    if end_date:
        query = query.filter(MedicalInsuranceSettlement.settlement_date <= datetime.strptime(end_date, '%Y-%m-%d'))
    
    if is_reconciled is not None:
        query = query.filter_by(is_reconciled=is_reconciled.lower() == 'true')
    
    query = query.order_by(MedicalInsuranceSettlement.settlement_date.desc())
    pagination = query.paginate(page=page, per_page=per_page, error_out=False)
    
    return jsonify({
        'total': pagination.total,
        'pages': pagination.pages,
        'current_page': page,
        'settlements': [{
            'id': settlement.id,
            'settlement_number': settlement.settlement_number,
            'settlement_date': settlement.settlement_date.isoformat() if settlement.settlement_date else None,
            'card_number': settlement.card_number,
            'holder_name': settlement.holder_name,
            'insurance_type': settlement.insurance_type,
            'prescription_id': settlement.prescription_id,
            'total_amount': float(settlement.total_amount) if settlement.total_amount else 0,
            'insurance_payment': float(settlement.insurance_payment) if settlement.insurance_payment else 0,
            'personal_payment': float(settlement.personal_payment) if settlement.personal_payment else 0,
            'actual_payment': float(settlement.actual_payment) if settlement.actual_payment else 0,
            'payment_method': settlement.payment_method,
            'payment_status': settlement.payment_status,
            'operator_name': settlement.operator_name,
            'status': settlement.status,
            'is_reconciled': settlement.is_reconciled,
            'created_at': settlement.created_at.isoformat() if settlement.created_at else None
        } for settlement in pagination.items]
    }), 200

@medical_insurance_bp.route('/settlements/<int:settlement_id>', methods=['GET'])
@jwt_required()
def get_settlement(settlement_id):
    settlement = MedicalInsuranceSettlement.query.get(settlement_id)
    
    if not settlement:
        return jsonify({'error': '结算记录不存在'}), 404
    
    items = [{
        'id': item.id,
        'drug_id': item.drug_id,
        'drug_name': item.drug_name,
        'quantity': float(item.quantity) if item.quantity else 0,
        'unit_price': float(item.unit_price) if item.unit_price else 0,
        'total_amount': float(item.total_amount) if item.total_amount else 0,
        'is_medical_insurance': item.is_medical_insurance,
        'insurance_ratio': item.insurance_ratio,
        'insurance_payment': float(item.insurance_payment) if item.insurance_payment else 0,
        'personal_payment': float(item.personal_payment) if item.personal_payment else 0
    } for item in settlement.items]
    
    return jsonify({
        'id': settlement.id,
        'settlement_number': settlement.settlement_number,
        'settlement_date': settlement.settlement_date.isoformat() if settlement.settlement_date else None,
        'card_number': settlement.card_number,
        'holder_name': settlement.holder_name,
        'insurance_type': settlement.insurance_type,
        'prescription_id': settlement.prescription_id,
        'total_amount': float(settlement.total_amount) if settlement.total_amount else 0,
        'insurance_payment': float(settlement.insurance_payment) if settlement.insurance_payment else 0,
        'personal_payment': float(settlement.personal_payment) if settlement.personal_payment else 0,
        'account_payment': float(settlement.account_payment) if settlement.account_payment else 0,
        'discount_amount': float(settlement.discount_amount) if settlement.discount_amount else 0,
        'actual_payment': float(settlement.actual_payment) if settlement.actual_payment else 0,
        'payment_method': settlement.payment_method,
        'payment_status': settlement.payment_status,
        'payment_time': settlement.payment_time.isoformat() if settlement.payment_time else None,
        'operator_name': settlement.operator_name,
        'status': settlement.status,
        'is_reconciled': settlement.is_reconciled,
        'remark': settlement.remark,
        'items': items,
        'created_at': settlement.created_at.isoformat() if settlement.created_at else None
    }), 200
