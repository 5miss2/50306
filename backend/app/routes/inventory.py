from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from app import db
from app.models import Inventory, InventoryRecord, InventoryCheck, InventoryCheckItem, Drug, User
from app.routes.auth import permission_required
from datetime import datetime, timedelta
import uuid

inventory_bp = Blueprint('inventory', __name__)

@inventory_bp.route('', methods=['GET'])
@jwt_required()
def get_inventory():
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 20, type=int)
    keyword = request.args.get('keyword', '')
    warehouse = request.args.get('warehouse')
    is_low_stock = request.args.get('is_low_stock')
    is_expired = request.args.get('is_expired')
    is_near_expired = request.args.get('is_near_expired')
    
    today = datetime.now().date()
    query = Inventory.query.filter_by(is_active=True).options(
        db.joinedload(Inventory.drug)
    )
    
    if keyword:
        query = query.filter(
            db.or_(
                Drug.generic_name.contains(keyword),
                Drug.drug_code.contains(keyword),
                Inventory.batch_number.contains(keyword)
            )
        )
    
    if warehouse:
        query = query.filter_by(warehouse=warehouse)
    
    if is_low_stock == 'true':
        query = query.filter(Inventory.quantity <= Inventory.min_stock)
    
    if is_expired == 'true':
        query = query.filter(Inventory.expiry_date < today)
    
    if is_near_expired == 'true':
        near_expiry_date = today + timedelta(days=90)
        query = query.filter(
            Inventory.expiry_date <= near_expiry_date,
            Inventory.expiry_date >= today
        )
    
    query = query.order_by(Inventory.created_at.desc())
    pagination = query.paginate(page=page, per_page=per_page, error_out=False)
    
    return jsonify({
        'total': pagination.total,
        'pages': pagination.pages,
        'current_page': page,
        'inventory': [{
            'id': inv.id,
            'drug_id': inv.drug_id,
            'drug_code': inv.drug.drug_code if inv.drug else None,
            'drug_name': inv.drug.generic_name if inv.drug else None,
            'specification': inv.drug.specification if inv.drug else None,
            'batch_number': inv.batch_number,
            'production_date': inv.production_date.isoformat() if inv.production_date else None,
            'expiry_date': inv.expiry_date.isoformat() if inv.expiry_date else None,
            'warehouse': inv.warehouse,
            'location': inv.location,
            'quantity': float(inv.quantity) if inv.quantity else 0,
            'reserved_quantity': float(inv.reserved_quantity) if inv.reserved_quantity else 0,
            'min_stock': float(inv.min_stock) if inv.min_stock else 0,
            'max_stock': float(inv.max_stock) if inv.max_stock else 0,
            'unit_cost': float(inv.unit_cost) if inv.unit_cost else None,
            'total_cost': float(inv.total_cost) if inv.total_cost else None,
            'status': inv.status,
            'is_low_stock': inv.is_low_stock(),
            'is_expired': inv.is_expired(),
            'created_at': inv.created_at.isoformat() if inv.created_at else None
        } for inv in pagination.items]
    }), 200

@inventory_bp.route('/<int:inventory_id>', methods=['GET'])
@jwt_required()
def get_inventory_detail(inventory_id):
    inv = Inventory.query.get(inventory_id)
    
    if not inv:
        return jsonify({'error': '库存记录不存在'}), 404
    
    return jsonify({
        'id': inv.id,
        'drug_id': inv.drug_id,
        'drug_code': inv.drug.drug_code if inv.drug else None,
        'drug_name': inv.drug.generic_name if inv.drug else None,
        'specification': inv.drug.specification if inv.drug else None,
        'batch_number': inv.batch_number,
        'production_date': inv.production_date.isoformat() if inv.production_date else None,
        'expiry_date': inv.expiry_date.isoformat() if inv.expiry_date else None,
        'warehouse': inv.warehouse,
        'location': inv.location,
        'quantity': float(inv.quantity) if inv.quantity else 0,
        'reserved_quantity': float(inv.reserved_quantity) if inv.reserved_quantity else 0,
        'min_stock': float(inv.min_stock) if inv.min_stock else 0,
        'max_stock': float(inv.max_stock) if inv.max_stock else 0,
        'unit_cost': float(inv.unit_cost) if inv.unit_cost else None,
        'total_cost': float(inv.total_cost) if inv.total_cost else None,
        'status': inv.status,
        'is_low_stock': inv.is_low_stock(),
        'is_expired': inv.is_expired(),
        'created_at': inv.created_at.isoformat() if inv.created_at else None
    }), 200

