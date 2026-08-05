from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from werkzeug.security import generate_password_hash
from functools import wraps
from models import db
from models.user import User
from models.company import Company
from models.category import Category
from models.job import Job

admin_bp = Blueprint('admin', __name__)

def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated or current_user.role != 'admin':
            flash('You do not have permission to access this page.', 'error')
            return redirect(url_for('auth.login'))
        return f(*args, **kwargs)
    return decorated_function

@admin_bp.route('/dashboard')
@admin_required
def dashboard():
    total_users = User.query.count()
    total_recruiters = User.query.filter_by(role='recruiter').count()
    total_students = User.query.filter_by(role='student').count()
    total_jobs = Job.query.count()
    total_companies = Company.query.count()
    total_categories = Category.query.count()
    return render_template('admin/dashboard.html',
                           total_users=total_users, total_recruiters=total_recruiters,
                           total_students=total_students, total_jobs=total_jobs,
                           total_companies=total_companies, total_categories=total_categories)

@admin_bp.route('/users')
@admin_required
def users():
    users_list = User.query.all()
    return render_template('admin/users.html', users=users_list)

# ── Recruiters ──
@admin_bp.route('/recruiters')
@admin_required
def recruiters():
    recruiters_list = User.query.filter_by(role='recruiter').all()
    return render_template('admin/recruiters.html', recruiters=recruiters_list)

@admin_bp.route('/recruiters/add', methods=['GET', 'POST'])
@admin_required
def add_recruiter():
    companies = Company.query.all()
    if request.method == 'POST':
        username = request.form.get('username')
        email = request.form.get('email')
        password = request.form.get('password')
        confirm_password = request.form.get('confirm_password')
        company_id = request.form.get('company_id')

        if password != confirm_password:
            flash('Passwords do not match.', 'error')
            return redirect(url_for('admin.add_recruiter'))
        if User.query.filter_by(email=email).first():
            flash('Email already exists.', 'error')
            return redirect(url_for('admin.add_recruiter'))

        new_recruiter = User()
        new_recruiter.username = username
        new_recruiter.email = email
        new_recruiter.role = 'recruiter'
        new_recruiter.company_id = int(company_id) if company_id else None
        new_recruiter.set_password(password)
        db.session.add(new_recruiter)
        db.session.commit()
        flash('Recruiter added successfully.', 'success')
        return redirect(url_for('admin.recruiters'))
    return render_template('admin/add_recruiter.html', companies=companies)

@admin_bp.route('/recruiters/edit/<int:id>', methods=['GET', 'POST'])
@admin_required
def edit_recruiter(id):
    recruiter = User.query.get_or_404(id)
    companies = Company.query.all()
    if request.method == 'POST':
        recruiter.username = request.form.get('username')
        company_id = request.form.get('company_id')
        recruiter.company_id = int(company_id) if company_id else None
        db.session.commit()
        flash('Recruiter updated successfully.', 'success')
        return redirect(url_for('admin.recruiters'))
    return render_template('admin/edit_recruiter.html', recruiter=recruiter, companies=companies)

@admin_bp.route('/recruiters/deactivate/<int:id>', methods=['POST'])
@admin_required
def deactivate_recruiter(id):
    recruiter = User.query.get_or_404(id)
    recruiter.status = 'Deactivated'
    db.session.commit()
    flash('Recruiter deactivated.', 'success')
    return redirect(url_for('admin.recruiters'))

@admin_bp.route('/recruiters/activate/<int:id>', methods=['POST'])
@admin_required
def activate_recruiter(id):
    recruiter = User.query.get_or_404(id)
    recruiter.status = 'Active'
    db.session.commit()
    flash('Recruiter activated.', 'success')
    return redirect(url_for('admin.recruiters'))

# ── Students ──
@admin_bp.route('/students')
@admin_required
def students():
    students_list = User.query.filter_by(role='student').all()
    return render_template('admin/students.html', students=students_list)

# ── Companies ──
@admin_bp.route('/companies')
@admin_required
def companies():
    companies_list = Company.query.all()
    return render_template('admin/companies.html', companies=companies_list)

@admin_bp.route('/companies/add', methods=['GET', 'POST'])
@admin_required
def add_company():
    if request.method == 'POST':
        name = request.form.get('name')
        location = request.form.get('location')
        new_company = Company(name=name, location=location)
        db.session.add(new_company)
        db.session.commit()
        flash('Company added successfully.', 'success')
        return redirect(url_for('admin.companies'))
    return render_template('admin/add_company.html')

@admin_bp.route('/companies/edit/<int:id>', methods=['GET', 'POST'])
@admin_required
def edit_company(id):
    company = Company.query.get_or_404(id)
    if request.method == 'POST':
        company.name = request.form.get('name')
        company.location = request.form.get('location')
        db.session.commit()
        flash('Company updated successfully.', 'success')
        return redirect(url_for('admin.companies'))
    return render_template('admin/edit_company.html', company=company)

# ── Categories ──
@admin_bp.route('/categories')
@admin_required
def categories():
    categories_list = Category.query.all()
    return render_template('admin/categories.html', categories=categories_list)

@admin_bp.route('/categories/add', methods=['GET', 'POST'])
@admin_required
def add_category():
    if request.method == 'POST':
        name = request.form.get('name')
        if Category.query.filter_by(name=name).first():
            flash('Category already exists.', 'error')
        else:
            new_cat = Category(name=name)
            db.session.add(new_cat)
            db.session.commit()
            flash('Category added successfully.', 'success')
        return redirect(url_for('admin.categories'))
    return render_template('admin/add_category.html')

@admin_bp.route('/categories/edit/<int:id>', methods=['GET', 'POST'])
@admin_required
def edit_category(id):
    category = Category.query.get_or_404(id)
    if request.method == 'POST':
        new_name = request.form.get('name')
        if Category.query.filter(Category.name == new_name, Category.id != id).first():
            flash('Category name already exists.', 'error')
        else:
            category.name = new_name
            db.session.commit()
            flash('Category updated successfully.', 'success')
        return redirect(url_for('admin.categories'))
    return render_template('admin/edit_category.html', category=category)

@admin_bp.route('/categories/view/<int:id>')
@admin_required
def view_category(id):
    category = Category.query.get_or_404(id)
    return render_template('admin/view_category.html', category=category)
