import json
import os
import secrets
import hashlib
from stock_control import audit
from datetime import datetime
from urllib import request

users_file = os.path.dirname(__file__) + "/users.json"
activity_file = os.path.dirname(__file__) + "/activity_log.txt"

user_roles = ["admin", "supervisor", "employee"]

permission = {
    "employee": [
        "search_suppliers",
        "get_low_stock_alerts",
        "reorder_suggestions",
        "receive_delivery",
        "search_stock",
        "record_incoming",
        "record_outgoing",
    ],
    "admin": [
        "search_suppliers",
        "get_low_stock_alerts",
        "reorder_suggestions",
        "receive_delivery",
        "search_stock",
        "record_incoming",
        "record_outgoing",
        "add_product",
        "edit_product",
        "edit_supplier",
        "add_supplier",
        "create_purchase_order",
        "approve_or_cancel_order",
        "search_audit_logs",
        "view_audit_logs",
        "filter_audit_logs",
        "view_audit_details",
        "generate_audit_report",
        "export_audit_logs",
        "view_suspicious_logs",
        "approve_registration",
        "reject_registration",
        "remove_product",
        "role_assign",
        "supplier_performance_report",
        "purchase_spending_report",
        "search_users",
        "modify_access",
        "activity_history"

    ],
    "supervisor": [
        "search_suppliers",
        "get_low_stock_alerts",
        "reorder_suggestions",
        "receive_delivery",
        "search_stock",
        "record_incoming",
        "record_outgoing",
        "add_product",
        "edit_product",
        "edit_supplier",
        "add_supplier",
        "create_purchase_order",
        "approve_or_cancel_order",
        "search_audit_logs",
        "view_audit_logs",
        "filter_audit_logs",
        "view_audit_details",
        'supplier_performance_report',
        'purchase_spending_report',
    ],
}


def load_users(path):
    """Loads any registered users from JSON file."""

    # If no accounts exist, an empty list will be returned.
    if not os.path.exists(path):
        return []

    # Reads existing accounts
    with open(path, 'r') as f:
        users = json.load(f)

    return users


def save_users(users, path):
    """Saves any registered users to JSON file."""

    with open(path, 'w') as f:
        json.dump(users, f)


def password_hash(password, salt):
    """Generates a salted password hash."""

    # Hashes the password using SHA-256
    hashpass = hashlib.pbkdf2_hmac(
        'sha256', password.encode('utf-8'),
        salt.encode('utf-8'), 300000,
    )

    # Converts the hash into a hexadecimal string
    return hashpass.hex()


def register_account(users, username, email, password, confirm_password):
    """Registers a new user."""

    username = username.strip().lower()

    # Checks if a username is already taken.
    for user in users:
        if user['username'].lower() == username.lower():
            return False, "Username already exists"

    if len(username) < 3:
        return False, "Username must be at least 3 characters long"

    if len(username) > 25:
        return False, "Username must not be more than 25 characters long"

    email = email.strip().lower()

    # Basic check that an email address was entered
    if "@" not in email:
        return False, " The email address must be a valid email address"

    # Ensures only one user per email.
    for user in users:
        if user['email'].lower() == email.lower():
            return False, "The chosen email address already exists"

    # Checks whether the two passwords match.
    if password != confirm_password:
        return False, "The passwords do not match"

    # Prevents users from only using letters.
    if password.isalpha():
        return False, "Password must not just contain alphabetical characters"

    if len(password) < 7:
        return False, "Your password must be at least 7 characters long"

    # Hashes the password using a randomly generated salt.
    salt = secrets.token_urlsafe(16)
    hashpass = password_hash(password, salt)

    # First user will be the admin, everyone else employee by default.
    if len(users) == 0:
        role = "admin"
        status = "approved"
    else:
        role = "employee"
        status = "pending"

    new_user = {
        'username': username,
        'email': email,
        'password': hashpass,
        'salt': salt,
        'role': role,
        'status': status,
    }

    users.append(new_user)
    save_users(users, users_file)

    if status == "approved":
        return True, "Your account has been created successfully!"
    else:
        return True, "Your account is awaiting verification"


