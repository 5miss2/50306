from flask import Blueprint, request, jsonify, current_app
from flask_login import login_user, logout_user, login_required, current_user
from flask_jwt_extended import create_access_token, jwt_required, get_jwt_identity
from app import db
from app.models import User, Role, Permission
from datetime import datetime, timedelta
import functools

auth_bp = Blueprint('auth', __name__)

def permission_required(permission_name):
    def decorator(f):
        @functools.wraps(f)
        @jwt_required()
        def decorated_function(*args, **kwargs):
            user_id = get_jwt_identity()
            user = User.query.get(user_id)
            if not user or not user.has_permission(permission_name):
                return jsonify({'error': '权限不足'}), 403
            return f(*args, **kwargs)
        return decorated_function
    return decorator

@auth_bp.route('/register', methods=['POST'])
def register():
    data = request.get_json()
    
    if not data or not data.get('username') or not data.get('password'):
        return jsonify({'error': '用户名和密码不能为空'}), 400
    
    if User.query.filter_by(username=data.get('username')).first():
        return jsonify({'error': '用户名已存在'}), 400
    
    user = User(
        username=data.get('username'),
        real_name=data.get('real_name', data.get('username')),
        phone=data.get('phone'),
        email=data.get('email'),
        role_id=data.get('role_id')
    )
    user.set_password(data.get('password'))
    
    db.session.add(user)
    db.session.commit()
    
    return jsonify({
        'message': '注册成功',
        'user': {
            'id': user.id,
            'username': user.username,
            'real_name': user.real_name
        }
    }), 201

@auth_bp.route('/login', methods=['POST'])
def login():
    data = request.get_json()
    
    if not data or not data.get('username') or not data.get('password'):
        return jsonify({'error': '用户名和密码不能为空'}), 400
    
    user = User.query.filter_by(username=data.get('username')).first()
    
    if not user or not user.check_password(data.get('password')):
        return jsonify({'error': '用户名或密码错误'}), 401
    
    if not user.is_active:
        return jsonify({'error': '账户已被禁用'}), 403
    
    login_user(user)
    
    access_token = create_access_token(identity=user.id, expires_delta=timedelta(hours=8))
    
    permissions = []
    if user.role:
        permissions = [p.name for p in user.role.permissions]
    
    return jsonify({
        'message': '登录成功',
        'access_token': access_token,
        'user': {
            'id': user.id,
            'username': user.username,
            'real_name': user.real_name,
            'role': user.role.name if user.role else None,
            'permissions': permissions
        }
    }), 200

@auth_bp.route('/logout', methods=['POST'])
@jwt_required()
def logout():
    logout_user()
    return jsonify({'message': '登出成功'}), 200

@auth_bp.route('/profile', methods=['GET'])
@jwt_required()
def get_profile():
    user_id = get_jwt_identity()
    user = User.query.get(user_id)
    
    if not user:
        return jsonify({'error': '用户不存在'}), 404
    
    permissions = []
    if user.role:
        permissions = [p.name for p in user.role.permissions]
    
    return jsonify({
        'id': user.id,
        'username': user.username,
        'real_name': user.real_name,
        'phone': user.phone,
        'email': user.email,
        'role': user.role.name if user.role else None,
        'permissions': permissions,
        'is_active': user.is_active,
        'created_at': user.created_at.isoformat() if user.created_at else None
    }), 200

@auth_bp.route('/profile', methods=['PUT'])
@jwt_required()
def update_profile():
    user_id = get_jwt_identity()
    user = User.query.get(user_id)
    
    if not user:
        return jsonify({'error': '用户不存在'}), 404
    
    data = request.get_json()
    
    if data.get('real_name'):
        user.real_name = data.get('real_name')
    if data.get('phone'):
        user.phone = data.get('phone')
    if data.get('email'):
        user.email = data.get('email')
    if data.get('password'):
        user.set_password(data.get('password'))
    
    db.session.commit()
    
    return jsonify({'message': '更新成功'}), 200

@auth_bp.route('/roles', methods=['GET'])
@jwt_required()
def get_roles():
    roles = Role.query.all()
    
    return jsonify([{
        'id': role.id,
        'name': role.name,
        'description': role.description
    } for role in roles]), 200

@auth_bp.route('/permissions', methods=['GET'])
@jwt_required()
def get_permissions():
    permissions = Permission.query.all()
    
    return jsonify([{
        'id': perm.id,
        'name': perm.name,
        'description': perm.description
    } for perm in permissions]), 200

@auth_bp.route('/users', methods=['GET'])
@jwt_required()
@permission_required('user_manage')
def get_users():
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 20, type=int)
    
    pagination = User.query.paginate(page=page, per_page=per_page, error_out=False)
    
    return jsonify({
        'total': pagination.total,
        'pages': pagination.pages,
        'current_page': page,
        'users': [{
            'id': user.id,
            'username': user.username,
            'real_name': user.real_name,
            'phone': user.phone,
            'email': user.email,
            'role': user.role.name if user.role else None,
            'is_active': user.is_active,
            'created_at': user.created_at.isoformat() if user.created_at else None
        } for user in pagination.items]
    }), 200

@auth_bp.route('/users/<int:user_id>', methods=['GET'])
@jwt_required()
@permission_required('user_manage')
def get_user(user_id):
    user = User.query.get(user_id)
    
    if not user:
        return jsonify({'error': '用户不存在'}), 404
    
    permissions = []
    if user.role:
        permissions = [p.name for p in user.role.permissions]
    
    return jsonify({
        'id': user.id,
        'username': user.username,
        'real_name': user.real_name,
        'phone': user.phone,
        'email': user.email,
        'role': user.role.name if user.role else None,
        'permissions': permissions,
        'is_active': user.is_active,
        'created_at': user.created_at.isoformat() if user.created_at else None
    }), 200

@auth_bp.route('/users/<int:user_id>', methods=['PUT'])
@jwt_required()
@permission_required('user_manage')
def update_user(user_id):
    user = User.query.get(user_id)
    
    if not user:
        return jsonify({'error': '用户不存在'}), 404
    
    data = request.get_json()
    
    if data.get('real_name'):
        user.real_name = data.get('real_name')
    if data.get('phone'):
        user.phone = data.get('phone')
    if data.get('email'):
        user.email = data.get('email')
    if data.get('role_id'):
        user.role_id = data.get('role_id')
    if 'is_active' in data:
        user.is_active = data.get('is_active')
    if data.get('password'):
        user.set_password(data.get('password'))
    
    db.session.commit()
    
    return jsonify({'message': '更新成功'}), 200

@auth_bp.route('/users/<int:user_id>', methods=['DELETE'])
@jwt_required()
@permission_required('user_manage')
def delete_user(user_id):
    user = User.query.get(user_id)
    
    if not user:
        return jsonify({'error': '用户不存在'}), 404
    
    db.session.delete(user)
    db.session.commit()
    
    return jsonify({'message': '删除成功'}), 200
