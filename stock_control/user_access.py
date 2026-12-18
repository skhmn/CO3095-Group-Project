import json
import os
import secrets
import hashlib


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


users = []