def login_user(users, username, password):
    """Checks the details entered for a registered user."""
    username = username.strip().lower()

    if username == "":
        return False, "Please enter your username"

    if password == "":
        return False, "Please enter your password"

    # Looks for an account with the provided username
    for user in users:
        if user['username'].lower() == username.lower():

            # Hashes the entered password using the original salt.
            salt = user['salt']
            hashpass = password_hash(password, salt)

            password_matching = secrets.compare_digest(
                hashpass, user['password'],
            )

            if password_matching:
                if user.get('status') != "approved":
                    return False, "Your account has not been verified!"
                return True, "Your login is successful!"
            else:
                return False, ("You have entered an invalid password or an invalid "
                               "username")

    # Provides an error message if the username wasn't found
    return False, "You have entered an invalid username or password"


def account_update(username, new_username, users, new_email):
    """Allows an existing user to update their username or email address."""

    username = username.strip().lower()
    new_username = new_username.strip().lower()
    new_email = new_email.strip().lower()

    if "@" not in new_email:
        return False, "Please enter a valid email address"

    if len(new_username) < 3:
        return False, "Please enter a username at least 3 characters long"

    if len(new_username) > 25:
        return False, "Please enter a username less than 25 characters long"

    for user in users:
        if user['username'].lower() != username.lower():
            if user['username'].lower() == new_username.lower():
                return False, "The username already exists"

            if user['email'].lower() == new_email.lower():
                return False, "This email address already exists"

    # Finds the account and replaces old details with the new details.
    for user in users:
        if user['username'].lower() == username:
            user['username'] = new_username
            user['email'] = new_email
            save_users(users, users_file)
            activity_log(
                details = "Account details has been updated successfully.",
                action = "ACCOUNT_UPDATED",
                user = username
            )

            return True, "Your account details have been updated successfully!"

    return False, "Your account could not be found"


def change_password(
    users, username, new_password, old_password,
    confirm_password,
):
    """Checks the current password then replaces it with the new password"""

    username = username.strip().lower()

    if new_password != confirm_password:
        return False, "The entered passwords do not match"

    # Stops users from using their current password again.
    if old_password == new_password:
        return False, "Your new password can not match the old password"

    if len(new_password) < 7:
        return False, "Your new password must be at least 7 characters long"

    if new_password.isalpha():
        return False, "Your new password must not contain only letters"

    for user in users:
        if user['username'].lower() == username.lower():
            hashpass = password_hash(old_password, user['salt'])

            password_match = secrets.compare_digest(
                hashpass, user['password'],
            )

            if not password_match:
                return False, "The password you have entered is incorrect"

            salt = secrets.token_urlsafe(16)
            hashpass = password_hash(new_password, salt)

            user['salt'] = salt
            user['password'] = hashpass
            save_users(users, users_file)
            activity_log(
                details = "Password was changed.",
                action = "PASSWORD_CHANGED",
                user = username
            )

            return True, "Your password has been updated successfully!"

    return False, "Your account could not be located"


def role_assign(users, current_user, new_role, username):
    """Allows admin users to assign roles of other users."""

    username = username.strip().lower()
    new_role = new_role.strip().lower()

    # Checks that a requested role exists.
    if new_role not in user_roles:
        return False, "The role does not exist"

    # Ensures only admins can assign roles
    if not permission_check(current_user, "role_assign"):
        return False, "You must be an admin to assign roles"

    # Prevents admins from changing their own role.
    if current_user['username'].lower() == username.lower():
        return False, "You are unable to change your own role"

    # Searches the account requiring a change of role.
    for user in users:
        if user['username'].strip().lower() == username.lower():

            previous_role = user.get('role', "N/A")
            # Changes the role and saves it.
            user['role'] = new_role
            save_users(users, users_file)
            activity_log(
                details =username,
                action ="ROLE_CHANGED",
                user =current_user['username'],
                before=previous_role,
                after=new_role,

            )
            return True, "Your role has been assigned successfully!"

    return False, "The user could not be found"


