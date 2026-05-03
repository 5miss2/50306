from app import create_app, db
from app.models import (
    User, Role, Permission, RolePermission,
    Drug, DrugCategory,
    Prescription, PrescriptionItem,
    MedicalInsuranceCard, MedicalInsuranceSettlement, MedicalInsuranceSettlementItem,
    Inventory, InventoryRecord, InventoryCheck, InventoryCheckItem,
    DailyReport, SalesReport, SalesReportItem, InventoryReport,
    AccountingReconciliation, AccountingReconciliationItem, AccountingAdjustment
)

app = create_app()

@app.shell_context_processor
def make_shell_context():
    return {
        'db': db,
        'User': User,
        'Role': Role,
        'Permission': Permission,
        'RolePermission': RolePermission,
        'Drug': Drug,
        'DrugCategory': DrugCategory,
        'Prescription': Prescription,
        'PrescriptionItem': PrescriptionItem,
        'MedicalInsuranceCard': MedicalInsuranceCard,
        'MedicalInsuranceSettlement': MedicalInsuranceSettlement,
        'MedicalInsuranceSettlementItem': MedicalInsuranceSettlementItem,
        'Inventory': Inventory,
        'InventoryRecord': InventoryRecord,
        'InventoryCheck': InventoryCheck,
        'InventoryCheckItem': InventoryCheckItem,
        'DailyReport': DailyReport,
        'SalesReport': SalesReport,
        'SalesReportItem': SalesReportItem,
        'InventoryReport': InventoryReport,
        'AccountingReconciliation': AccountingReconciliation,
        'AccountingReconciliationItem': AccountingReconciliationItem,
        'AccountingAdjustment': AccountingAdjustment
    }

@app.cli.command()
def init_db():
    db.create_all()
    print('数据库初始化完成')

@app.cli.command()
def seed_data():
    from werkzeug.security import generate_password_hash
    
    admin_role = Role.query.filter_by(name='管理员').first()
    if not admin_role:
        admin_role = Role(name='管理员', description='系统管理员，拥有所有权限')
        db.session.add(admin_role)
    
    cashier_role = Role.query.filter_by(name='收银员').first()
    if not cashier_role:
        cashier_role = Role(name='收银员', description='负责结算和收款操作')
        db.session.add(cashier_role)
    
    pharmacist_role = Role.query.filter_by(name='药师').first()
    if not pharmacist_role:
        pharmacist_role = Role(name='药师', description='负责处方审核和药品管理')
        db.session.add(pharmacist_role)
    
    accountant_role = Role.query.filter_by(name='会计').first()
    if not accountant_role:
        accountant_role = Role(name='会计', description='负责账务核对和报表管理')
        db.session.add(accountant_role)
    
    db.session.commit()
    
    permissions = [
        ('user_manage', '用户管理'),
        ('drug_manage', '药品管理'),
        ('prescription_create', '处方创建'),
        ('prescription_review', '处方审核'),
        ('insurance_verify', '医保核验'),
        ('insurance_manage', '医保卡管理'),
        ('insurance_settle', '医保结算'),
        ('inventory_manage', '库存管理'),
        ('report_manage', '报表管理'),
        ('accounting_manage', '账务管理'),
    ]
    
    for perm_name, perm_desc in permissions:
        perm = Permission.query.filter_by(name=perm_name).first()
        if not perm:
            perm = Permission(name=perm_name, description=perm_desc)
            db.session.add(perm)
        
        if admin_role and perm not in admin_role.permissions:
            admin_role.permissions.append(perm)
    
    db.session.commit()
    
    admin = User.query.filter_by(username='admin').first()
    if not admin:
        admin = User(
            username='admin',
            real_name='系统管理员',
            role_id=admin_role.id if admin_role else None,
            is_active=True
        )
        admin.set_password('admin123')
        db.session.add(admin)
    
    db.session.commit()
    
    print('基础数据初始化完成')
    print('默认管理员账号: admin / admin123')

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