@inventory_bp.route('', methods=['POST'])
@jwt_required()
@permission_required('inventory_manage')
def create_inventory():
    data = request.get_json()
    user_id = get_jwt_identity()
    user = User.query.get(user_id)
    
    if not data or not data.get('drug_id') or not data.get('batch_number'):
        return jsonify({'error': '药品和批次号不能为空'}), 400
    
    existing = Inventory.query.filter_by(
        drug_id=data.get('drug_id'),
        batch_number=data.get('batch_number'),
        warehouse=data.get('warehouse', '主仓库')
    ).first()
    
    if existing:
        return jsonify({'error': '该药品批次在该仓库已存在'}), 400
    
    production_date = None
    if data.get('production_date'):
        try:
            production_date = datetime.strptime(data.get('production_date'), '%Y-%m-%d').date()
        except:
            pass
    
    expiry_date = None
    if data.get('expiry_date'):
        try:
            expiry_date = datetime.strptime(data.get('expiry_date'), '%Y-%m-%d').date()
        except:
            pass
    
    inv = Inventory(
        drug_id=data.get('drug_id'),
        batch_number=data.get('batch_number'),
        production_date=production_date,
        expiry_date=expiry_date,
        warehouse=data.get('warehouse', '主仓库'),
        location=data.get('location'),
        quantity=data.get('quantity', 0),
        reserved_quantity=data.get('reserved_quantity', 0),
        min_stock=data.get('min_stock', 0),
        max_stock=data.get('max_stock', 0),
        unit_cost=data.get('unit_cost'),
        total_cost=data.get('total_cost') or (data.get('unit_cost', 0) * data.get('quantity', 0) if data.get('unit_cost') else None),
        status='normal'
    )
    
    db.session.add(inv)
    db.session.flush()
    
    if inv.quantity > 0:
        record = InventoryRecord(
            inventory_id=inv.id,
            drug_id=inv.drug_id,
            record_type='in',
            reference_type='manual',
            batch_number=inv.batch_number,
            warehouse=inv.warehouse,
            before_quantity=0,
            change_quantity=inv.quantity,
            after_quantity=inv.quantity,
            unit_cost=inv.unit_cost,
            total_cost=inv.total_cost,
            operator_id=user_id,
            operator_name=user.real_name if user else None,
            remark='手工入库'
        )
        db.session.add(record)
    
    db.session.commit()
    
    return jsonify({
        'message': '创建成功',
        'inventory': {
            'id': inv.id,
            'drug_id': inv.drug_id,
            'batch_number': inv.batch_number
        }
    }), 201

@inventory_bp.route('/<int:inventory_id>/adjust', methods=['POST'])
@jwt_required()
@permission_required('inventory_manage')
def adjust_inventory(inventory_id):
    inv = Inventory.query.get(inventory_id)
    user_id = get_jwt_identity()
    user = User.query.get(user_id)
    
    if not inv:
        return jsonify({'error': '库存记录不存在'}), 404
    
    data = request.get_json()
    if not data or 'adjust_quantity' not in data:
        return jsonify({'error': '调整数量不能为空'}), 400
    
    adjust_quantity = data.get('adjust_quantity')
    if adjust_quantity == 0:
        return jsonify({'error': '调整数量不能为0'}), 400
    
    before_quantity = inv.quantity
    after_quantity = before_quantity + adjust_quantity
    
    if after_quantity < 0:
        return jsonify({'error': '调整后库存数量不能为负数'}), 400
    
    record_type = 'in' if adjust_quantity > 0 else 'out'
    
    inv.quantity = after_quantity
    
    record = InventoryRecord(
        inventory_id=inv.id,
        drug_id=inv.drug_id,
        record_type=record_type,
        reference_type='adjust',
        batch_number=inv.batch_number,
        warehouse=inv.warehouse,
        before_quantity=before_quantity,
        change_quantity=abs(adjust_quantity),
        after_quantity=after_quantity,
        unit_cost=inv.unit_cost,
        total_cost=inv.unit_cost * abs(adjust_quantity) if inv.unit_cost else None,
        operator_id=user_id,
        operator_name=user.real_name if user else None,
        remark=data.get('remark', '库存调整')
    )
    db.session.add(record)
    
    db.session.commit()
    
    return jsonify({
        'message': '调整成功',
        'before_quantity': float(before_quantity),
        'adjust_quantity': adjust_quantity,
        'after_quantity': float(after_quantity)
    }), 200

@inventory_bp.route('/<int:inventory_id>', methods=['PUT'])
@jwt_required()
@permission_required('inventory_manage')
def update_inventory(inventory_id):
    inv = Inventory.query.get(inventory_id)
    
    if not inv:
        return jsonify({'error': '库存记录不存在'}), 404
    
    data = request.get_json()
    if not data:
        return jsonify({'error': '更新数据不能为空'}), 400
    
    updatable_fields = [
        'location', 'min_stock', 'max_stock', 'unit_cost', 'status'
    ]
    
    for field in updatable_fields:
        if field in data:
            setattr(inv, field, data.get(field))
    
    db.session.commit()
    
    return jsonify({
        'message': '更新成功'
    }), 200