def permission_check(current_user, request):
    """Checks if the user has the permissions to perform a task"""
    if not current_user or current_user.get('status') != "approved":
        return False

    role = current_user.get('role')
    if role not in permission:
        return False
    if request in permission[role]:
        return True
    return False


def authenticate_user(users, username, password):
    """Checks the login details and returns the account"""

    username = username.strip().lower()

    for user in users:
        if user['username'].lower() == username.lower():
            hashpass = password_hash(password, user['salt'])

            if secrets.compare_digest(hashpass, user['password']):
                if user.get('status') != "approved":
                    return None
                return user
    return None


def registration_approval(users, current_user, username, decision):
    """Approves or rejects a user's pending registration"""
    username = username.strip().lower()
    decision = decision.strip().lower()

    if decision == "approve":
        request = ("approve_registration")
        status = "approved"
    elif decision == "reject":
        request = ("reject_registration")
        status = "rejected"
    else:
        return False, "Please choose to approve or reject this registration!"

    # Checks whether the user is an admin
    if not permission_check(current_user, request):
        return False, "You must be an admin to approve or reject this registration!"

    for user in users:
        if user['username'].lower() != username.lower():
            continue
        if user.get('status') != "pending":
            return False, "This account is currently not pending!"

        # Saves the decision to either allow or restrict the account.
        user['status'] = status
        save_users(users, users_file)
        return True, "The registration status has been updated successfully!"
    return False, "User could not be found"


def find_account(users, current_user, keyword):
    """Searches for accounts by keyword"""

    keyword = keyword.strip().lower()
    if not permission_check(current_user, "search_users"):
        return False, "ACCESS DENIED"
    results = []

    for user in users:
        username = user['username'].strip().lower()
        email = user['email'].strip().lower()
        if (keyword in username
                or keyword in email):
            results.append({
                'username': user['username'],
                'email': user['email'],
                'role': user.get('role', 'N/A'),
                'status': user.get('status', 'N/A'),
            })
    return True, results


def account_access(users, current_user, username, modify_access):
    """Gives admins a way of suspending a users account, and they are also able to re-enable accounts."""

    username = username.strip().lower()
    modify_access = modify_access.strip().lower()
    if not permission_check(current_user, "modify_access"):
        return False, "ACCESS DENIED"

    if current_user['username'].lower() == username.lower():
        return False, "You are not allowed to modify your own account!"
    for user in users:
        if user['username'].strip().lower() != username.lower():
            continue
        if modify_access == "suspend":
            if user.get('status') != "approved":
                return False, "This account is not active."
            user['status'] = "suspended"
        elif modify_access == "enable":
            if user.get('status') != "suspended":
                return False, "This account is not suspended!"
            user['status'] = "approved"
        else:
            return False, "Please choose to suspend or enable this account!"

        save_users(users, users_file)
        return True, "The account has been updated successfully!"

    return False, "The entered user could not be found!"

def activity_log(details, user, action, before ="N/A", after = "N/A"):
    """Records account activity."""

    #Notes the current time.
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    activity = {
        'timestamp': timestamp,
        'action': action,
        'user': user,
        'details': details,
        'before': before,
        'after': after,
    }
    with open(activity_file, 'a') as file:
        file.write(json.dumps(activity) + "\n")


def activity_history(current_user):
    """Allows admins to view an employee's activity history"""

    if not permission_check(current_user, "activity_history"):
        return False, "ACCESS DENIED"
    if not os.path.exists(activity_file):
        return False, "No activity history!"

    history = []
    with open(activity_file, 'r') as file:
        for line in file:
            history.append(json.loads(line))

    return True, history


# Loads existing users accounts.
users = load_users(users_file)
