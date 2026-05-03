from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from app import db
from app.models import Drug, DrugCategory, User
from app.routes.auth import permission_required
from datetime import datetime

drugs_bp = Blueprint('drugs', __name__)

@drugs_bp.route('/categories', methods=['GET'])
@jwt_required()
def get_categories():
    categories = DrugCategory.query.filter_by(is_active=True).all()
    
    return jsonify([{
        'id': category.id,
        'code': category.code,
        'name': category.name,
        'description': category.description,
        'parent_id': category.parent_id,
        'is_medical_insurance': category.is_medical_insurance
    } for category in categories]), 200

@drugs_bp.route('/categories', methods=['POST'])
@jwt_required()
@permission_required('drug_manage')
def create_category():
    data = request.get_json()
    
    if not data or not data.get('name'):
        return jsonify({'error': '分类名称不能为空'}), 400
    
    if DrugCategory.query.filter_by(code=data.get('code')).first():
        return jsonify({'error': '分类编码已存在'}), 400
    
    category = DrugCategory(
        code=data.get('code'),
        name=data.get('name'),
        description=data.get('description'),
        parent_id=data.get('parent_id'),
        is_medical_insurance=data.get('is_medical_insurance', False)
    )
    
    db.session.add(category)
    db.session.commit()
    
    return jsonify({
        'message': '创建成功',
        'category': {
            'id': category.id,
            'code': category.code,
            'name': category.name
        }
    }), 201

@drugs_bp.route('/categories/<int:category_id>', methods=['PUT'])
@jwt_required()
@permission_required('drug_manage')
def update_category(category_id):
    category = DrugCategory.query.get(category_id)
    
    if not category:
        return jsonify({'error': '分类不存在'}), 404
    
    data = request.get_json()
    
    if data.get('name'):
        category.name = data.get('name')
    if data.get('description'):
        category.description = data.get('description')
    if 'parent_id' in data:
        category.parent_id = data.get('parent_id')
    if 'is_medical_insurance' in data:
        category.is_medical_insurance = data.get('is_medical_insurance')
    if 'is_active' in data:
        category.is_active = data.get('is_active')
    
    db.session.commit()
    
    return jsonify({'message': '更新成功'}), 200

@drugs_bp.route('/categories/<int:category_id>', methods=['DELETE'])
@jwt_required()
@permission_required('drug_manage')
def delete_category(category_id):
    category = DrugCategory.query.get(category_id)
    
    if not category:
        return jsonify({'error': '分类不存在'}), 404
    
    if category.drugs.count() > 0:
        return jsonify({'error': '该分类下还有药品，无法删除'}), 400
    
    db.session.delete(category)
    db.session.commit()
    
    return jsonify({'message': '删除成功'}), 200

@drugs_bp.route('', methods=['GET'])
@jwt_required()
def get_drugs():
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 20, type=int)
    keyword = request.args.get('keyword', '')
    category_id = request.args.get('category_id', type=int)
    is_medical_insurance = request.args.get('is_medical_insurance')
    
    query = Drug.query
    
    if keyword:
        query = query.filter(
            db.or_(
                Drug.generic_name.contains(keyword),
                Drug.brand_name.contains(keyword),
                Drug.drug_code.contains(keyword)
            )
        )
    
    if category_id:
        query = query.filter_by(category_id=category_id)
    
    if is_medical_insurance is not None:
        query = query.filter_by(is_medical_insurance=is_medical_insurance.lower() == 'true')
    
    pagination = query.paginate(page=page, per_page=per_page, error_out=False)
    
    return jsonify({
        'total': pagination.total,
        'pages': pagination.pages,
        'current_page': page,
        'drugs': [{
            'id': drug.id,
            'drug_code': drug.drug_code,
            'generic_name': drug.generic_name,
            'brand_name': drug.brand_name,
            'specification': drug.specification,
            'dosage_form': drug.dosage_form,
            'manufacturer': drug.manufacturer,
            'category_id': drug.category_id,
            'category_name': drug.category.name if drug.category else None,
            'unit': drug.unit,
            'unit_price': float(drug.unit_price) if drug.unit_price else None,
            'cost_price': float(drug.cost_price) if drug.cost_price else None,
            'retail_price': float(drug.retail_price) if drug.retail_price else None,
            'is_medical_insurance': drug.is_medical_insurance,
            'medical_insurance_code': drug.medical_insurance_code,
            'medical_insurance_type': drug.medical_insurance_type,
            'is_prescription': drug.is_prescription,
            'is_active': drug.is_active,
            'created_at': drug.created_at.isoformat() if drug.created_at else None
        } for drug in pagination.items]
    }), 200

