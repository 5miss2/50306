from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from flask_login import LoginManager
from flask_jwt_extended import JWTManager
from flask_cors import CORS
from config import Config

db = SQLAlchemy()
migrate = Migrate()
login = LoginManager()
jwt = JWTManager()
cors = CORS()

def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)
    
    db.init_app(app)
    migrate.init_app(app, db)
    login.init_app(app)
    jwt.init_app(app)
    cors.init_app(app, supports_credentials=True)
    
    from app.routes.auth import auth_bp
    from app.routes.drugs import drugs_bp
    from app.routes.prescriptions import prescriptions_bp
    from app.routes.medical_insurance import medical_insurance_bp
    from app.routes.inventory import inventory_bp
    from app.routes.reports import reports_bp
    from app.routes.accounting import accounting_bp
    
    app.register_blueprint(auth_bp, url_prefix='/api/auth')
    app.register_blueprint(drugs_bp, url_prefix='/api/drugs')
    app.register_blueprint(prescriptions_bp, url_prefix='/api/prescriptions')
    app.register_blueprint(medical_insurance_bp, url_prefix='/api/medical-insurance')
    app.register_blueprint(inventory_bp, url_prefix='/api/inventory')
    app.register_blueprint(reports_bp, url_prefix='/api/reports')
    app.register_blueprint(accounting_bp, url_prefix='/api/accounting')
    
    return app
