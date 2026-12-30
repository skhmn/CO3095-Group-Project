"""Stock Control System, main menu."""

from stock_control.supplier_menu import supplier_menu
from stock_control.product_menu import product_menu


def main() -> None:
    """Show the main menu until the user exits."""
    while True:
        print("\n| Stock Control System |")
        print("1. Suppliers")
        print("2. Products and stock")
        print("0. Exit")
        option = input("Choose an option: ")
        if option == "1":
            supplier_menu()
        elif option == "2":
            product_menu()
        elif option == "0":
            print("You leave stock control system")
            break
        else:
            print("Invalid option")


if __name__ == "__main__":
    main()
