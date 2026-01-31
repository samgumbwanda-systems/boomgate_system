# Boomgate Management System - Complete Parking & Access Control

A comprehensive Python/Flask-based parking management system with role-based access, real-time vehicle tracking, financial reporting, and thermal receipt printing.

## 🎯 Features

### **ENTRANCE SYSTEM**
✅ Vehicle registration capture by category
✅ Automatic ticket generation
✅ Entry timestamp recording
✅ Vehicle status tracking (ENTERED/ACTIVE)
✅ Support for multiple vehicle categories

### **EXIT SYSTEM**
✅ Ticket validation at exit
✅ Automatic overtime calculation
✅ Dynamic pricing based on duration
✅ Multiple payment methods (Cash, Card, Mobile, Prepaid)
✅ Thermal receipt printing with 1-second delay

### **VOID MANAGEMENT**
✅ Create void requests with reason tracking
✅ Supervisor approval workflow
✅ Void amount tracking for audits
✅ Activity logging

### **FINANCIAL MANAGEMENT**
✅ Prepayment system for vehicles
✅ Balance tracking per vehicle
✅ Hourly & daily rate calculations
✅ Maximum hours before full day charge
✅ Multiple payment methods

### **SUPERVISOR FEATURES**
✅ Approve/reject void requests
✅ Daily report generation
✅ Cashup summaries for auditing
✅ Vehicle registration and management
✅ Category management
✅ Prepayment processing

### **ADMIN FEATURES**
✅ User management (create, activate, deactivate)
✅ Category management (pricing, rules)
✅ Vehicle registration database
✅ Daily, weekly, monthly reports
✅ Hourly, daily, monthly statistics
✅ Access control and permissions
✅ Activity logging and audit trails
✅ Report generation and printing

### **REPORTING & ANALYTICS**
✅ Daily cashup reports
✅ Hourly statistics (today)
✅ Daily statistics (month)
✅ Monthly statistics (year)
✅ Printable audit reports
✅ Transaction summaries
✅ Revenue calculations

## 📦 Project Structure

```
Boomgate/
├── app.py                    # Main Flask application
├── database.py              # SQLAlchemy database models
├── requirements.txt         # Python dependencies
├── boomgate.db             # SQLite database (auto-created)
├── templates/              # HTML templates
│   ├── base.html           # Base template
│   ├── login.html
│   ├── register.html
│   ├── dashboard.html
│   ├── entrance.html
│   ├── exit.html
│   ├── receipt.html
│   ├── void_form.html
│   ├── prepayment_form.html
│   ├── supervisor_dashboard.html
│   ├── register_vehicle.html
│   ├── daily_report.html
│   ├── admin_dashboard.html
│   ├── manage_users.html
│   ├── manage_categories.html
│   ├── admin_reports.html
│   ├── statistics.html
│   ├── 404.html
│   └── 500.html
├── static/                 # CSS, JS, images
└── README.md
```

## Features

✅ **User Registration** - Register new users with role assignment
✅ **User Login** - Secure login with password hashing
✅ **Profile Management** - View user information
✅ **User Management** - List all users (Admin only)
✅ **Data Persistence** - All user data stored in JSON file
✅ **Password Security** - SHA256 password hashing

## 🚀 Installation & Setup

### Prerequisites
- Python 3.7 or higher
- pip (Python package manager)

### Step 1: Install Dependencies
```bash
cd c:\Users\mchin\Desktop\Boomgate
pip install -r requirements.txt
```

### Step 2: Run the Application
```bash
python app.py
```

### Step 3: Open in Browser
Visit: **`http://localhost:5000`**

### Default Admin Credentials
- **Username**: `admin`
- **Password**: `admin123`

## 👥 User Roles & Permissions

### **Admin**
- Access all system features
- Manage users (create, activate, deactivate)
- Configure vehicle categories and pricing
- Generate daily, monthly, and historical reports
- View hourly, daily, and monthly statistics
- Approve voids
- Create prepayments
- Access audit logs

### **Supervisor**
- Approve or reject void requests
- Register new vehicles
- View daily reports
- Create prepayments
- Manage vehicle categories
- Review transaction details
- Print cashup summaries

### **Operator**
- Record vehicle entry/exit
- Create void requests (pending approval)
- View personal transactions
- Print receipts
- Create prepayments

### **Cashier**
- Process payments
- Create prepayments
- View transactions
- Print receipts

## 📋 System Workflow

