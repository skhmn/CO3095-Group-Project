import json
import os
import secrets
import hashlib
users_file = os.path.dirname(__file__) + "/users.json"


def load_users(path):
    if not os.path.exists(path):
        return []

    with open(path, 'r') as f:
        users = json.load(f)
    return users


def save_users(users, path):
    with open(path, 'w') as f:
        json.dump(users, f)

def password_hash(password, salt):
    hashpass = hashlib.pbkdf2_hmac(
        'sha256', password.encode('utf-8'), salt.encode('utf-8'), 300000)
    return hashpass.hex()


def register_account(users, username, email, password, confirm_password):

    for user in users:
        if user['username'].lower() == username.lower():
            return False, "Username already exists"

    if len(username) < 3:
        return False, "Username must be at least 3 characters long"

    if len(username) > 25:
        return False, "Username must not be more than 25 characters long"

    email = email.strip().lower()

    if "@" not in email:
        return False, " The email address must be a valid email address"

    for user in users:
        if user['email'].lower() == email.lower():
            return False, "The chosen email address already exists"

    if password != confirm_password:
        return False, "The passwords do not match"

    if password.isalpha():
        return False, "Password must not just contain alphabetical characters"

    if len(password) < 7:
        return False, "Your password must be at least 7 characters long"

    salt = secrets.token_urlsafe(16)
    hashpass = password_hash(password, salt)

    new_user = {
        'username': username,
        'email': email,
        'password': hashpass,
        'salt': salt,
    }

    users.append(new_user)
    save_users(users, users_file)

    return True, "Your account has been created successfully!"

def login_user(users, username, password):
    username = username.strip().lower()

    if username == "":
        return False, "Please enter your username"

    if password == "":
        return False, "Please enter your password"

    for user in users:
        if user['username'].lower() == username.lower():
            salt = user['salt']
            hashpass = password_hash(password, salt)

            password_matching = secrets.compare_digest(
                hashpass, user['password'])

            if password_matching:
                return True, "Your login is successful!"
            else:
                return False, "You have entered an invalid password or an invalid username"

    return False, "You have entered an invalid username or password"

def account_update(username, new_username, users, new_email):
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

    for user in users:
        if user['username'].lower() == username:
            user['username'] = new_username
            user['email'] = new_email
            save_users(users, users_file)

            return True, "Your account details have been updated successfully!"

    return False, "Your account could not be found"

def change_password(users, username, new_password, old_password, confirm_password):
    username = username.strip().lower()

    if new_password != confirm_password:
        return False, "The entered passwords do not match"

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
                hashpass, user['password'])

            if not password_match:
                return False, "The password you have entered is incorrect"

            salt = secrets.token_urlsafe(16)
            hashpass = password_hash(new_password, salt)

            user['salt'] = salt
            user['password'] = hashpass
            save_users(users, users_file)

            return True, "Your password has been updated successfully!"

    return False, "Your account could not be located"

users = load_users(users_file)








