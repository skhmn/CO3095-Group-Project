from datetime import datetime
import csv

def log_event(action, product, details, user="None", before = "N/A", after ="N/A") -> None:
    """Logs an event based on actions taken on products.
    For example: "STOCK_REMOVED" "Keyboard" "Removed 5 unites" as parameters."""

    # Get current date and time
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    # Format the entry
    log_entry = (
        f"[{timestamp}] {action} | {product} | {details} | "
        f"{user} | {before} | {after}\n"
    )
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

        for i, logs in enumerate(logs, start=1):
            print(f"{i}. {logs.strip()}")

        print("\n**************************************\n")

    except FileNotFoundError:
        print("No logs found.")

def search_audit_logs() -> None:
    # Take input for search term
    query = input("Enter an action, product, date, or other key term:").strip()

    # Prevent empty search
    if not query:
        print("Please enter a search term.")
        return

    try:
        with open("log.txt", "r", encoding = "utf-8") as file:
            logs = file.readlines()

        # Find matching entries
        matching = []
        for log in logs:
            if query.lower() in log.lower():
                matching.append(log.strip())

        if matching:
            print("\n********* SEARCH RESULTS ***********\n")
            for log in matching:
                print(log)

            print(f"\nTotal events found: {len(matching)}")

            print("\n************************************\n")

        else:
            print("No results found.")

    except FileNotFoundError:
        print("No log file found.")


def filter_audit_logs() -> None:

    # Ask user which event type to filter
    event_search = input("Enter event type (STOCK_ADDED, STOCK_REMOVED, etc.").strip().upper()

    if not event_search:
        print("Please enter a search term.")
        return

    try:
        with open("log.txt", "r", encoding = "utf-8") as file:
            logs = file.readlines()

        matching = []

        # Get event type from every log
        for log in logs:
            sections = log.strip().split("|", 2)

            if len(sections) != 3:
                continue

            # Remove timestamp so action is first
            action = sections[0].split("] ", 1)
            if len(action) != 2:
                continue

            logged_event_type = action[1].strip().upper()

            # Check types
            if logged_event_type == event_search:
                matching.append(log.strip())

        # Display filtered records
        if matching:
            print ("\n***************** SEARCH RESULTS *****************\n")

            for log in matching:
                print(log)

            print(f"\nTotal events found: {len(matching)}")
            print("\n***************************************************\n")

        else:
            print(f"No results found for event type {event_search}.")

    except FileNotFoundError:
        print("No log file found.")


def view_audit_details():

    try:
        with open("log.txt", "r", encoding = "utf-8") as file:
            logs = [line.strip() for line in file if line.strip()]

        if not logs:
            print("No audit logs available.")
            return

        # Display numbered audit entries
        print("\n***************** SELECT AUDIT ENTRY *****************")

        for index, log in enumerate(logs, start=1):
            print(f"{index}. {log}")

        # User selects an entry
        try:
            select = int(input("\nEnter entry number: "))
        except ValueError:
            print("Invalid entry, please enter a valid number")
            return

        if select < 1 or select > len(logs):
            print("Invalid entry, please enter a valid number")
            return

        # Get entry
        selected_log = logs[select-1]

        # Split timestamp from information
        timestamp_split = selected_log.split("] ", 1)

        if len(timestamp_split) != 2:
            print("Invalid audit log format")
            return
        timestamp = timestamp_split[0].replace("[", "", 1)

        # Get other fields
        fields = timestamp_split[1].split(" | ", 5)

        if len(fields) != 6:
            print("Audit missing details")
            return

        action, product, details, user, before, after = fields

        # Display full audit
        print("\n***************** ENTRY DETAILS *****************\n")

        print(f"Date/Time:    {timestamp}")
        print(f"User:         {user}")
        print(f"Event Type:   {action}")
        print(f"Product:      {product}")
        print(f"Description:  {details}")
        print(f"Before Value: {before}")
        print(f"After Value:  {after}")

        print("")

    except FileNotFoundError:
        print("No log file found.")
        print("*************************************************")