@inventory_bp.route('/records', methods=['GET'])
@jwt_required()
def get_inventory_records():
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 20, type=int)
    keyword = request.args.get('keyword', '')
    record_type = request.args.get('record_type')
    start_date = request.args.get('start_date')
    end_date = request.args.get('end_date')
    
    query = InventoryRecord.query.options(
        db.joinedload(InventoryRecord.inventory).joinedload(Inventory.drug)
    )
    
    if keyword:
        query = query.filter(
            db.or_(
                Drug.generic_name.contains(keyword),
                InventoryRecord.batch_number.contains(keyword),
                InventoryRecord.reference_number.contains(keyword)
            )
        )
    
    if record_type:
        query = query.filter_by(record_type=record_type)
    
    if start_date:
        start_dt = datetime.strptime(start_date, '%Y-%m-%d')
        query = query.filter(InventoryRecord.created_at >= start_dt)
    
    if end_date:
        end_dt = datetime.strptime(end_date, '%Y-%m-%d') + timedelta(days=1)
        query = query.filter(InventoryRecord.created_at < end_dt)
    
    query = query.order_by(InventoryRecord.created_at.desc())
    pagination = query.paginate(page=page, per_page=per_page, error_out=False)
    
    return jsonify({
        'total': pagination.total,
        'pages': pagination.pages,
        'current_page': page,
        'records': [{
            'id': record.id,
            'inventory_id': record.inventory_id,
            'drug_id': record.drug_id,
            'drug_name': record.inventory.drug.generic_name if record.inventory and record.inventory.drug else None,
            'record_type': record.record_type,
            'reference_type': record.reference_type,
            'reference_number': record.reference_number,
            'batch_number': record.batch_number,
            'warehouse': record.warehouse,
            'before_quantity': float(record.before_quantity) if record.before_quantity else 0,
            'change_quantity': float(record.change_quantity) if record.change_quantity else 0,
            'after_quantity': float(record.after_quantity) if record.after_quantity else 0,
            'unit_cost': float(record.unit_cost) if record.unit_cost else None,
            'total_cost': float(record.total_cost) if record.total_cost else None,
            'operator_name': record.operator_name,
            'remark': record.remark,
            'created_at': record.created_at.isoformat() if record.created_at else None
        } for record in pagination.items]
    }), 200

@inventory_bp.route('/checks', methods=['GET'])
@jwt_required()
def get_inventory_checks():
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 20, type=int)
    status = request.args.get('status')
    start_date = request.args.get('start_date')
    end_date = request.args.get('end_date')
    
    query = InventoryCheck.query
    
    if status:
        query = query.filter_by(status=status)
    
    if start_date:
        query = query.filter(InventoryCheck.check_date >= datetime.strptime(start_date, '%Y-%m-%d'))
    
    if end_date:
        query = query.filter(InventoryCheck.check_date <= datetime.strptime(end_date, '%Y-%m-%d'))
    
    query = query.order_by(InventoryCheck.check_date.desc())
    pagination = query.paginate(page=page, per_page=per_page, error_out=False)
    
    return jsonify({
        'total': pagination.total,
        'pages': pagination.pages,
        'current_page': page,
        'checks': [{
            'id': check.id,
            'check_number': check.check_number,
            'check_date': check.check_date.isoformat() if check.check_date else None,
            'warehouse': check.warehouse,
            'check_type': check.check_type,
            'total_items': check.total_items,
            'abnormal_items': check.abnormal_items,
            'total_profit': float(check.total_profit) if check.total_profit else 0,
            'total_loss': float(check.total_loss) if check.total_loss else 0,
            'status': check.status,
            'operator_name': check.operator_name,
            'created_at': check.created_at.isoformat() if check.created_at else None
        } for check in pagination.items]
    }), 200

@inventory_bp.route('/checks/<int:check_id>', methods=['GET'])
@jwt_required()
def get_inventory_check_detail(check_id):
    check = InventoryCheck.query.get(check_id)
    
    if not check:
        return jsonify({'error': '盘点记录不存在'}), 404
    
    items = [{
        'id': item.id,
        'drug_id': item.drug_id,
        'drug_name': item.drug_name,
        'specification': item.specification,
        'batch_number': item.batch_number,
        'warehouse': item.warehouse,
        'system_quantity': float(item.system_quantity) if item.system_quantity else 0,
        'actual_quantity': float(item.actual_quantity) if item.actual_quantity else 0,
        'difference_quantity': float(item.difference_quantity) if item.difference_quantity else 0,
        'unit_cost': float(item.unit_cost) if item.unit_cost else None,
        'difference_amount': float(item.difference_amount) if item.difference_amount else None,
        'status': item.status,
        'remark': item.remark
    } for item in check.items]
    
    return jsonify({
        'id': check.id,
        'check_number': check.check_number,
        'check_date': check.check_date.isoformat() if check.check_date else None,
        'warehouse': check.warehouse,
        'check_type': check.check_type,
        'total_items': check.total_items,
        'abnormal_items': check.abnormal_items,
        'total_profit': float(check.total_profit) if check.total_profit else 0,
        'total_loss': float(check.total_loss) if check.total_loss else 0,
        'status': check.status,
        'operator_name': check.operator_name,
        'approved_by': check.approved_by,
        'approved_at': check.approved_at.isoformat() if check.approved_at else None,
        'remark': check.remark,
        'items': items,
        'created_at': check.created_at.isoformat() if check.created_at else None
    }), 200
