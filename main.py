"""Stock Control System, main menu."""

from stock_control.supplier_menu import supplier_menu
from stock_control.user_menu import login
from stock_control.user_access import permission_check
from stock_control.user_menu import registration_menu
from stock_control.user_menu import find_account_menu
from stock_control.user_menu import account_access_menu


def main() -> None:
    """Show the main menu until the user exits."""

    current_user = login()

    if not current_user:
        return

    while True:
        print("\n| Stock Control System |")
        print("1. Suppliers")

        # Only admins can view this option.
        if permission_check(current_user, "approve_registration"):
            print("2. Manage registrations")
        if permission_check(current_user, "search_users"):
            print("3. Search Employees")
        if permission_check(current_user, "modify_access"):
            print("4. Manage Account access")
        print("0. Exit")
        option = input("Choose an option: ")
        if option == "1":
            supplier_menu(current_user)
        elif option == "2":
            registration_menu(current_user)
        elif option == "3":
            find_account_menu(current_user)
        elif option == "4":
            account_access_menu(current_user)
        elif option == "0":
            print("You leave stock control system")
            break
        else:
            print("Invalid option")


if __name__ == "__main__":
    main()
