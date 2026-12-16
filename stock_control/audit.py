from datetime import datetime

def log_event(action, product, details) -> None:
    """Logs an event based on actions taken on products.
    For example: "STOCK_REMOVED" "Keyboard" "Removed 5 unites" as parameters."""

    # Get current date and time
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    # Format the entry
    log_entry = f"[{timestamp}] {action} | {product} | {details} \n"

    # Append entry to the log file
    with open("log.txt", "a", encoding = "utf-8") as file:
        file.write(log_entry)

def view_audit_logs() -> None:
    try:
        with open("log.txt", "r", encoding = "utf-8") as file:
            logs = file.readlines()

        # Check logs exist
        if not logs:
            print("No logs found.")
            return

        # Display audit logs
        print("\n************* AUDIT LOGS *************\n")

        for log in logs:
            print(log.strip())

        print("\n**************************************\n")

    except FileNotFoundError:
        print("No logs found.")

"""Example cases, used for testing

log_event("STOCK_ADDED", "Keyboard", "Added 20 units")
log_event("STOCK_REMOVED", "Mouse", "Removed 5 units")

view_audit_logs() """