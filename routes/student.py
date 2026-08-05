import os
from collections import OrderedDict
from flask import Blueprint, render_template, redirect, url_for, flash, request, current_app
from flask_login import login_required, current_user
from functools import wraps
from werkzeug.utils import secure_filename
from models import db
from models.job import Job
from models.application import Application

student_bp = Blueprint('student', __name__)

def student_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated or current_user.role != 'student':
            flash('You do not have permission to access this page.', 'error')
            return redirect(url_for('auth.login'))
        return f(*args, **kwargs)
    return decorated_function

@student_bp.route('/dashboard')
@student_required
def dashboard():
    applications_count = Application.query.filter_by(student_id=current_user.id).count()
    return render_template('student/dashboard.html', applications_count=applications_count)

@student_bp.route('/browse-jobs')
@student_required
def browse_jobs():
    jobs = Job.query.order_by(Job.created_at.desc()).all()
    applied_job_ids = [app.job_id for app in Application.query.filter_by(student_id=current_user.id).all()]

    # Group jobs by category
    jobs_by_category = OrderedDict()
    for job in jobs:
        cat_name = job.category.name if job.category else 'Uncategorized'
        if cat_name not in jobs_by_category:
            jobs_by_category[cat_name] = []
        jobs_by_category[cat_name].append(job)

    return render_template('student/browse_jobs.html', jobs_by_category=jobs_by_category, applied_job_ids=applied_job_ids)

@student_bp.route('/jobs/<int:job_id>', methods=['GET', 'POST'])
@student_required
def job_detail(job_id):
    job = Job.query.get_or_404(job_id)
    application = Application.query.filter_by(job_id=job.id, student_id=current_user.id).first()

    if request.method == 'POST':
        if application:
            flash('You have already applied for this job.', 'error')
            return redirect(url_for('student.job_detail', job_id=job.id))

        resume = request.files.get('resume')
        if not resume or not resume.filename.endswith('.pdf'):
            flash('Please upload a valid PDF resume.', 'error')
            return redirect(url_for('student.job_detail', job_id=job.id))

        filename = secure_filename(f"{current_user.id}_{job.id}_{resume.filename}")
        resume_path = os.path.join(current_app.config['UPLOAD_FOLDER'], filename)
        resume.save(resume_path)

        new_app = Application(job_id=job.id, student_id=current_user.id, resume_path=filename)
        db.session.add(new_app)
        db.session.commit()
        flash('Application Submitted Successfully', 'success')
        return redirect(url_for('student.my_applications'))

    return render_template('student/job_detail.html', job=job, application=application)

@student_bp.route('/my-applications')
@student_required
def my_applications():
    applications = Application.query.filter_by(student_id=current_user.id).order_by(Application.applied_at.desc()).all()
    return render_template('student/my_applications.html', applications=applications)

@student_bp.route('/withdraw/<int:app_id>', methods=['POST'])
@student_required
def withdraw_application(app_id):
    application = Application.query.get_or_404(app_id)
    if application.student_id != current_user.id:
        flash('Unauthorized action.', 'error')
        return redirect(url_for('student.my_applications'))
    application.status = 'Withdrawn'
    db.session.commit()
    flash('Application withdrawn successfully.', 'info')
    return redirect(url_for('student.my_applications'))

@student_bp.route('/edit-resume/<int:application_id>', methods=['GET', 'POST'])
@student_required
def edit_resume(application_id):
    application = Application.query.get_or_404(application_id)
    if application.student_id != current_user.id:
        flash('Unauthorized action.', 'error')
        return redirect(url_for('student.my_applications'))
    if application.status != 'Applied':
        flash('Cannot edit resume for this application.', 'error')
        return redirect(url_for('student.my_applications'))

    if request.method == 'POST':
        resume = request.files.get('resume')
        if resume and resume.filename.endswith('.pdf'):
            filename = secure_filename(f"{current_user.id}_{application.job_id}_{resume.filename}")
            resume.save(os.path.join(current_app.config['UPLOAD_FOLDER'], filename))
            application.resume_path = filename
            db.session.commit()
            flash('Resume updated successfully!', 'success')
            return redirect(url_for('student.my_applications'))
        else:
            flash('Please upload a valid PDF file.', 'error')

    return render_template('student/edit_resume.html', application=application)
