"""
Boomgate Management System - Login Form
A simple login system with clear steps to follow
"""

import hashlib
import json
import os
from datetime import datetime

class BoomgateLoginSystem:
    """Main login system for Boomgate Management"""
    
    def __init__(self, data_file='../data/users.json'):
        self.data_file = data_file
        self.users = self.load_users()
        self.logged_in_user = None
    
    def load_users(self):
        """Step 1: Load users from JSON file"""
        if os.path.exists(self.data_file):
            try:
                with open(self.data_file, 'r') as f:
                    return json.load(f)
            except json.JSONDecodeError:
                return {}
        return {}
    
    def save_users(self):
        """Step 2: Save users to JSON file"""
        os.makedirs(os.path.dirname(self.data_file), exist_ok=True)
        with open(self.data_file, 'w') as f:
            json.dump(self.users, f, indent=4)
    
    def hash_password(self, password):
        """Step 3: Hash password for security"""
        return hashlib.sha256(password.encode()).hexdigest()
    
    def register_user(self, username, password, role='user'):
        """
        Step 4: Register a new user
        - username: unique identifier
        - password: user password (will be hashed)
        - role: user type (admin, user, operator)
        """
        print("\n" + "="*50)
        print("REGISTRATION PROCESS")
        print("="*50)
        
        # Check if user already exists
        if username in self.users:
            print(f"❌ User '{username}' already exists!")
            return False
        
        # Validate inputs
        if len(username) < 3:
            print("❌ Username must be at least 3 characters long")
            return False
        
        if len(password) < 5:
            print("❌ Password must be at least 5 characters long")
            return False
        
        # Create user record
        self.users[username] = {
            'password': self.hash_password(password),
            'role': role,
            'created_at': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'last_login': None
        }
        
        self.save_users()
        print(f"✅ User '{username}' registered successfully as {role}!")
        return True
    
    def login_user(self, username, password):
        """
        Step 5: Login user
        - Verify username exists
        - Verify password matches
        - Update last login timestamp
        """
        print("\n" + "="*50)
        print("LOGIN PROCESS")
        print("="*50)
        
        # Check if username exists
        if username not in self.users:
            print(f"❌ User '{username}' not found!")
            return False
        
        # Verify password
        hashed_password = self.hash_password(password)
        if self.users[username]['password'] != hashed_password:
            print("❌ Incorrect password!")
            return False
        
        # Update last login
        self.users[username]['last_login'] = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        self.save_users()
        
        self.logged_in_user = username
        print(f"✅ Welcome {username}! Login successful!")
        print(f"   Role: {self.users[username]['role']}")
        return True
    
    def logout_user(self):
        """Step 6: Logout current user"""
        if self.logged_in_user:
            print(f"\n✅ {self.logged_in_user} logged out successfully!")
            self.logged_in_user = None
            return True
        print("\n❌ No user is currently logged in")
        return False
    
    def display_user_info(self):
        """Step 7: Display current user information"""
        if not self.logged_in_user:
            print("\n❌ No user is currently logged in")
            return
        
        user_data = self.users[self.logged_in_user]
        print("\n" + "="*50)
        print("USER INFORMATION")
        print("="*50)
        print(f"Username: {self.logged_in_user}")
        print(f"Role: {user_data['role']}")
        print(f"Created: {user_data['created_at']}")
        print(f"Last Login: {user_data['last_login'] or 'Never'}")
        print("="*50)
    
    def list_all_users(self):
        """Step 8: List all registered users (Admin only)"""
        if not self.logged_in_user:
            print("\n❌ You must be logged in to view users")
            return
        
        if self.users[self.logged_in_user]['role'] != 'admin':
            print("\n❌ Access denied! Only admins can view all users")
            return
        
        print("\n" + "="*50)
        print("ALL REGISTERED USERS")
        print("="*50)
        for username, data in self.users.items():
            print(f"• {username} (Role: {data['role']}) - Created: {data['created_at']}")
        print("="*50)


def display_menu():
    """Display main menu options"""
    print("\n" + "="*50)
    print("BOOMGATE MANAGEMENT SYSTEM")
    print("="*50)
    print("1. Register New User")
    print("2. Login")
    print("3. View My Profile")
    print("4. View All Users (Admin Only)")
    print("5. Logout")
    print("6. Exit")
    print("="*50)


def main():
    """Main application loop"""
    system = BoomgateLoginSystem()
    
    # Create default admin user if no users exist
    if not system.users:
        print("\n🔧 First time setup - Creating default admin user...")
        system.register_user('admin', 'admin123', 'admin')
    
    while True:
        display_menu()
        choice = input("Select an option (1-6): ").strip()
        
        if choice == '1':
            # Registration
            username = input("Enter username: ").strip()
            password = input("Enter password: ").strip()
            role = input("Enter role (user/operator/admin) [default: user]: ").strip() or 'user'
            system.register_user(username, password, role)
        
        elif choice == '2':
            # Login
            username = input("Enter username: ").strip()
            password = input("Enter password: ").strip()
            system.login_user(username, password)
        
        elif choice == '3':
            # View profile
            system.display_user_info()
        
        elif choice == '4':
            # List all users
            system.list_all_users()
        
        elif choice == '5':
            # Logout
            system.logout_user()
        
        elif choice == '6':
            # Exit
            print("\n👋 Thank you for using Boomgate Management System!")
            print("Goodbye!\n")
            break
        
        else:
            print("\n❌ Invalid option! Please select 1-6")


if __name__ == '__main__':
    main()
