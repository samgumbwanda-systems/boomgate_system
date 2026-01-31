"""
Boomgate Management System - Complete Web Application
Features: Vehicle entry/exit, payments, reports, supervisor & admin functions
"""

from flask import Flask, render_template, request, redirect, url_for, session, flash, jsonify
from database import db, User, Category, Vehicle, Ticket, Transaction, Void, Prepayment, DailyReport, ActivityLog
from database import UserRole, VehicleStatus, TransactionStatus, VoidStatus
import hashlib
import string
import random
from datetime import datetime, timedelta, date
from functools import wraps
import json
from sqlalchemy import func, and_, or_

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///boomgate.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.secret_key = 'boomgate_secret_key_2026'

db.init_app(app)

# ==================== Helper Functions ====================

def hash_password(password):
    """Hash password using SHA256"""
    return hashlib.sha256(password.encode()).hexdigest()

def generate_ticket_number():
    """Generate unique ticket number"""
    return 'TK' + ''.join(random.choices(string.digits, k=8))

def generate_transaction_id():
    """Generate unique transaction ID"""
    return 'TXN' + ''.join(random.choices(string.digits, k=10))

def generate_void_id():
    """Generate unique void ID"""
    return 'VD' + ''.join(random.choices(string.digits, k=8))

def generate_prepayment_id():
    """Generate unique prepayment ID"""
    return 'PP' + ''.join(random.choices(string.digits, k=8))

def log_activity(user_id, action, description="", ip_address=""):
    """Log user activity"""
    activity = ActivityLog(
        user_id=user_id,
        action=action,
        description=description,
        ip_address=request.remote_addr if not ip_address else ip_address
    )
    db.session.add(activity)
    db.session.commit()