def generate_audit_report():
    start = input("Enter start date (YYYY-MM-DD): ").strip()
    end = input("Enter end date (YYYY-MM-DD): ").strip()

    # Validate dates

    try:
        start_date = datetime.strptime(start, "%Y-%m-%d").date()
        end_date = datetime.strptime(end, "%Y-%m-%d").date()

    except ValueError:
        print("Invalid date, please enter a valid date")
        return

    if start_date > end_date:
        print("Invalid date, please enter a valid date")
        return

    try:
        with open("log.txt", "r", encoding = "utf-8") as file:
            logs = file.readlines()

    except FileNotFoundError:
        print("No log file found.")
        return

    matching = []
    event_counts = {}

    # examine each entry

    for log in logs:
        try:
            # grab timestamp
            timestamp_text = log.split("]")[0].replace("[","")

            log_date = datetime.strptime(timestamp_text, "%Y-%m-%d %H:%M:%S").date()

            # Check entry is within date range
            if start_date <= log_date <= end_date:
                matching.append(log.strip())

                #extract event type
                event_type = log.split("] ", 1)[1].split(" | ",1)[0]

                #count events by type
                event_counts[event_type] = (event_counts.get(event_type, 0) + 1)
        except (ValueError, IndexError):
            continue

    # generate report

    print("\n********** AUDIT REPORT **********")
    print(f"\nStart Date:    {start_date}")
    print(f"End Date:    {end_date}")

    print(f"\nTotal Events: {len(matching)}")
    print(f"Events by Type:")

    if event_counts:
        for event_type, count in sorted(event_counts.items()):
            print(f"{event_type}: {count}")
    else:
        print("No events found.")

    print("\n********** AUDIT RECORDS **********\n")

    for log in matching:
        print(log)

    print("******************************")


def export_audit_logs() -> None:
    try:
        with open("log.txt", "r", encoding = "utf-8") as file:
            logs = file.readlines()

    except FileNotFoundError:
        print("No log file found.")
        return

    if not logs:
        print("No audit logs available to export")
        return

    csv_filename = "stock_logs.csv"

    # Create CSV file

    with open(csv_filename, "w", newline="", encoding = "utf-8") as file:
        writer = csv.writer(file)

        # column headings
        writer.writerow([
            "Timestamp",
            "Event Type",
            "Product",
            "Details",
            "User",
            "Before",
            "After",
        ])

        for log in logs:
            try:
                timestamp, remaining = log.strip().split("] ", 1)
                timestamp = timestamp.replace("[", "", 1)

                fields = remaining.split(" | ", 5)

                # handling for older logs, incase they remain with fewer fields
                if len(fields) == 3:
                    fields.extend(["Unknown", "N/A", "N/A"])

                # Skip logs with incorrect formatting
                if len(fields) != 6:
                    continue

                # Write to CSV
                writer.writerow([timestamp] + fields)
            except ValueError:
                continue

        print(f"Audit logs successfully exported to {csv_filename}")

def detect_suspicious_activity():

    try:
        with open("log.txt", "r", encoding="utf-8") as file:
            logs = file.readlines()

    except FileNotFoundError:
        print("No audit log file found.")
        return

    flagged_logs = []

    for log in logs:

        try:
            # Separate timestamp from remaining fields
            timestamp, remaining = log.strip().split("] ", 1)

            # Extract audit information
            fields = remaining.split(" | ", 5)

            if len(fields) != 6:
                continue

            action, product, details, user, before, after = fields

            # Only examine quantity updates
            if action != "EDIT_PRODUCT":
                continue

            if "quantity" not in details.lower():
                continue

            # Convert values to numbers
            before_quantity = float(before)
            after_quantity = float(after)

            # Calculate quantity reduction
            reduction = before_quantity - after_quantity

            # Flag unusually large reductions
            if reduction > 100:

                flagged_logs.append({
                    "log": log.strip(),
                    "reason": f"Stock reduced by {reduction:g} units"
                })

        except (ValueError, IndexError):
            continue

    # Display suspicious activity
    print("\n========== SUSPICIOUS ACTIVITY ==========\n")

    if flagged_logs:

        for index, entry in enumerate(flagged_logs, start=1):

            print(f"Flag {index}")
            print(f"Reason: {entry['reason']}")
            print(f"Record: {entry['log']}\n")

        print(f"Total flagged records: {len(flagged_logs)}")

    else:
        print("No suspicious activity detected.")

    print("\n========================================\n")

"""Example cases, used for testing

log_event("STOCK_ADDED", "Keyboard", "Added 20 units")
log_event("STOCK_REMOVED", "Mouse", "Removed 5 units")

view_audit_logs()

search_audit_logs()
filter_audit_logs()
view_audit_details()"""
