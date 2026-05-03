from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from app import db
from app.models import Prescription, PrescriptionItem, Drug, User
from app.routes.auth import permission_required
from datetime import datetime, timedelta
import uuid

prescriptions_bp = Blueprint('prescriptions', __name__)

def generate_prescription_number():
    date_str = datetime.now().strftime('%Y%m%d')
    uuid_str = uuid.uuid4().hex[:6].upper()
    return f'RX{date_str}{uuid_str}'

@prescriptions_bp.route('', methods=['GET'])
@jwt_required()
def get_prescriptions():
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 20, type=int)
    keyword = request.args.get('keyword', '')
    status = request.args.get('status')
    start_date = request.args.get('start_date')
    end_date = request.args.get('end_date')
    
    query = Prescription.query
    
    if keyword:
        query = query.filter(
            db.or_(
                Prescription.prescription_number.contains(keyword),
                Prescription.patient_name.contains(keyword),
                Prescription.medical_insurance_card.contains(keyword)
            )
        )
    
    if status:
        query = query.filter_by(status=status)
    
    if start_date:
        query = query.filter(Prescription.prescription_date >= datetime.strptime(start_date, '%Y-%m-%d'))
    
    if end_date:
        query = query.filter(Prescription.prescription_date <= datetime.strptime(end_date, '%Y-%m-%d'))
    
    query = query.order_by(Prescription.created_at.desc())
    pagination = query.paginate(page=page, per_page=per_page, error_out=False)
    
    return jsonify({
        'total': pagination.total,
        'pages': pagination.pages,
        'current_page': page,
        'prescriptions': [{
            'id': prescription.id,
            'prescription_number': prescription.prescription_number,
            'patient_name': prescription.patient_name,
            'patient_id_card': prescription.patient_id_card,
            'medical_insurance_card': prescription.medical_insurance_card,
            'medical_insurance_type': prescription.medical_insurance_type,
            'diagnosis': prescription.diagnosis,
            'doctor_name': prescription.doctor_name,
            'hospital_name': prescription.hospital_name,
            'prescription_date': prescription.prescription_date.isoformat() if prescription.prescription_date else None,
            'is_urgent': prescription.is_urgent,
            'status': prescription.status,
            'created_by': prescription.created_by,
            'creator_name': prescription.creator.real_name if prescription.creator else None,
            'reviewed_by': prescription.reviewed_by,
            'reviewer_name': User.query.get(prescription.reviewed_by).real_name if prescription.reviewed_by else None,
            'reviewed_at': prescription.reviewed_at.isoformat() if prescription.reviewed_at else None,
            'settlement_id': prescription.settlement_id,
            'created_at': prescription.created_at.isoformat() if prescription.created_at else None
        } for prescription in pagination.items]
    }), 200

@prescriptions_bp.route('/<int:prescription_id>', methods=['GET'])
@jwt_required()
def get_prescription(prescription_id):
    prescription = Prescription.query.get(prescription_id)
    
    if not prescription:
        return jsonify({'error': '处方不存在'}), 404
    
    items = [{
        'id': item.id,
        'drug_id': item.drug_id,
        'drug_name': item.drug_name,
        'specification': item.specification,
        'unit': item.unit,
        'quantity': float(item.quantity) if item.quantity else None,
        'dosage': item.dosage,
        'frequency': item.frequency,
        'usage': item.usage,
        'days': item.days,
        'unit_price': float(item.unit_price) if item.unit_price else None,
        'total_amount': float(item.total_amount) if item.total_amount else None,
        'is_medical_insurance': item.is_medical_insurance
    } for item in prescription.items]
    
    return jsonify({
        'id': prescription.id,
        'prescription_number': prescription.prescription_number,
        'patient_name': prescription.patient_name,
        'patient_id_card': prescription.patient_id_card,
        'patient_gender': prescription.patient_gender,
        'patient_age': prescription.patient_age,
        'patient_phone': prescription.patient_phone,
        'medical_insurance_card': prescription.medical_insurance_card,
        'medical_insurance_type': prescription.medical_insurance_type,
        'diagnosis': prescription.diagnosis,
        'doctor_name': prescription.doctor_name,
        'doctor_department': prescription.doctor_department,
        'hospital_name': prescription.hospital_name,
        'prescription_date': prescription.prescription_date.isoformat() if prescription.prescription_date else None,
        'valid_days': prescription.valid_days,
        'is_urgent': prescription.is_urgent,
        'status': prescription.status,
        'created_by': prescription.created_by,
        'creator_name': prescription.creator.real_name if prescription.creator else None,
        'reviewed_by': prescription.reviewed_by,
        'reviewer_name': User.query.get(prescription.reviewed_by).real_name if prescription.reviewed_by else None,
        'reviewed_at': prescription.reviewed_at.isoformat() if prescription.reviewed_at else None,
        'review_remark': prescription.review_remark,
        'settlement_id': prescription.settlement_id,
        'items': items,
        'created_at': prescription.created_at.isoformat() if prescription.created_at else None
    }), 200