### **Vehicle Entry**
1. Operator selects "Vehicle Entry"
2. Enters vehicle registration number
3. Selects vehicle category
4. System generates ticket
5. Thermal receipt is printed
6. Vehicle marked as ACTIVE

### **Vehicle Exit**
1. Operator selects "Vehicle Exit"
2. Enters ticket number
3. Selects payment method
4. System calculates charges based on:
   - Duration (entry to exit time)
   - Category rates (hourly or daily)
   - Overtime rules
5. Prints thermal receipt
6. Vehicle marked as EXITED

### **Overtime Calculation**
- Duration calculated automatically
- If duration ≤ max hours: hourly rate applied
- If duration > max hours: full day rate applied
- Example: Car category max 6 hours
  - 3 hours = 3 × $2/hr = $6
  - 8 hours = $12/day (full rate)

### **Void Management**
1. Operator creates void request with reason
2. Status: PENDING (awaiting approval)
3. Supervisor reviews void details
4. Supervisor approves or rejects
5. If approved: Amount deducted from daily cashup
6. If rejected: Transaction remains valid

### **Daily Cashup**
1. Supervisor or Admin views daily report
2. System shows:
   - Total vehicles processed
   - Gross amount collected
   - Total voids approved
   - Net amount (payable)
3. Can be printed for audit purposes

## 🎨 Database Models

### **Users**
- Username, password (hashed)
- Role, email, phone
- Active status, timestamps

### **Vehicles**
- Registration number, owner details
- Category, color, type
- Activity history

### **Categories**
- Name, hourly rate, daily rate
- Maximum hours before daily rate applies

### **Tickets**
- Unique ticket number
- Vehicle reference
- Entry/exit timestamps
- Duration calculation
- Status (ENTERED, ACTIVE, EXITED)

### **Transactions**
- Transaction ID
- Ticket reference
- Amount, payment method
- Status (COMPLETED, VOIDED)
- Timestamp

### **Voids**
- Void ID, ticket reference
- Reason, amount
- Created by, approved by
- Status (PENDING, APPROVED, REJECTED)

### **Prepayments**
- Vehicle reference
- Amount, balance
- Payment method
- Expiry date

### **Activity Logs**
- User actions
- Descriptions
- IP addresses
- Timestamps

## 🖨️ Receipt Printing

### Features
- **Thermal Receipt Format**: Monospace font, dashed borders
- **1-Second Delay**: Automatically waits before printing
- **Print Button**: Manual print trigger available
- **Bindable Print**: Can be auto-triggered on save

### Receipt Content
- Transaction ID
- Ticket number
- Vehicle registration
- Entry/exit times
- Duration
- Charges
- Payment method
- Timestamp

## 📊 Reports

### **Daily Reports**
- Date-specific transactions
- Total vehicles
- Total amount collected
- Voids approved
- Net amount (for cashup)
- Printable summary

### **Monthly Reports**
- Month-specific data
- All daily summaries combined
- Revenue analysis
- Transaction count

### **Hourly Statistics**
- Today's transactions by hour
- Transaction count per hour
- Amount per hour
- Average transaction value

### **Daily Statistics**
- Current month, day-by-day
- Transaction volume per day
- Revenue per day

### **Monthly Statistics**
- Full year view
- Month-by-month totals
- Revenue trends
- Comparative analysis

## 🔐 Security Features

✅ Password hashing (SHA256)
✅ Role-based access control (RBAC)
✅ Session management
✅ Activity logging
✅ User status tracking (active/inactive)
✅ Approval workflows for critical actions
✅ Transaction immutability

## 🔧 Configuration

### Category Example
```
Category: Standard Car
- Hourly Rate: $2.00
- Daily Rate: $12.00
- Max Hours: 6
```

### Pricing Logic
```
IF duration ≤ 6 hours:
  charge = duration × $2.00
ELSE:
  charge = $12.00
```

## 📱 API Endpoints

### Authentication
- `POST /register` - Register new user
- `POST /login` - User login
- `GET /logout` - User logout

### Entrance/Exit
- `GET/POST /entrance` - Record vehicle entry
- `GET/POST /exit` - Record vehicle exit

### Void Management
- `GET/POST /void/create` - Create void request
- `POST /void/approve/<void_id>` - Approve void (Supervisor)

### Prepayments
- `GET/POST /prepayment/create` - Create prepayment

### Supervisor
- `GET /supervisor/dashboard` - Supervisor home
- `GET/POST /supervisor/vehicle/register` - Register vehicle
- `GET /supervisor/daily-report` - Daily report

