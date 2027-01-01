from getpass import getpass

from stock_control.user_access import (
    users,
    register_account,
    authenticate_user,
    permission_check,
    registration_approval,
    find_account,
    account_access
)


def login():
    """Allows users to login or create an account"""

    while True:
        print("\n| Stock Control System |")
        print("1. Login")
        print("2. Create Account")
        print("0. Exit")

        choice = input("Choose an option: ")
        if choice == "1":
            username = input("Enter your username: ")
            password = getpass("Enter your password: ")

            current_user = authenticate_user(users, username, password)
            if current_user:
                return current_user
            else:
                print("Invalid username or password.")

        elif choice == "2":
            username = input("Enter your username: ")
            email = input("Enter your email: ")
            password = getpass("Enter your password: ")
            confirm_password = getpass("Confirm your password: ")

            result = register_account(
                users,
                username,
                email,
                password,
                confirm_password,
            )

            print(result[1])

        elif choice == "0":
            return None
        else:
            print("Invalid option.")


def registration_menu(current_user):
    """Menu for admins to approve and reject new registers"""

    # Ensures only admins can access this option.
    if not permission_check(current_user, "approve_registration"):
        print("Access denied.")
        return
    print("\n| Pending Registrations |")

    # Displays the details of any pending registrations.
    pending = False
    for user in users:
        if user.get('status') == "pending":
            print(user['username'], user['email'])
            pending = True

    if not pending:
        print("There are no pending registrations.")
        return

    username = input("Enter the username:")
    decision = input("Approve/Reject?")
    result = registration_approval(users, current_user, username, decision)
    print(result[1])


def find_account_menu(current_user):
    """A Menu for admins to search employees"""

    if not permission_check(current_user, "search_users"):
        print("Access denied.")
        return
    print("\n| Search Employees |")
    keyword = input("Enter the username or email:")
    found, results = find_account(users, current_user, keyword)

    if not found:
        print(results)
        return
    if not results:
        print("No results")
        return

    for user in results:
        print(user['username'],
              user['email'],
              user['role'],
              user['status'])


def account_access_menu(current_user):
    """Menu which allows admins to suspend an account or re-enable a suspended account"""
    if not permission_check(current_user, "modify_access"):
        print("Access denied.")
        return
    print("\n| Manage Account Access |")
    username = input("Enter the username: ")
    modify_access = input("Suspend or Enable? ")
    result = account_access(users, current_user, username, modify_access)
    print(result[1])