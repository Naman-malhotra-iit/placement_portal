from flask import Flask, render_template, redirect, url_for, request, flash
from flask_login import LoginManager, login_user, login_required, logout_user, current_user
from werkzeug.security import generate_password_hash, check_password_hash
from models import db, User, CompanyProfile, StudentProfile, PlacementDrive, Application

app = Flask(__name__)
app.config['SECRET_KEY'] = 'placement_portal_secret_2026'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///placement.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db.init_app(app)

login_manager = LoginManager()
login_manager.login_view = 'login'
login_manager.init_app(app)

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

@app.route('/')
def index():
    if current_user.is_authenticated:
        if current_user.role == 'admin': return redirect(url_for('admin_dashboard'))
        elif current_user.role == 'company': return redirect(url_for('company_dashboard'))
        else: return redirect(url_for('student_dashboard'))
    return render_template('index.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        user = User.query.filter_by(username=request.form.get('username')).first()
        if user and check_password_hash(user.password, request.form.get('password')):
            if not user.is_active_account:
                flash('Account deactivated. Contact admin.', 'danger')
                return redirect(url_for('login'))
            login_user(user)
            if user.role == 'admin': return redirect(url_for('admin_dashboard'))
            elif user.role == 'company': return redirect(url_for('company_dashboard'))
            else: return redirect(url_for('student_dashboard'))
        flash('Invalid credentials', 'danger')
    return render_template('login.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form.get('username')
        if User.query.filter_by(username=username).first():
            flash('Username already exists', 'warning')
            return redirect(url_for('register'))
            
        role = request.form.get('role')
        new_user = User(
            username=username, 
            password=generate_password_hash(request.form.get('password')), 
            role=role
        )
        db.session.add(new_user)
        db.session.commit()
        
        if role == 'company':
            company = CompanyProfile(user_id=new_user.id, company_name=request.form.get('name'), hr_contact=request.form.get('contact'))
            db.session.add(company)
        elif role == 'student':
            student = StudentProfile(user_id=new_user.id, full_name=request.form.get('name'))
            db.session.add(student)
            
        db.session.commit()
        flash('Registration successful! Please login.', 'success')
        return redirect(url_for('login'))
    return render_template('register.html')

@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('login'))

# --- Admin Routes ---
@app.route('/admin')
@login_required
def admin_dashboard():
    if current_user.role != 'admin': return redirect(url_for('index'))
    stats = {
        'students': StudentProfile.query.count(),
        'companies': CompanyProfile.query.count(),
        'drives': PlacementDrive.query.count(),
        'applications': Application.query.count()
    }
    companies = CompanyProfile.query.all()
    drives = PlacementDrive.query.all()
    users = User.query.filter(User.role != 'admin').all()
    return render_template('admin_dashboard.html', stats=stats, companies=companies, drives=drives, users=users)

@app.route('/admin/approve_company/<int:c_id>')
@login_required
def approve_company(c_id):
    if current_user.role == 'admin':
        company = CompanyProfile.query.get_or_404(c_id)
        company.is_approved = not company.is_approved
        db.session.commit()
    return redirect(url_for('admin_dashboard'))

@app.route('/admin/approve_drive/<int:d_id>')
@login_required
def approve_drive(d_id):
    if current_user.role == 'admin':
        drive = PlacementDrive.query.get_or_404(d_id)
        drive.is_approved = not drive.is_approved
        db.session.commit()
    return redirect(url_for('admin_dashboard'))

@app.route('/admin/toggle_user/<int:u_id>')
@login_required
def toggle_user(u_id):
    if current_user.role == 'admin':
        user = User.query.get_or_404(u_id)
        user.is_active_account = not user.is_active_account
        db.session.commit()
    return redirect(url_for('admin_dashboard'))

# --- Company Routes ---
@app.route('/company', methods=['GET', 'POST'])
@login_required
def company_dashboard():
    if current_user.role != 'company': return redirect(url_for('index'))
    company = CompanyProfile.query.filter_by(user_id=current_user.id).first()
    
    if request.method == 'POST' and company.is_approved:
        new_drive = PlacementDrive(
            company_id=company.id,
            job_title=request.form.get('job_title'),
            job_description=request.form.get('job_description'),
            eligibility_criteria=request.form.get('eligibility'),
            deadline=request.form.get('deadline')
        )
        db.session.add(new_drive)
        db.session.commit()
        flash('Drive created and pending admin approval.', 'success')
        return redirect(url_for('company_dashboard'))

    drives = PlacementDrive.query.filter_by(company_id=company.id).all()
    return render_template('company_dashboard.html', company=company, drives=drives)

@app.route('/company/update_app/<int:app_id>', methods=['POST'])
@login_required
def update_application(app_id):
    if current_user.role == 'company':
        application = Application.query.get_or_404(app_id)
        application.status = request.form.get('status')
        db.session.commit()
    return redirect(url_for('company_dashboard'))

# --- Student Routes ---
@app.route('/student')
@login_required
def student_dashboard():
    if current_user.role != 'student': return redirect(url_for('index'))
    student = StudentProfile.query.filter_by(user_id=current_user.id).first()
    approved_drives = PlacementDrive.query.filter_by(is_approved=True, status='Open').all()
    my_applications = Application.query.filter_by(student_id=student.id).all()
    applied_drive_ids = [app.drive_id for app in my_applications]
    
    return render_template('student_dashboard.html', student=student, drives=approved_drives, my_applications=my_applications, applied_ids=applied_drive_ids)

@app.route('/student/apply/<int:d_id>')
@login_required
def apply_drive(d_id):
    if current_user.role == 'student':
        student = StudentProfile.query.filter_by(user_id=current_user.id).first()
        existing = Application.query.filter_by(student_id=student.id, drive_id=d_id).first()
        if not existing:
            new_app = Application(student_id=student.id, drive_id=d_id)
            db.session.add(new_app)
            db.session.commit()
            flash('Successfully applied!', 'success')
    return redirect(url_for('student_dashboard'))

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
        if not User.query.filter_by(role='admin').first():
            admin = User(username='admin', password=generate_password_hash('admin123'), role='admin')
            db.session.add(admin)
            db.session.commit()
    app.run(debug=True)