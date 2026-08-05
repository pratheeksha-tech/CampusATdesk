from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from functools import wraps
from models import db
from models.job import Job
from models.category import Category
from models.application import Application

recruiter_bp = Blueprint('recruiter', __name__)

def recruiter_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated or current_user.role != 'recruiter':
            flash('You do not have permission to access this page.', 'error')
            return redirect(url_for('auth.login'))
        if current_user.status == 'Deactivated':
            flash('Your account is deactivated.', 'error')
            return redirect(url_for('auth.login'))
        return f(*args, **kwargs)
    return decorated_function

@recruiter_bp.route('/dashboard')
@recruiter_required
def dashboard():
    jobs_count = Job.query.filter_by(recruiter_id=current_user.id).count()
    # Count applications for all jobs posted by this recruiter
    my_job_ids = [j.id for j in Job.query.filter_by(recruiter_id=current_user.id).all()]
    apps_count = Application.query.filter(Application.job_id.in_(my_job_ids)).count() if my_job_ids else 0
    return render_template('recruiter/dashboard.html', jobs_count=jobs_count, apps_count=apps_count)

@recruiter_bp.route('/jobs')
@recruiter_required
def jobs():
    my_jobs = Job.query.filter_by(recruiter_id=current_user.id).order_by(Job.created_at.desc()).all()
    return render_template('recruiter/jobs.html', jobs=my_jobs)

@recruiter_bp.route('/jobs/create', methods=['GET', 'POST'])
@recruiter_required
def create_job():
    if not current_user.company_id:
        flash('You must be assigned to a company before posting jobs.', 'error')
        return redirect(url_for('recruiter.dashboard'))

    if request.method == 'POST':
        title = request.form.get('title')
        description = request.form.get('description')
        required_skills = request.form.get('required_skills')
        location = request.form.get('location')
        job_type = request.form.get('job_type')
        category_id = request.form.get('category_id')

        new_job = Job(title=title, description=description, required_skills=required_skills,
                      location=location, job_type=job_type, category_id=category_id,
                      recruiter_id=current_user.id)
        db.session.add(new_job)
        db.session.commit()
        flash('Job posted successfully.', 'success')
        return redirect(url_for('recruiter.jobs'))

    categories = Category.query.all()
    return render_template('recruiter/create_job.html', categories=categories)

@recruiter_bp.route('/jobs/<int:job_id>/applicants')
@recruiter_required
def applicants(job_id):
    job = Job.query.get_or_404(job_id)
    if job.recruiter_id != current_user.id:
        flash('Unauthorized access.', 'error')
        return redirect(url_for('recruiter.jobs'))
    applications = Application.query.filter_by(job_id=job.id).all()
    return render_template('recruiter/applicants.html', job=job, applications=applications)

@recruiter_bp.route('/applications')
@recruiter_required
def applications():
    my_job_ids = [j.id for j in Job.query.filter_by(recruiter_id=current_user.id).all()]
    all_apps = Application.query.filter(Application.job_id.in_(my_job_ids)).order_by(Application.applied_at.desc()).all() if my_job_ids else []
    return render_template('recruiter/applications.html', applications=all_apps)
