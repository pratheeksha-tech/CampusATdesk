import pymysql
pymysql.install_as_MySQLdb()
import os
from flask import Flask, render_template, redirect, url_for
from config import Config
from models import db
from models.user import User
from flask_login import LoginManager
from werkzeug.security import generate_password_hash

login_manager = LoginManager()
login_manager.login_view = 'auth.login'
login_manager.login_message_category = 'info'

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    db.init_app(app)
    login_manager.init_app(app)

    @login_manager.user_loader
    def load_user(user_id):
        return User.query.get(int(user_id))

    from routes.auth import auth_bp
    from routes.admin import admin_bp
    from routes.recruiter import recruiter_bp
    from routes.student import student_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(admin_bp, url_prefix='/admin')
    app.register_blueprint(recruiter_bp, url_prefix='/recruiter')
    app.register_blueprint(student_bp, url_prefix='/student')

    @app.route('/')
    def index():
        return render_template('home.html')

    os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

    with app.app_context():
        db.create_all()
        if not User.query.filter_by(email='admin@example.com').first():
            admin = User()
            admin.username = 'Admin'
            admin.email = 'admin@example.com'
            admin.role = 'admin'
            admin.set_password('@123')
            db.session.add(admin)
            db.session.commit()

    return app

if __name__ == '__main__':
    app = create_app()
    app.run(debug=True)
