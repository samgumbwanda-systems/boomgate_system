"""
Database Models for Boomgate Management System
Using SQLAlchemy for ORM and SQLite for storage
"""

from flask_sqlalchemy import SQLAlchemy
from datetime import datetime, timedelta
from enum import Enum

db = SQLAlchemy()

# ==================== Enums ====================

class UserRole(str, Enum):
    ADMIN = 'admin'
    SUPERVISOR = 'supervisor'
    OPERATOR = 'operator'
    CASHIER = 'cashier'

class VehicleStatus(str, Enum):
    ENTERED = 'entered'
    ACTIVE = 'active'
    EXITED = 'exited'

class TransactionStatus(str, Enum):
    PENDING = 'pending'
    COMPLETED = 'completed'
    VOIDED = 'voided'

class VoidStatus(str, Enum):
    PENDING = 'pending'
    APPROVED = 'approved'
    REJECTED = 'rejected'

# ==================== Models ====================

class User(db.Model):
    __tablename__ = 'users'
    
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    password = db.Column(db.String(256), nullable=False)
    role = db.Column(db.Enum(UserRole), default=UserRole.OPERATOR, nullable=False)
    email = db.Column(db.String(120), unique=True)
    phone = db.Column(db.String(20))
    active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.now)
    last_login = db.Column(db.DateTime)
    
    # Relationships
    transactions = db.relationship('Transaction', backref='operator', foreign_keys='Transaction.operator_id')
    voids = db.relationship('Void', backref='created_by_user', foreign_keys='Void.created_by')
    approvals = db.relationship('Void', backref='approved_by_user', foreign_keys='Void.approved_by')
    
    def __repr__(self):
        return f'<User {self.username}>'

class Category(db.Model):
    __tablename__ = 'categories'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), unique=True, nullable=False)
    description = db.Column(db.Text)
    rate_per_hour = db.Column(db.Float, nullable=False)
    rate_per_day = db.Column(db.Float, nullable=False)
    max_hours = db.Column(db.Integer, default=12)  # Hours before full day charge
    created_at = db.Column(db.DateTime, default=datetime.now)
    updated_at = db.Column(db.DateTime, default=datetime.now, onupdate=datetime.now)
    
    # Relationships
    vehicles = db.relationship('Vehicle', backref='category')
    
    def __repr__(self):
        return f'<Category {self.name}>'

class Vehicle(db.Model):
    __tablename__ = 'vehicles'
    
    id = db.Column(db.Integer, primary_key=True)
    registration_number = db.Column(db.String(20), unique=True, nullable=False)
    owner_name = db.Column(db.String(120))
    owner_phone = db.Column(db.String(20))
    category_id = db.Column(db.Integer, db.ForeignKey('categories.id'), nullable=False)
    color = db.Column(db.String(50))
    vehicle_type = db.Column(db.String(50))  # Car, Truck, Bus, Motorcycle
    created_at = db.Column(db.DateTime, default=datetime.now)
    updated_at = db.Column(db.DateTime, default=datetime.now, onupdate=datetime.now)
    
    # Relationships
    tickets = db.relationship('Ticket', backref='vehicle')
    
    def __repr__(self):
        return f'<Vehicle {self.registration_number}>'

class Ticket(db.Model):
    __tablename__ = 'tickets'
    
    id = db.Column(db.Integer, primary_key=True)
    ticket_number = db.Column(db.String(50), unique=True, nullable=False)
    vehicle_id = db.Column(db.Integer, db.ForeignKey('vehicles.id'), nullable=False)
    entry_time = db.Column(db.DateTime, default=datetime.now)
    exit_time = db.Column(db.DateTime)
    status = db.Column(db.Enum(VehicleStatus), default=VehicleStatus.ENTERED)
    duration_hours = db.Column(db.Float)  # Calculated duration
    notes = db.Column(db.Text)
    
    # Relationships
    transactions = db.relationship('Transaction', backref='ticket')
    
    def __repr__(self):
        return f'<Ticket {self.ticket_number}>'
    
    def calculate_duration(self):
        """Calculate duration in hours"""
        if self.exit_time:
            duration = (self.exit_time - self.entry_time).total_seconds() / 3600
            self.duration_hours = round(duration, 2)
            return self.duration_hours
        return None