@drugs_bp.route('/<int:drug_id>', methods=['GET'])
@jwt_required()
def get_drug(drug_id):
    drug = Drug.query.get(drug_id)
    
    if not drug:
        return jsonify({'error': '药品不存在'}), 404
    
    return jsonify({
        'id': drug.id,
        'drug_code': drug.drug_code,
        'generic_name': drug.generic_name,
        'brand_name': drug.brand_name,
        'specification': drug.specification,
        'dosage_form': drug.dosage_form,
        'manufacturer': drug.manufacturer,
        'approval_number': drug.approval_number,
        'category_id': drug.category_id,
        'category_name': drug.category.name if drug.category else None,
        'unit': drug.unit,
        'packing_spec': drug.packing_spec,
        'storage_condition': drug.storage_condition,
        'valid_days': drug.valid_days,
        'is_medical_insurance': drug.is_medical_insurance,
        'medical_insurance_code': drug.medical_insurance_code,
        'medical_insurance_type': drug.medical_insurance_type,
        'medical_insurance_ratio': drug.medical_insurance_ratio,
        'unit_price': float(drug.unit_price) if drug.unit_price else None,
        'cost_price': float(drug.cost_price) if drug.cost_price else None,
        'retail_price': float(drug.retail_price) if drug.retail_price else None,
        'member_price': float(drug.member_price) if drug.member_price else None,
        'is_active': drug.is_active,
        'is_prescription': drug.is_prescription,
        'description': drug.description,
        'created_at': drug.created_at.isoformat() if drug.created_at else None
    }), 200

@drugs_bp.route('', methods=['POST'])
@jwt_required()
@permission_required('drug_manage')
def create_drug():
    data = request.get_json()
    
    if not data or not data.get('generic_name') or not data.get('unit_price'):
        return jsonify({'error': '药品名称和单价不能为空'}), 400
    
    if Drug.query.filter_by(drug_code=data.get('drug_code')).first():
        return jsonify({'error': '药品编码已存在'}), 400
    
    drug = Drug(
        drug_code=data.get('drug_code'),
        generic_name=data.get('generic_name'),
        brand_name=data.get('brand_name'),
        specification=data.get('specification'),
        dosage_form=data.get('dosage_form'),
        manufacturer=data.get('manufacturer'),
        approval_number=data.get('approval_number'),
        category_id=data.get('category_id'),
        unit=data.get('unit', '盒'),
        packing_spec=data.get('packing_spec'),
        storage_condition=data.get('storage_condition'),
        valid_days=data.get('valid_days'),
        is_medical_insurance=data.get('is_medical_insurance', False),
        medical_insurance_code=data.get('medical_insurance_code'),
        medical_insurance_type=data.get('medical_insurance_type'),
        medical_insurance_ratio=data.get('medical_insurance_ratio', 0.0),
        unit_price=data.get('unit_price'),
        cost_price=data.get('cost_price'),
        retail_price=data.get('retail_price'),
        member_price=data.get('member_price'),
        is_prescription=data.get('is_prescription', False),
        description=data.get('description')
    )
    
    db.session.add(drug)
    db.session.commit()
    
    return jsonify({
        'message': '创建成功',
        'drug': {
            'id': drug.id,
            'drug_code': drug.drug_code,
            'generic_name': drug.generic_name
        }
    }), 201

@drugs_bp.route('/<int:drug_id>', methods=['PUT'])
@jwt_required()
@permission_required('drug_manage')
def update_drug(drug_id):
    drug = Drug.query.get(drug_id)
    
    if not drug:
        return jsonify({'error': '药品不存在'}), 404
    
    data = request.get_json()
    
    fields = [
        'generic_name', 'brand_name', 'specification', 'dosage_form',
        'manufacturer', 'approval_number', 'category_id', 'unit',
        'packing_spec', 'storage_condition', 'valid_days',
        'is_medical_insurance', 'medical_insurance_code', 'medical_insurance_type',
        'medical_insurance_ratio', 'unit_price', 'cost_price', 'retail_price',
        'member_price', 'is_active', 'is_prescription', 'description'
    ]
    
    for field in fields:
        if field in data:
            setattr(drug, field, data.get(field))
    
    db.session.commit()
    
    return jsonify({'message': '更新成功'}), 200

@drugs_bp.route('/<int:drug_id>', methods=['DELETE'])
@jwt_required()
@permission_required('drug_manage')
def delete_drug(drug_id):
    drug = Drug.query.get(drug_id)
    
    if not drug:
        return jsonify({'error': '药品不存在'}), 404
    
    drug.is_active = False
    db.session.commit()
    
    return jsonify({'message': '删除成功'}), 200
