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