### Admin
- `GET /admin/dashboard` - Admin home
- `GET /admin/users` - Manage users
- `POST /admin/user/<id>/toggle-active` - Activate/deactivate user
- `GET/POST /admin/categories` - Manage categories
- `GET /admin/reports` - View reports
- `GET /admin/statistics` - View statistics

## 📝 Troubleshooting

| Issue | Solution |
|-------|----------|
| **Port 5000 already in use** | Change port in app.py: `app.run(port=5001)` |
| **Database error** | Delete `boomgate.db` and restart app |
| **Print not working** | Ensure browser print dialog appears, check printer settings |
| **Category not showing** | Categories are auto-created on first run with default rates |
| **Login fails** | Verify username/password, check database exists |

## 🎓 Example Scenarios

### Scenario 1: Normal Vehicle Entry/Exit
```
1. Car enters at 9:00 AM (Category: Standard Car, $2/hr)
2. Car exits at 11:00 AM (2 hours)
3. Charge: 2 × $2 = $4.00
4. Receipt printed, paid in cash
```

### Scenario 2: Overtime Charge
```
1. Car enters at 9:00 AM (Max hours: 6)
2. Car exits at 4:00 PM (7 hours)
3. Since 7 > 6 hours, full day rate applies
4. Charge: $12.00 (full day rate)
5. Receipt printed, paid by card
```

### Scenario 3: Void Request
```
1. Operator creates void for ticket (reason: duplicate entry)
2. Status changes to PENDING
3. Supervisor reviews and approves void
4. Amount ($4.00) deducted from daily cashup
5. Daily report shows: Gross $400 - Voids $4 = Net $396
```

### Scenario 4: Daily Cashup
```
Morning: 50 vehicles, $300 collected
Afternoon: 35 vehicles, $200 collected
Voids Approved: $20
Daily Total: $480 (gross)
Daily Total: $460 (net after voids)
Report printed for audit
```

## 📞 Support

For issues or feature requests, document the problem with:
- Steps to reproduce
- Error messages
- User role involved
- Expected vs actual behavior

## 📄 License

© 2026 Boomgate Management System. All rights reserved.

## User Roles

| Role | Permissions |
|------|-------------|
| **admin** | View all users, manage system |
| **operator** | Operate boomgate, view own profile |
| **user** | Basic access, view own profile |

## Data Storage

User data is stored in `data/users.json`:
```json
{
  "admin": {
    "password": "hashed_password_here",
    "role": "admin",
    "created_at": "2026-01-29 10:30:00",
    "last_login": "2026-01-29 10:35:00"
  }
}
```

## Security Features

- ✅ Passwords are hashed using SHA256
- ✅ Role-based access control
- ✅ User registration validation
- ✅ Last login timestamp tracking

## User Roles

| Role | Permissions |
|------|-------------|
| **admin** | Full system access, user/category management, reports |
| **supervisor** | Approve voids, manage vehicles, daily reports |
| **operator** | Entry/exit recording, void requests, receipts |
| **cashier** | Payments, prepayments, receipts |

## Data Storage

User data is stored in SQLite database `boomgate.db`:
```
- Users table
- Vehicles table
- Categories table
- Tickets table
- Transactions table
- Voids table
- Prepayments table
- Daily Reports table
- Activity Logs table
```

## Security Features

- ✅ Passwords hashed using SHA256
- ✅ Role-based access control
- ✅ User registration validation
- ✅ Activity logging and audit trails
- ✅ Approval workflows for critical actions
- ✅ Transaction immutability
- ✅ Session management

## Future Enhancements

- [ ] SMS notifications
- [ ] Email notifications
- [ ] QR code parking tickets
- [ ] Vehicle image capture
- [ ] License plate recognition
- [ ] Monthly reconciliation reports
- [ ] Multi-location support
- [ ] API integration with payment gateways
- [ ] Mobile app
- [ ] Real-time dashboard

---

**Version**: 2.0 (Full Featured)  
**Date**: January 29, 2026  
**Status**: Ready for Production

## Troubleshooting

**"User not found"**
- Check username spelling
- Register the user first

**"Incorrect password"**
- Verify correct password
- Passwords are case-sensitive

**"Access denied"**
- Only admins can view all users
- Login with admin account or ask admin for permissions

## Future Enhancements

- [ ] Database integration (SQLite/PostgreSQL)
- [ ] Email verification
- [ ] Password reset functionality
- [ ] Two-factor authentication
- [ ] User activity logs
- [ ] GUI using Tkinter

---

**Version**: 1.0  
**Date**: January 29, 2026
