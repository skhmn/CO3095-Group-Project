from getpass import getpass

from stock_control.user_access import (users, register_account, authenticate_user)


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