@prescriptions_bp.route('', methods=['POST'])
@jwt_required()
@permission_required('prescription_create')
def create_prescription():
    data = request.get_json()
    user_id = get_jwt_identity()
    
    if not data or not data.get('patient_name'):
        return jsonify({'error': '患者姓名不能为空'}), 400
    
    items_data = data.get('items', [])
    if not items_data:
        return jsonify({'error': '处方药品不能为空'}), 400
    
    prescription_number = generate_prescription_number()
    
    prescription_date = datetime.now()
    if data.get('prescription_date'):
        try:
            prescription_date = datetime.strptime(data.get('prescription_date'), '%Y-%m-%d %H:%M:%S')
        except:
            prescription_date = datetime.now()
    
    prescription = Prescription(
        prescription_number=prescription_number,
        patient_name=data.get('patient_name'),
        patient_id_card=data.get('patient_id_card'),
        patient_gender=data.get('patient_gender'),
        patient_age=data.get('patient_age'),
        patient_phone=data.get('patient_phone'),
        medical_insurance_card=data.get('medical_insurance_card'),
        medical_insurance_type=data.get('medical_insurance_type'),
        diagnosis=data.get('diagnosis'),
        doctor_name=data.get('doctor_name'),
        doctor_department=data.get('doctor_department'),
        hospital_name=data.get('hospital_name'),
        prescription_date=prescription_date,
        valid_days=data.get('valid_days', 3),
        is_urgent=data.get('is_urgent', False),
        status='pending',
        created_by=user_id
    )
    
    db.session.add(prescription)
    db.session.flush()
    
    for item_data in items_data:
        drug = Drug.query.get(item_data.get('drug_id'))
        if not drug:
            return jsonify({'error': f'药品ID {item_data.get("drug_id")} 不存在'}), 400
        
        quantity = item_data.get('quantity', 1)
        unit_price = item_data.get('unit_price', drug.unit_price)
        total_amount = quantity * float(unit_price)
        
        item = PrescriptionItem(
            prescription_id=prescription.id,
            drug_id=drug.id,
            drug_name=drug.generic_name,
            specification=drug.specification,
            unit=drug.unit,
            quantity=quantity,
            dosage=item_data.get('dosage'),
            frequency=item_data.get('frequency'),
            usage=item_data.get('usage'),
            days=item_data.get('days'),
            unit_price=unit_price,
            total_amount=total_amount,
            is_medical_insurance=drug.is_medical_insurance
        )
        db.session.add(item)
    
    db.session.commit()
    
    return jsonify({
        'message': '处方创建成功',
        'prescription': {
            'id': prescription.id,
            'prescription_number': prescription.prescription_number
        }
    }), 201

@prescriptions_bp.route('/<int:prescription_id>/review', methods=['POST'])
@jwt_required()
@permission_required('prescription_review')
def review_prescription(prescription_id):
    prescription = Prescription.query.get(prescription_id)
    user_id = get_jwt_identity()
    user = User.query.get(user_id)
    
    if not prescription:
        return jsonify({'error': '处方不存在'}), 404
    
    if prescription.status != 'pending':
        return jsonify({'error': '处方状态不正确，无法审核'}), 400
    
    data = request.get_json()
    is_approved = data.get('is_approved', True)
    
    if is_approved:
        prescription.status = 'approved'
    else:
        prescription.status = 'rejected'
    
    prescription.reviewed_by = user_id
    prescription.reviewed_at = datetime.now()
    prescription.review_remark = data.get('remark')
    
    db.session.commit()
    
    return jsonify({
        'message': '处方审核完成',
        'status': prescription.status
    }), 200

@prescriptions_bp.route('/<int:prescription_id>', methods=['PUT'])
@jwt_required()
@permission_required('prescription_create')
def update_prescription(prescription_id):
    prescription = Prescription.query.get(prescription_id)
    
    if not prescription:
        return jsonify({'error': '处方不存在'}), 404
    
    if prescription.status not in ['pending']:
        return jsonify({'error': '处方状态不正确，无法修改'}), 400
    
    data = request.get_json()
    
    fields = [
        'patient_name', 'patient_id_card', 'patient_gender', 'patient_age',
        'patient_phone', 'medical_insurance_card', 'medical_insurance_type',
        'diagnosis', 'doctor_name', 'doctor_department', 'hospital_name',
        'valid_days', 'is_urgent'
    ]
    
    for field in fields:
        if field in data:
            setattr(prescription, field, data.get(field))
    
    if data.get('prescription_date'):
        try:
            prescription.prescription_date = datetime.strptime(data.get('prescription_date'), '%Y-%m-%d %H:%M:%S')
        except:
            pass
    
    if data.get('items'):
        for item in prescription.items:
            db.session.delete(item)
        
        for item_data in data.get('items'):
            drug = Drug.query.get(item_data.get('drug_id'))
            if not drug:
                continue
            
            quantity = item_data.get('quantity', 1)
            unit_price = item_data.get('unit_price', drug.unit_price)
            total_amount = quantity * float(unit_price)
            
            item = PrescriptionItem(
                prescription_id=prescription.id,
                drug_id=drug.id,
                drug_name=drug.generic_name,
                specification=drug.specification,
                unit=drug.unit,
                quantity=quantity,
                dosage=item_data.get('dosage'),
                frequency=item_data.get('frequency'),
                usage=item_data.get('usage'),
                days=item_data.get('days'),
                unit_price=unit_price,
                total_amount=total_amount,
                is_medical_insurance=drug.is_medical_insurance
            )
            db.session.add(item)
    
    db.session.commit()
    
    return jsonify({'message': '更新成功'}), 200

@prescriptions_bp.route('/<int:prescription_id>', methods=['DELETE'])
@jwt_required()
@permission_required('prescription_create')
def delete_prescription(prescription_id):
    prescription = Prescription.query.get(prescription_id)
    
    if not prescription:
        return jsonify({'error': '处方不存在'}), 404
    
    if prescription.status != 'pending':
        return jsonify({'error': '处方状态不正确，无法删除'}), 400
    
    db.session.delete(prescription)
    db.session.commit()
    
    return jsonify({'message': '删除成功'}), 200
