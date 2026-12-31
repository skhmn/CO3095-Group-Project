from stock_control import audit
from stock_control.user_access import permission_check

def audit_menu(current_user):
    while True:
        print("Please enter an option"
              "\n1. View all logs"
              "\n2. Search audit logs by keyword"
              "\n3. Filter audit logs"
              "\n4. View audit details"
              "\n5. Generate audit report"
              "\n6. Export audit logs to CSV"
              "\n0. Back")

        try:
            option = int(input("Enter an option: "))
        except ValueError:
            print("Enter a valid option")
            continue

        if option == 1:
            action = "view_audit_logs"
        elif option == 2:
            action = "search_audit_logs"
        elif option == 3:
            action = "filter_audit_logs"
        elif option == 4:
            action = "view_audit_details"
        elif option == 5:
            action = "generate_audit_report"
        elif option == 6:
            action = "export_audit_logs"
        elif option == 7:
            action = "view_suspicious_logs"
        elif option == 0:
            break
        else:
            print("Invalid option")
            continue

        if not permission_check(current_user, action):
            print("Access denied")
            continue

        if option == 1:
            audit.view_audit_logs()
        elif option == 2:
            audit.search_audit_logs()
        elif option == 3:
            audit.filter_audit_logs()
        elif option == 4:
            audit.view_audit_details()
        elif option == 5:
            audit.generate_audit_report()
        elif option == 6:
            audit.export_audit_logs()
        elif option == 7:
            audit.detect_suspicious_activity()