class Transaction(db.Model):
    __tablename__ = 'transactions'
    
    id = db.Column(db.Integer, primary_key=True)
    transaction_id = db.Column(db.String(50), unique=True, nullable=False)
    ticket_id = db.Column(db.Integer, db.ForeignKey('tickets.id'), nullable=False)
    operator_id = db.Column(db.Integer, db.ForeignKey('users.id'))
    transaction_type = db.Column(db.String(50))  # 'entry', 'exit', 'overtime', 'prepayment'
    amount = db.Column(db.Float, nullable=False)
    status = db.Column(db.Enum(TransactionStatus), default=TransactionStatus.COMPLETED)
    payment_method = db.Column(db.String(50))  # 'cash', 'card', 'mobile'
    receipt_number = db.Column(db.String(50))
    created_at = db.Column(db.DateTime, default=datetime.now)
    updated_at = db.Column(db.DateTime, default=datetime.now, onupdate=datetime.now)
    
    def __repr__(self):
        return f'<Transaction {self.transaction_id}>'

class Void(db.Model):
    __tablename__ = 'voids'
    
    id = db.Column(db.Integer, primary_key=True)
    void_id = db.Column(db.String(50), unique=True, nullable=False)
    ticket_id = db.Column(db.Integer, db.ForeignKey('tickets.id'), nullable=False)
    transaction_id = db.Column(db.Integer, db.ForeignKey('transactions.id'))
    created_by = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    reason = db.Column(db.Text, nullable=False)
    amount_voided = db.Column(db.Float)
    status = db.Column(db.Enum(VoidStatus), default=VoidStatus.PENDING)
    approved_by = db.Column(db.Integer, db.ForeignKey('users.id'))
    approval_time = db.Column(db.DateTime)
    created_at = db.Column(db.DateTime, default=datetime.now)
    
    # Relationships
    ticket = db.relationship('Ticket', backref='voids')
    transaction = db.relationship('Transaction', backref='voids')
    
    def __repr__(self):
        return f'<Void {self.void_id}>'

class Prepayment(db.Model):
    __tablename__ = 'prepayments'
    
    id = db.Column(db.Integer, primary_key=True)
    prepayment_id = db.Column(db.String(50), unique=True, nullable=False)
    vehicle_id = db.Column(db.Integer, db.ForeignKey('vehicles.id'), nullable=False)
    amount = db.Column(db.Float, nullable=False)
    balance = db.Column(db.Float, nullable=False)
    payment_method = db.Column(db.String(50))
    operator_id = db.Column(db.Integer, db.ForeignKey('users.id'))
    created_at = db.Column(db.DateTime, default=datetime.now)
    expiry_date = db.Column(db.DateTime)
    
    # Relationships
    vehicle = db.relationship('Vehicle', backref='prepayments')
    operator = db.relationship('User', backref='prepayments')
    
    def __repr__(self):
        return f'<Prepayment {self.prepayment_id}>'

class DailyReport(db.Model):
    __tablename__ = 'daily_reports'
    
    id = db.Column(db.Integer, primary_key=True)
    report_date = db.Column(db.Date, unique=True, nullable=False)
    total_vehicles = db.Column(db.Integer, default=0)
    total_amount = db.Column(db.Float, default=0.0)
    total_voids = db.Column(db.Float, default=0.0)
    total_prepayments = db.Column(db.Float, default=0.0)
    net_amount = db.Column(db.Float, default=0.0)
    generated_at = db.Column(db.DateTime, default=datetime.now)
    generated_by = db.Column(db.Integer, db.ForeignKey('users.id'))
    
    def __repr__(self):
        return f'<DailyReport {self.report_date}>'

class ActivityLog(db.Model):
    __tablename__ = 'activity_logs'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'))
    action = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text)
    ip_address = db.Column(db.String(50))
    created_at = db.Column(db.DateTime, default=datetime.now)
    
    # Relationships
    user = db.relationship('User', backref='activity_logs')
    
    def __repr__(self):
        return f'<ActivityLog {self.action}>'