def generate_receipt(transaction, ticket, vehicle):
    """Generate receipt data for printing"""
    receipt = {
        'transaction_id': transaction.transaction_id,
        'ticket_number': ticket.ticket_number,
        'vehicle': vehicle.registration_number,
        'category': vehicle.category.name,
        'entry_time': ticket.entry_time.strftime('%Y-%m-%d %H:%M:%S'),
        'exit_time': ticket.exit_time.strftime('%Y-%m-%d %H:%M:%S') if ticket.exit_time else 'N/A',
        'duration': f"{ticket.duration_hours}h" if ticket.duration_hours else 'N/A',
        'amount': f"${transaction.amount:.2f}",
        'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    }
    return receipt

def require_login(f):
    """Decorator to require login"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'username' not in session:
            flash('Please login first!', 'warning')
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

def require_role(*roles):
    """Decorator to require specific roles"""
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            if 'username' not in session:
                flash('Please login first!', 'warning')
                return redirect(url_for('login'))
            
            user = User.query.filter_by(username=session['username']).first()
            if user.role.value not in [r.value if hasattr(r, 'value') else r for r in roles]:
                flash('Access denied! Insufficient permissions.', 'danger')
                return redirect(url_for('dashboard'))
            return f(*args, **kwargs)
        return decorated_function
    return decorator

# ==================== Routes ====================


    
# ==================== Authentication Routes ====================

@app.route('/')
def index():
    if 'username' in session:
        return redirect(url_for('dashboard'))
    return redirect(url_for('login'))

@app.route('/register', methods=['GET', 'POST'])
def register():
    """User registration"""
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '').strip()
        confirm_password = request.form.get('confirm_password', '').strip()
        role = request.form.get('role', 'operator')
        
        if not username or not password:
            flash('Username and password required!', 'danger')
            return redirect(url_for('register'))
        
        if len(username) < 3:
            flash('Username must be at least 3 characters', 'danger')
            return redirect(url_for('register'))
        
        if len(password) < 5:
            flash('Password must be at least 5 characters', 'danger')
            return redirect(url_for('register'))
        
        if password != confirm_password:
            flash('Passwords do not match!', 'danger')
            return redirect(url_for('register'))
        
        if User.query.filter_by(username=username).first():
            flash('Username already exists!', 'danger')
            return redirect(url_for('register'))
        
        user = User(
            username=username,
            password=hash_password(password),
            role=UserRole(role)
        )
        db.session.add(user)
        db.session.commit()
        
        log_activity(user.id, 'REGISTER', f'User registered as {role}')
        flash(f'User {username} registered successfully!', 'success')
        return redirect(url_for('login'))
    
    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    """User login"""
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '').strip()
        
        if not username or not password:
            flash('Username and password required!', 'danger')
            return redirect(url_for('login'))
        
        user = User.query.filter_by(username=username).first()
        
        if not user:
            flash('Username not found!', 'danger')
            return redirect(url_for('login'))
        
        if user.password != hash_password(password):
            flash('Incorrect password!', 'danger')
            return redirect(url_for('login'))
        
        if not user.active:
            flash('Account is inactive!', 'danger')
            return redirect(url_for('login'))
        
        user.last_login = datetime.now()
        db.session.commit()
        
        session['username'] = username
        session['role'] = user.role.value
        session['user_id'] = user.id
        
        log_activity(user.id, 'LOGIN', 'User logged in')
        flash(f'Welcome {username}!', 'success')
        return redirect(url_for('dashboard'))
    
    return render_template('login.html')

@app.route('/logout')
def logout():
    """User logout"""
    if 'user_id' in session:
        log_activity(session['user_id'], 'LOGOUT', 'User logged out')
    
    username = session.get('username', 'User')
    session.clear()
    flash(f'{username} logged out successfully!', 'info')
    return redirect(url_for('login'))

# ==================== Dashboard Routes ====================

@app.route('/dashboard')
@require_login
def dashboard():
    """Main dashboard based on user role"""
    user = User.query.filter_by(username=session['username']).first()
    
    # Get today's statistics
    today = date.today()
    today_transactions = Transaction.query.join(Ticket).filter(
        func.date(Ticket.entry_time) == today,
        Transaction.status == TransactionStatus.COMPLETED
    ).all()
    
    total_amount = sum(t.amount for t in today_transactions)
    total_voids = sum(t.amount for t in Void.query.join(Transaction).filter(
        func.date(Void.created_at) == today,
        Void.status == VoidStatus.APPROVED
    ).all() if t.transaction_id)
    
    stats = {
        'total_vehicles': len(today_transactions),
        'total_amount': total_amount,
        'total_voids': total_voids,
        'net_amount': total_amount - total_voids
    }
    
    return render_template('dashboard.html', user=user, stats=stats)

# ==================== Entrance Routes ====================

@app.route('/entrance', methods=['GET', 'POST'])
@require_login
def entrance():
    """Vehicle entrance capture"""
    categories = Category.query.all()
    
    if request.method == 'POST':
        registration_number = request.form.get('registration_number', '').upper().strip()
        category_id = request.form.get('category_id')
        
        if not registration_number or not category_id:
            flash('Registration number and category required!', 'danger')
            return redirect(url_for('entrance'))
        
        vehicle = Vehicle.query.filter_by(registration_number=registration_number).first()
        
        if not vehicle:
            flash('Vehicle not registered!', 'danger')
            return redirect(url_for('entrance'))
        
        if vehicle.category_id != int(category_id):
            flash('Category mismatch!', 'danger')
            return redirect(url_for('entrance'))
        
        # Create ticket
        ticket = Ticket(
            ticket_number=generate_ticket_number(),
            vehicle_id=vehicle.id,
            status=VehicleStatus.ACTIVE
        )
        db.session.add(ticket)
        db.session.commit()
        
        # Create entry transaction
        transaction = Transaction(
            transaction_id=generate_transaction_id(),
            ticket_id=ticket.id,
            operator_id=session.get('user_id'),
            transaction_type='entry',
            amount=0,  # Entry is free
            status=TransactionStatus.COMPLETED,
            payment_method='none'
        )
        db.session.add(transaction)
        db.session.commit()
        
        log_activity(session.get('user_id'), 'ENTRANCE', f'Vehicle {registration_number} entered')
        
        receipt = generate_receipt(transaction, ticket, vehicle)
        return render_template('receipt.html', receipt=receipt, ticket=ticket)
    
    return render_template('entrance.html', categories=categories)

# ==================== Exit Routes ====================

@app.route('/exit', methods=['GET', 'POST'])
@require_login
def exit_vehicle():
    """Vehicle exit recording"""
    if request.method == 'POST':
        ticket_number = request.form.get('ticket_number', '').strip()
        
        if not ticket_number:
            flash('Ticket number required!', 'danger')
            return redirect(url_for('exit_vehicle'))
        
        ticket = Ticket.query.filter_by(ticket_number=ticket_number).first()
        
        if not ticket:
            flash('Ticket not found!', 'danger')
            return redirect(url_for('exit_vehicle'))
        
        if ticket.status == VehicleStatus.EXITED:
            flash('Vehicle already exited!', 'warning')
            return redirect(url_for('exit_vehicle'))
        
        # Calculate charges
        ticket.exit_time = datetime.now()
        ticket.calculate_duration()
        ticket.status = VehicleStatus.EXITED
        
        category = ticket.vehicle.category
        duration = ticket.duration_hours
        
        # Calculate amount
        if duration <= category.max_hours:
            amount = duration * category.rate_per_hour
        else:
            amount = category.rate_per_day
        
        # Create exit transaction
        transaction = Transaction(
            transaction_id=generate_transaction_id(),
            ticket_id=ticket.id,
            operator_id=session.get('user_id'),
            transaction_type='exit',
            amount=round(amount, 2),
            status=TransactionStatus.COMPLETED,
            payment_method=request.form.get('payment_method', 'cash')
        )
        
        db.session.add(ticket)
        db.session.add(transaction)
        db.session.commit()
        
        log_activity(session.get('user_id'), 'EXIT', f'Vehicle {ticket.vehicle.registration_number} exited')
        
        receipt = generate_receipt(transaction, ticket, ticket.vehicle)
        return render_template('receipt.html', receipt=receipt, ticket=ticket)
    
    return render_template('exit.html')

# ==================== Void Management Routes ====================

@app.route('/void/create', methods=['GET', 'POST'])
@require_login
def create_void():
    """Create void request"""
    if request.method == 'POST':
        ticket_number = request.form.get('ticket_number', '').strip()
        reason = request.form.get('reason', '').strip()
        
        if not ticket_number or not reason:
            flash('Ticket number and reason required!', 'danger')
            return redirect(url_for('create_void'))
        
        ticket = Ticket.query.filter_by(ticket_number=ticket_number).first()
        if not ticket:
            flash('Ticket not found!', 'danger')
            return redirect(url_for('create_void'))
        
        transaction = ticket.transactions[0] if ticket.transactions else None
        
        void = Void(
            void_id=generate_void_id(),
            ticket_id=ticket.id,
            transaction_id=transaction.id if transaction else None,
            created_by=session.get('user_id'),
            reason=reason,
            amount_voided=transaction.amount if transaction else 0
        )
        db.session.add(void)
        db.session.commit()
        
        log_activity(session.get('user_id'), 'CREATE_VOID', f'Void {void.void_id} created')
        flash('Void request created! Awaiting supervisor approval.', 'success')
        return redirect(url_for('dashboard'))
    
    return render_template('void_form.html')

@app.route('/void/approve/<void_id>', methods=['POST'])
@require_role(UserRole.SUPERVISOR, UserRole.ADMIN)
def approve_void(void_id):
    """Approve void (Supervisor/Admin)"""
    void = Void.query.filter_by(void_id=void_id).first()
    
    if not void:
        flash('Void not found!', 'danger')
        return redirect(url_for('supervisor_dashboard'))
    
    void.status = VoidStatus.APPROVED
    void.approved_by = session.get('user_id')
    void.approval_time = datetime.now()
    db.session.commit()
    
    log_activity(session.get('user_id'), 'APPROVE_VOID', f'Void {void_id} approved')
    flash(f'Void {void_id} approved!', 'success')
    return redirect(url_for('supervisor_dashboard'))

# ==================== Prepayment Routes ====================

@app.route('/prepayment/create', methods=['GET', 'POST'])
@require_role(UserRole.SUPERVISOR, UserRole.ADMIN, UserRole.CASHIER)
def create_prepayment():
    """Create prepayment"""
    vehicles = Vehicle.query.all()
    
    if request.method == 'POST':
        vehicle_id = request.form.get('vehicle_id')
        amount = float(request.form.get('amount', 0))
        payment_method = request.form.get('payment_method', 'cash')
        
        if not vehicle_id or amount <= 0:
            flash('Valid vehicle and amount required!', 'danger')
            return redirect(url_for('create_prepayment'))
        
        prepayment = Prepayment(
            prepayment_id=generate_prepayment_id(),
            vehicle_id=vehicle_id,
            amount=amount,
            balance=amount,
            payment_method=payment_method,
            operator_id=session.get('user_id')
        )
        db.session.add(prepayment)
        db.session.commit()
        
        log_activity(session.get('user_id'), 'PREPAYMENT', f'Prepayment of ${amount} created')
        flash(f'Prepayment of ${amount:.2f} created!', 'success')
        return redirect(url_for('dashboard'))
    
    return render_template('prepayment_form.html', vehicles=vehicles)

# ==================== Supervisor Routes ====================

@app.route('/supervisor/dashboard')
@require_role(UserRole.SUPERVISOR, UserRole.ADMIN)
def supervisor_dashboard():
    """Supervisor dashboard"""
    pending_voids = Void.query.filter_by(status=VoidStatus.PENDING).all()
    
    today = date.today()
    today_transactions = Transaction.query.join(Ticket).filter(
        func.date(Ticket.entry_time) == today,
        Transaction.status == TransactionStatus.COMPLETED
    ).all()
    
    daily_stats = {
        'total_vehicles': len(today_transactions),
        'total_amount': sum(t.amount for t in today_transactions),
        'total_voids': sum(v.amount_voided for v in pending_voids if v.amount_voided),
        'net_amount': sum(t.amount for t in today_transactions) - sum(v.amount_voided for v in pending_voids if v.amount_voided)
    }
    
    return render_template('supervisor_dashboard.html', 
                         pending_voids=pending_voids,
                         daily_stats=daily_stats)

@app.route('/supervisor/vehicle/register', methods=['GET', 'POST'])
@require_role(UserRole.SUPERVISOR, UserRole.ADMIN)
def register_vehicle():
    """Register vehicle"""
    categories = Category.query.all()
    
    if request.method == 'POST':
        registration_number = request.form.get('registration_number', '').upper().strip()
        owner_name = request.form.get('owner_name', '').strip()
        owner_phone = request.form.get('owner_phone', '').strip()
        category_id = request.form.get('category_id')
        color = request.form.get('color', '').strip()
        vehicle_type = request.form.get('vehicle_type', '').strip()
        
        if not registration_number or not category_id:
            flash('Registration number and category required!', 'danger')
            return redirect(url_for('register_vehicle'))
        
        if Vehicle.query.filter_by(registration_number=registration_number).first():
            flash('Vehicle already registered!', 'danger')
            return redirect(url_for('register_vehicle'))
        
        vehicle = Vehicle(
            registration_number=registration_number,
            owner_name=owner_name,
            owner_phone=owner_phone,
            category_id=category_id,
            color=color,
            vehicle_type=vehicle_type
        )
        db.session.add(vehicle)
        db.session.commit()
        
        log_activity(session.get('user_id'), 'REGISTER_VEHICLE', f'Vehicle {registration_number} registered')
        flash(f'Vehicle {registration_number} registered successfully!', 'success')
        return redirect(url_for('supervisor_dashboard'))
    
    return render_template('register_vehicle.html', categories=categories)

@app.route('/supervisor/daily-report')
@require_role(UserRole.SUPERVISOR, UserRole.ADMIN)
def daily_report():
    """Daily report"""
    today = date.today()
    
    transactions = Transaction.query.join(Ticket).filter(
        func.date(Ticket.entry_time) == today,
        Transaction.status == TransactionStatus.COMPLETED
    ).all()
    
    voids = Void.query.filter(
        func.date(Void.created_at) == today,
        Void.status == VoidStatus.APPROVED
    ).all()
    
    report_data = {
        'date': today,
        'total_vehicles': len(transactions),
        'total_amount': sum(t.amount for t in transactions),
        'total_voids': sum(v.amount_voided for v in voids if v.amount_voided),
        'net_amount': sum(t.amount for t in transactions) - sum(v.amount_voided for v in voids if v.amount_voided),
        'transactions': transactions,
        'voids': voids
    }
    
    return render_template('daily_report.html', report=report_data)

@app.route('/admin/day-end-report', methods=['GET', 'POST'])
@require_role(UserRole.SUPERVISOR, UserRole.ADMIN)
def day_end_report():
    """Day-end report for any selected date"""
    selected_date = date.today()
    
    if request.method == 'POST':
        date_str = request.form.get('report_date')
        if date_str:
            try:
                selected_date = datetime.strptime(date_str, '%Y-%m-%d').date()
            except ValueError:
                flash('Invalid date format!', 'danger')
                selected_date = date.today()
    else:
        # Check if date is in query string (GET request)
        date_str = request.args.get('date')
        if date_str:
            try:
                selected_date = datetime.strptime(date_str, '%Y-%m-%d').date()
            except ValueError:
                selected_date = date.today()
    
    transactions = Transaction.query.join(Ticket).filter(
        func.date(Ticket.entry_time) == selected_date,
        Transaction.status == TransactionStatus.COMPLETED
    ).order_by(Ticket.entry_time.desc()).all()
    
    voids = Void.query.filter(
        func.date(Void.created_at) == selected_date,
        Void.status == VoidStatus.APPROVED
    ).all()
    
    report_data = {
        'date': selected_date,
        'total_vehicles': len(transactions),
        'total_amount': sum(t.amount for t in transactions),
        'total_voids': sum(v.amount_voided for v in voids if v.amount_voided),
        'net_amount': sum(t.amount for t in transactions) - sum(v.amount_voided for v in voids if v.amount_voided),
        'transactions': transactions,
        'voids': voids
    }
    
    return render_template('day_end_report.html', report=report_data, selected_date=selected_date, today=date.today())

# ==================== Admin Routes ====================

@app.route('/admin/dashboard')
@require_role(UserRole.ADMIN)
def admin_dashboard():
    """Admin dashboard"""
    total_users = User.query.count()
    total_vehicles = Vehicle.query.count()
    total_categories = Category.query.count()
    
    today = date.today()
    today_amount = sum(t.amount for t in Transaction.query.join(Ticket).filter(
        func.date(Ticket.entry_time) == today,
        Transaction.status == TransactionStatus.COMPLETED
    ).all())
    
    stats = {
        'total_users': total_users,
        'total_vehicles': total_vehicles,
        'total_categories': total_categories,
        'today_amount': today_amount
    }
    
    return render_template('admin_dashboard.html', stats=stats)

@app.route('/admin/users')
@require_role(UserRole.ADMIN)
def manage_users():
    """Manage users"""
    users = User.query.all()
    return render_template('manage_users.html', users=users)

@app.route('/admin/user/<int:user_id>/toggle-active', methods=['POST'])
@require_role(UserRole.ADMIN)
def toggle_user_active(user_id):
    """Toggle user active status"""
    user = User.query.get(user_id)
    if user:
        user.active = not user.active
        db.session.commit()
        log_activity(session.get('user_id'), 'TOGGLE_USER', f'User {user.username} status toggled')
        flash(f'User {user.username} status updated!', 'success')
    return redirect(url_for('manage_users'))

@app.route('/admin/categories', methods=['GET', 'POST'])
@require_role(UserRole.ADMIN)
def manage_categories():
    """Manage vehicle categories"""
    categories = Category.query.all()
    
    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        rate_per_hour = float(request.form.get('rate_per_hour', 0))
        rate_per_day = float(request.form.get('rate_per_day', 0))
        max_hours = int(request.form.get('max_hours', 12))
        
        if not name or rate_per_hour <= 0 or rate_per_day <= 0:
            flash('All fields required with valid rates!', 'danger')
            return redirect(url_for('manage_categories'))
        
        if Category.query.filter_by(name=name).first():
            flash('Category already exists!', 'danger')
            return redirect(url_for('manage_categories'))
        
        category = Category(
            name=name,
            rate_per_hour=rate_per_hour,
            rate_per_day=rate_per_day,
            max_hours=max_hours
        )
        db.session.add(category)
        db.session.commit()
        
        log_activity(session.get('user_id'), 'CREATE_CATEGORY', f'Category {name} created')
        flash(f'Category {name} created!', 'success')
        return redirect(url_for('manage_categories'))
    
    return render_template('manage_categories.html', categories=categories)

@app.route('/admin/categories/<int:category_id>/edit', methods=['GET', 'POST'])
@require_role(UserRole.ADMIN)
def edit_category(category_id):
    """Edit category"""
    category = Category.query.get_or_404(category_id)
    
    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        rate_per_hour = float(request.form.get('rate_per_hour', 0))
        rate_per_day = float(request.form.get('rate_per_day', 0))
        max_hours = int(request.form.get('max_hours', 12))
        
        if not name or rate_per_hour <= 0 or rate_per_day <= 0:
            flash('All fields required with valid rates!', 'danger')
            return redirect(url_for('edit_category', category_id=category_id))
        
        # Check if name changed and if new name already exists
        if name != category.name and Category.query.filter_by(name=name).first():
            flash('Category name already exists!', 'danger')
            return redirect(url_for('edit_category', category_id=category_id))
        
        category.name = name
        category.rate_per_hour = rate_per_hour
        category.rate_per_day = rate_per_day
        category.max_hours = max_hours
        db.session.commit()
        
        log_activity(session.get('user_id'), 'EDIT_CATEGORY', f'Category {name} updated')
        flash(f'Category {name} updated successfully!', 'success')
        return redirect(url_for('manage_categories'))
    
    return render_template('edit_category.html', category=category)

@app.route('/admin/categories/<int:category_id>/delete', methods=['POST'])
@require_role(UserRole.ADMIN)
def delete_category(category_id):
    """Delete category"""
    category = Category.query.get_or_404(category_id)
    category_name = category.name
    
    # Check if category is in use
    if Vehicle.query.filter_by(category_id=category_id).first():
        flash(f'Cannot delete {category_name} - it is assigned to vehicles!', 'danger')
        return redirect(url_for('manage_categories'))
    
    db.session.delete(category)
    db.session.commit()
    
    log_activity(session.get('user_id'), 'DELETE_CATEGORY', f'Category {category_name} deleted')
    flash(f'Category {category_name} deleted successfully!', 'success')
    return redirect(url_for('manage_categories'))

@app.route('/admin/reports')
@require_role(UserRole.ADMIN)
def admin_reports():
    """Admin reports"""
    report_type = request.args.get('type', 'daily')
    start_date = request.args.get('start_date')
    end_date = request.args.get('end_date')
    
    if report_type == 'daily':
        if not start_date:
            start_date = date.today()
        else:
            start_date = datetime.strptime(start_date, '%Y-%m-%d').date()
        
        transactions = Transaction.query.join(Ticket).filter(
            func.date(Ticket.entry_time) == start_date,
            Transaction.status == TransactionStatus.COMPLETED
        ).all()
        
        report_data = {
            'date': start_date,
            'total_vehicles': len(transactions),
            'total_amount': sum(t.amount for t in transactions),
            'transactions': transactions
        }
    
    elif report_type == 'monthly':
        if not start_date:
            start_date = datetime.now().replace(day=1).date()
        else:
            start_date = datetime.strptime(start_date, '%Y-%m-%d').date().replace(day=1)
        
        end_of_month = (start_date.replace(day=1) + timedelta(days=32)).replace(day=1) - timedelta(days=1)
        
        transactions = Transaction.query.join(Ticket).filter(
            func.date(Ticket.entry_time) >= start_date,
            func.date(Ticket.entry_time) <= end_of_month,
            Transaction.status == TransactionStatus.COMPLETED
        ).all()
        
        report_data = {
            'month': start_date,
            'total_vehicles': len(transactions),
            'total_amount': sum(t.amount for t in transactions),
            'transactions': transactions
        }
    
    return render_template('admin_reports.html', report=report_data, report_type=report_type)

@app.route('/admin/statistics')
@require_role(UserRole.ADMIN)
def statistics():
    """View statistics"""
    stat_type = request.args.get('type', 'hourly')
    
    today = date.today()
    
    if stat_type == 'hourly':
        # Hourly statistics for today
        stats = []
        for hour in range(24):
            start_time = datetime.combine(today, datetime.min.time()).replace(hour=hour)
            end_time = start_time + timedelta(hours=1)
            
            transactions = Transaction.query.join(Ticket).filter(
                Ticket.entry_time >= start_time,
                Ticket.entry_time < end_time,
                Transaction.status == TransactionStatus.COMPLETED
            ).all()
            
            stats.append({
                'hour': f'{hour:02d}:00',
                'count': len(transactions),
                'amount': sum(t.amount for t in transactions)
            })
    
    elif stat_type == 'daily':
        # Daily statistics for this month
        stats = []
        for day in range(1, 32):
            try:
                day_date = date(today.year, today.month, day)
            except ValueError:
                break
            
            transactions = Transaction.query.join(Ticket).filter(
                func.date(Ticket.entry_time) == day_date,
                Transaction.status == TransactionStatus.COMPLETED
            ).all()
            
            stats.append({
                'date': day_date,
                'count': len(transactions),
                'amount': sum(t.amount for t in transactions)
            })
    
    elif stat_type == 'monthly':
        # Monthly statistics for this year
        stats = []
        for month in range(1, 13):
            start = date(today.year, month, 1)
            if month == 12:
                end = date(today.year + 1, 1, 1) - timedelta(days=1)
            else:
                end = date(today.year, month + 1, 1) - timedelta(days=1)
            
            transactions = Transaction.query.join(Ticket).filter(
                func.date(Ticket.entry_time) >= start,
                func.date(Ticket.entry_time) <= end,
                Transaction.status == TransactionStatus.COMPLETED
            ).all()
            
            stats.append({
                'month': start.strftime('%B'),
                'count': len(transactions),
                'amount': sum(t.amount for t in transactions)
            })
    
    return render_template('statistics.html', stats=stats, stat_type=stat_type)

# ==================== Error Handlers ====================

@app.errorhandler(404)
def not_found(error):
    return render_template('404.html'), 404

@app.errorhandler(500)
def server_error(error):
    return render_template('500.html'), 500

# ==================== Context Processors ====================

@app.context_processor
def inject_user():
    return {
        'logged_in': 'username' in session,
        'username': session.get('username'),
        'role': session.get('role')
    }

# ==================== Jinja2 Filters ====================

@app.template_filter('strftime')
def do_strftime(value, format_string='%Y-%m-%d %H:%M:%S'):
    """Custom Jinja2 filter for strftime formatting"""
    if value is None:
        return ''
    return value.strftime(format_string)

# ==================== Database Initialization ====================

def initialize_db():
    """Initialize database with default data"""
    with app.app_context():
        db.create_all()
        
        # Create default admin user if doesn't exist
        if not User.query.filter_by(username='admin').first():
            admin = User(
                username='admin',
                password=hash_password('admin123'),
                role=UserRole.ADMIN
            )
            db.session.add(admin)
            db.session.commit()
            print('✅ Default admin user created (admin/admin123)')
        
        # Create default categories if don't exist
        if Category.query.count() == 0:
            categories = [
                Category(name='Standard Car', rate_per_hour=2.0, rate_per_day=12.0, max_hours=6),
                Category(name='Truck', rate_per_hour=3.0, rate_per_day=18.0, max_hours=6),
                Category(name='Bus', rate_per_hour=4.0, rate_per_day=24.0, max_hours=6),
                Category(name='Motorcycle', rate_per_hour=1.0, rate_per_day=6.0, max_hours=6),
            ]
            for cat in categories:
                db.session.add(cat)
            db.session.commit()
            print('✅ Default categories created')

if __name__ == '__main__':
    initialize_db()
    print("🚀 Starting Boomgate Management System...")
    print("📱 Open your browser and go to: http://localhost:5000")
    app.run(debug=True, host='localhost', port=5000)
