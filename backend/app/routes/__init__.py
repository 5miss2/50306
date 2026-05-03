from app.routes.auth import auth_bp
from app.routes.drugs import drugs_bp
from app.routes.prescriptions import prescriptions_bp
from app.routes.medical_insurance import medical_insurance_bp
from app.routes.inventory import inventory_bp
from app.routes.reports import reports_bp
from app.routes.accounting import accounting_bp

__all__ = [
    'auth_bp', 'drugs_bp', 'prescriptions_bp',
    'medical_insurance_bp', 'inventory_bp', 'reports_bp', 'accounting_bp'
]
