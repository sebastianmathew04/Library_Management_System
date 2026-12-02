"""
=============================================================================
           📚 LIBRARY MANAGEMENT SYSTEM - MAIN INTERACTION DRIVER
=============================================================================
A comprehensive Library Management System using Python and MySQL.
Provides complete CRUD operations for Books and Members, Issue & Return logic,
Multi-criteria Search, and Reports.
"""
import sys
import os
import getpass

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from database.config import load_config, save_config
from database.db_connection import get_connection, test_connection, init_database
from modules.book_management import (
    add_book, view_all_books, get_book_by_id, update_book, delete_book
)
from modules.member_management import (
    register_member, view_all_members, get_member_by_id, update_member, delete_member
)
from modules.issue_return import (
    issue_book, return_book, get_issued_books
)
from modules.search import (
    search_books, search_members
)
from modules.reports import (
    get_all_books_report, get_members_report, get_issued_books_report, get_dashboard_summary
)

def print_banner():
    banner = """
╔══════════════════════════════════════════════════════════════════════╗
║                                                                      ║
║                 📚  LIBRARY MANAGEMENT SYSTEM                        ║
║                     Python + MySQL Project                           ║
║                                                                      ║
╚══════════════════════════════════════════════════════════════════════╝
"""
    print(banner)

def print_separator(char="─", length=70):
    print(char * length)

def prompt_positive_int(prompt_text, default=None):
    """Prompt user for a positive integer with validation."""
    while True:
        val = input(prompt_text).strip()
        if not val and default is not None:
            return default
        if val.isdigit() and int(val) > 0:
            return int(val)
        print("  ❌ Please enter a valid positive whole number.")

def format_table(headers, rows, widths=None):
    """Simple clean ASCII table formatter."""
    if not rows:
        print("  (No records found)")
        return

    if not widths:
        widths = [len(h) for h in headers]
        for row in rows:
            for i, val in enumerate(row):
                widths[i] = max(widths[i], len(str(val) if val is not None else "-"))

    # Add padding
    widths = [w + 2 for w in widths]

    header_line = " | ".join(f"{h:<{widths[i]}}" for i, h in enumerate(headers))
    sep_line = "-+-".join("-" * widths[i] for i in range(len(headers)))

    print(header_line)
    print(sep_line)
    for row in rows:
        row_line = " | ".join(f"{str(val if val is not None else '-'):<{widths[i]}}" for i, val in enumerate(row))
        print(row_line)

# =============================================================================
# BOOK MANAGEMENT UI
# =============================================================================
def book_management_menu():
    while True:
        print("\n" + "═" * 40)
        print("       📖 BOOK MANAGEMENT (CRUD)")
        print("═" * 40)
        print(" [1] Add New Book (Create)")
        print(" [2] View All Books (Read)")
        print(" [3] Update Book Details (Update)")
        print(" [4] Delete a Book (Delete)")
        print(" [0] Back to Main Menu")
        print("═" * 40)

        choice = input("Select an option (0-4): ").strip()
        if choice == "1":
            print("\n--- ➕ Add New Book ---")
            title = input("Enter Book Title: ").strip()
            author = input("Enter Author Name: ").strip()
            category = input("Enter Category (e.g. Science, Fiction, History): ").strip()
            quantity = prompt_positive_int("Enter Total Copies Quantity: ")
            
            success, msg = add_book(title, author, category, quantity)
            print(f"\n{'  ✅ ' if success else '  ❌ '}{msg}")

        elif choice == "2":
            print("\n--- 📚 All Books in Catalog ---")
            success, books = view_all_books()
            if success:
                headers = ["ID", "Title", "Author", "Category", "Total", "Available"]
                rows = [[b["book_id"], b["title"], b["author"], b["category"], b["total_quantity"], b["available_quantity"]] for b in books]
                format_table(headers, rows)
            else:
                print(f"  ❌ {books}")

        elif choice == "3":
            print("\n--- ✏️ Update Book Details ---")
            book_id = prompt_positive_int("Enter Book ID to update: ")
            success, book = get_book_by_id(book_id)
            if not success:
                print(f"  ❌ {book}")
                continue

            print(f"Current Title: {book['title']}")
            title = input("Enter new title (press Enter to keep unchanged): ").strip()
            print(f"Current Author: {book['author']}")
            author = input("Enter new author (press Enter to keep unchanged): ").strip()
            print(f"Current Category: {book['category']}")
            category = input("Enter new category (press Enter to keep unchanged): ").strip()
            print(f"Current Total Quantity: {book['total_quantity']} (Available: {book['available_quantity']})")
            qty_input = input("Enter new total quantity (press Enter to keep unchanged): ").strip()
            
            new_qty = int(qty_input) if qty_input.isdigit() else None
            success, msg = update_book(
                book_id,
                title if title else None,
                author if author else None,
                category if category else None,
                new_qty
            )
            print(f"\n{'  ✅ ' if success else '  ❌ '}{msg}")

        elif choice == "4":
            print("\n--- 🗑️ Delete Book ---")
            book_id = prompt_positive_int("Enter Book ID to delete: ")
            success, book = get_book_by_id(book_id)
            if not success:
                print(f"  ❌ {book}")
                continue

            confirm = input(f"Are you sure you want to delete '{book['title']}' (ID: {book_id})? (y/N): ").strip().lower()
            if confirm == "y":
                success, msg = delete_book(book_id)
                print(f"\n{'  ✅ ' if success else '  ❌ '}{msg}")
            else:
                print("  Cancelled deletion.")

        elif choice == "0":
            break
        else:
            print("  ❌ Invalid option. Please select 0-4.")

# =============================================================================
# MEMBER MANAGEMENT UI
# =============================================================================
def member_management_menu():
    while True:
        print("\n" + "═" * 40)
        print("      👥 MEMBER MANAGEMENT (CRUD)")
        print("═" * 40)
        print(" [1] Register New Member (Create)")
        print(" [2] View All Members (Read)")
        print(" [3] Update Member Details (Update)")
        print(" [4] Delete Member (Delete)")
        print(" [0] Back to Main Menu")
        print("═" * 40)

        choice = input("Select an option (0-4): ").strip()
        if choice == "1":
            print("\n--- ➕ Register New Member ---")
            name = input("Enter Member Full Name: ").strip()
            email = input("Enter Member Email: ").strip()
            phone = input("Enter Phone Number: ").strip()

            success, msg = register_member(name, email, phone)
            print(f"\n{'  ✅ ' if success else '  ❌ '}{msg}")

        elif choice == "2":
            print("\n--- 👥 All Registered Members ---")
            success, members = view_all_members()
            if success:
                headers = ["ID", "Name", "Email", "Phone", "Joined Date"]
                rows = [[m["member_id"], m["name"], m["email"], m["phone"], m["membership_date"]] for m in members]
                format_table(headers, rows)
            else:
                print(f"  ❌ {members}")

        elif choice == "3":
            print("\n--- ✏️ Update Member Details ---")
            member_id = prompt_positive_int("Enter Member ID to update: ")
            success, member = get_member_by_id(member_id)
            if not success:
                print(f"  ❌ {member}")
                continue

            print(f"Current Name: {member['name']}")
            name = input("Enter new name (press Enter to keep unchanged): ").strip()
            print(f"Current Email: {member['email']}")
            email = input("Enter new email (press Enter to keep unchanged): ").strip()
            print(f"Current Phone: {member['phone']}")
            phone = input("Enter new phone (press Enter to keep unchanged): ").strip()

            success, msg = update_member(
                member_id,
                name if name else None,
                email if email else None,
                phone if phone else None
            )
            print(f"\n{'  ✅ ' if success else '  ❌ '}{msg}")

        elif choice == "4":
            print("\n--- 🗑️ Delete Member ---")
            member_id = prompt_positive_int("Enter Member ID to delete: ")
            success, member = get_member_by_id(member_id)
            if not success:
                print(f"  ❌ {member}")
                continue

            confirm = input(f"Are you sure you want to delete '{member['name']}' (ID: {member_id})? (y/N): ").strip().lower()
            if confirm == "y":
                success, msg = delete_member(member_id)
                print(f"\n{'  ✅ ' if success else '  ❌ '}{msg}")
            else:
                print("  Cancelled deletion.")

        elif choice == "0":
            break
        else:
            print("  ❌ Invalid option. Please select 0-4.")

# =============================================================================
# ISSUE & RETURN UI
# =============================================================================
def issue_book_flow():
    print("\n--- 📤 Issue Book to Member ---")
    book_id = prompt_positive_int("Enter Book ID: ")
    member_id = prompt_positive_int("Enter Member ID: ")

    success, msg = issue_book(book_id, member_id)
    print(f"\n{'  ✅ ' if success else '  ❌ '}{msg}")

def return_book_flow():
    print("\n--- 📥 Return an Issued Book ---")
    print("Fetching active book issues...")
    success, active_issues = get_issued_books(active_only=True)
    if success and active_issues:
        print("\nCurrently Active Loans:")
        headers = ["Tx ID", "Book ID", "Title", "Member ID", "Member Name", "Issue Date"]
        rows = [
            [r["issue_id"], r["book_id"], r["book_title"], r["member_id"], r["member_name"], r["issue_date"]]
            for r in active_issues
        ]
        format_table(headers, rows)
    else:
        print("  (No books are currently issued)")

    issue_id = prompt_positive_int("\nEnter Transaction / Issue ID to return: ")
    success, msg = return_book(issue_id)
    print(f"\n{'  ✅ ' if success else '  ❌ '}{msg}")

# =============================================================================
# SEARCH UI
# =============================================================================
def search_menu():
    while True:
        print("\n" + "═" * 40)
        print("            🔍 SEARCH CATALOG")
        print("═" * 40)
        print(" [1] Search Books by Title")
        print(" [2] Search Books by Author")
        print(" [3] Search Books by Category")
        print(" [4] Search Books (All Fields)")
        print(" [5] Search Members by Name / Email / Phone")
        print(" [0] Back to Main Menu")
        print("═" * 40)

        choice = input("Select an option (0-5): ").strip()
        if choice in ("1", "2", "3", "4"):
            types = {"1": "title", "2": "author", "3": "category", "4": "all"}
            criterion = types[choice]
            query = input(f"Enter search keyword for book {criterion}: ").strip()
            success, results = search_books(criterion, query)
            if success:
                print(f"\nFound {len(results)} matching book(s):")
                headers = ["ID", "Title", "Author", "Category", "Available / Total"]
                rows = [[b["book_id"], b["title"], b["author"], b["category"], f"{b['available_quantity']}/{b['total_quantity']}"] for b in results]
                format_table(headers, rows)
            else:
                print(f"  ❌ {results}")

        elif choice == "5":
            query = input("Enter search query for member (Name/Email/Phone): ").strip()
            success, results = search_members(query)
            if success:
                print(f"\nFound {len(results)} matching member(s):")
                headers = ["ID", "Name", "Email", "Phone", "Joined Date"]
                rows = [[m["member_id"], m["name"], m["email"], m["phone"], m["membership_date"]] for m in results]
                format_table(headers, rows)
            else:
                print(f"  ❌ {results}")

        elif choice == "0":
            break
        else:
            print("  ❌ Invalid option. Please select 0-5.")

# =============================================================================
# REPORTS UI
# =============================================================================
def reports_menu():
    while True:
        print("\n" + "═" * 40)
        print("         📊 REPORTS & ANALYTICS")
        print("═" * 40)
        print(" [1] Complete Book Inventory Report")
        print(" [2] Member Borrowing Overview")
        print(" [3] Currently Issued Books Report")
        print(" [4] Full Transaction History (Issued & Returned)")
        print(" [5] Library Summary Dashboard")
        print(" [0] Back to Main Menu")
        print("═" * 40)

        choice = input("Select an option (0-5): ").strip()
        if choice == "1":
            print("\n--- 📚 Complete Book Inventory Report ---")
            success, books = get_all_books_report()
            if success:
                headers = ["ID", "Title", "Author", "Category", "Total", "Issued", "Available"]
                rows = [
                    [b["book_id"], b["title"], b["author"], b["category"], b["total_quantity"], b["issued_count"], b["available_quantity"]]
                    for b in books
                ]
                format_table(headers, rows)
            else:
                print(f"  ❌ {books}")

        elif choice == "2":
            print("\n--- 👥 Member Borrowing Overview ---")
            success, members = get_members_report()
            if success:
                headers = ["ID", "Name", "Email", "Phone", "Active Loans", "Lifetime Borrows"]
                rows = [
                    [m["member_id"], m["name"], m["email"], m["phone"], m["active_borrows"], m["total_borrows_history"]]
                    for m in members
                ]
                format_table(headers, rows)
            else:
                print(f"  ❌ {members}")

        elif choice == "3":
            print("\n--- 📤 Currently Issued Books ---")
            success, issued = get_issued_books_report(status_filter="Issued")
            if success:
                headers = ["Tx ID", "Book Title", "Member Name", "Phone", "Issue Date", "Days Held"]
                rows = [
                    [i["issue_id"], i["book_title"], i["member_name"], i["member_phone"], i["issue_date"], i["days_issued"]]
                    for i in issued
                ]
                format_table(headers, rows)
            else:
                print(f"  ❌ {issued}")

        elif choice == "4":
            print("\n--- 📜 Full Transaction History ---")
            success, history = get_issued_books_report(status_filter="All")
            if success:
                headers = ["Tx ID", "Book Title", "Member Name", "Issue Date", "Return Date", "Status"]
                rows = [
                    [h["issue_id"], h["book_title"], h["member_name"], h["issue_date"], h["return_date"], h["status"]]
                    for h in history
                ]
                format_table(headers, rows)
            else:
                print(f"  ❌ {history}")

        elif choice == "5":
            print("\n--- 📊 Library Summary Dashboard ---")
            success, stats = get_dashboard_summary()
            if success:
                print("+" + "-"*45 + "+")
                print(f"| Total Unique Book Titles:       {stats['unique_titles']:<10} |")
                print(f"| Total Physical Book Copies:     {stats['total_copies']:<10} |")
                print(f"| Books Available on Shelf:       {stats['available_copies']:<10} |")
                print(f"| Books Currently Borrowed:       {stats['issued_copies']:<10} |")
                print("+" + "-"*45 + "+")
                print(f"| Total Registered Members:       {stats['total_members']:<10} |")
                print(f"| Total Borrow Transactions:      {stats['total_transactions']:<10} |")
                print(f"| Active Unreturned Loans:        {stats['active_issues']:<10} |")
                print(f"| Completed Returns:              {stats['completed_returns']:<10} |")
                print("+" + "-"*45 + "+")
            else:
                print(f"  ❌ {stats}")

        elif choice == "0":
            break
        else:
            print("  ❌ Invalid option. Please select 0-5.")

# =============================================================================
# SETTINGS & DB INITIALIZATION UI
# =============================================================================
def database_settings_menu():
    while True:
        cfg = load_config()
        print("\n" + "═" * 40)
        print("     ⚙️ DATABASE SETTINGS & STATUS")
        print("═" * 40)
        print(f" Host:     {cfg['host']}:{cfg['port']}")
        print(f" User:     {cfg['user']}")
        print(f" Password: {'*' * len(cfg['password']) if cfg['password'] else '(None)'}")
        print(f" Database: {cfg['database']}")
        print("─" * 40)
        print(" [1] Test MySQL Connection")
        print(" [2] Initialize / Create Database & Tables")
        print(" [3] Update Database Credentials")
        print(" [4] Seed Sample Demonstration Data")
        print(" [0] Back to Main Menu")
        print("═" * 40)

        choice = input("Select an option (0-4): ").strip()
        if choice == "1":
            print("\nTesting connection...")
            ok, ver = test_connection()
            if ok:
                print(f"  ✅ Successfully connected to MySQL Server! Version: {ver}")
            else:
                print(f"  ❌ Connection failed: {ver}")

        elif choice == "2":
            print("\nInitializing database schema...")
            ok, msg = init_database()
            print(f"{'  ✅ ' if ok else '  ❌ '}{msg}")

        elif choice == "3":
            print("\n--- Update Connection Credentials ---")
            host = input(f"Enter MySQL Host [{cfg['host']}]: ").strip()
            port = input(f"Enter MySQL Port [{cfg['port']}]: ").strip()
            user = input(f"Enter MySQL User [{cfg['user']}]: ").strip()
            pwd = getpass.getpass("Enter MySQL Password: ")
            db = input(f"Enter Database Name [{cfg['database']}]: ").strip()

            save_config(
                host=host if host else None,
                port=int(port) if port.isdigit() else None,
                user=user if user else None,
                password=pwd,
                database=db if db else None
            )
            print("  ✅ Credentials saved to db_config.json.")

        elif choice == "4":
            seed_sample_data()

        elif choice == "0":
            break
        else:
            print("  ❌ Invalid option. Please select 0-4.")

def seed_sample_data():
    """Populate database with sample books and members for initial testing."""
    print("\n--- Seeding Sample Data ---")
    sample_books = [
        ("Clean Code", "Robert C. Martin", "Computer Science", 5),
        ("The Pragmatic Programmer", "Andrew Hunt, David Thomas", "Computer Science", 4),
        ("Introduction to Algorithms (CLRS)", "Thomas H. Cormen", "Algorithms", 3),
        ("Design Patterns", "Erich Gamma et al.", "Software Engineering", 3),
        ("Python Crash Course", "Eric Matthes", "Programming", 6),
        ("To Kill a Mockingbird", "Harper Lee", "Classic Literature", 4),
        ("1984", "George Orwell", "Dystopian Fiction", 5),
    ]

    sample_members = [
        ("Alice Johnson", "alice@example.com", "+1-555-0101"),
        ("Bob Smith", "bob@example.com", "+1-555-0102"),
        ("Charlie Davis", "charlie@example.com", "+1-555-0103"),
        ("Diana Prince", "diana@example.com", "+1-555-0104"),
    ]

    for b in sample_books:
        add_book(b[0], b[1], b[2], b[3])

    for m in sample_members:
        register_member(m[0], m[1], m[2])

    print("  ✅ Sample books and members loaded successfully!")

# =============================================================================
# MAIN ENTRY POINT
# =============================================================================
def main():
    print_banner()

    # Initial connection check
    ok, _ = test_connection()
    if not ok:
        print("\n⚠️  Could not connect to MySQL Server with saved configuration.")
        print("Let's configure your MySQL credentials now.\n")
        cfg = load_config()
        host = input(f"MySQL Host [{cfg['host']}]: ").strip() or cfg['host']
        user = input(f"MySQL User [{cfg['user']}]: ").strip() or cfg['user']
        pwd = getpass.getpass(f"MySQL Password for user '{user}': ")
        save_config(host=host, user=user, password=pwd)

        ok, err = test_connection()
        if not ok:
            print(f"\n❌ Connection still failed: {err}")
            print("You can adjust credentials inside option [7] Database Settings.\n")
        else:
            print("✅ Successfully connected! Initializing database schema...")
            init_database()
    else:
        # Check and initialize database automatically if needed
        init_database()

    while True:
        print("\n" + "╔" + "═" * 46 + "╗")
        print("║                 MAIN MENU                    ║")
        print("╠" + "═" * 46 + "╣")
        print("║  [1] 📖 Book Management (CRUD)               ║")
        print("║  [2] 👥 Member Management (CRUD)             ║")
        print("║  [3] 📤 Issue Book to Member                 ║")
        print("║  [4] 📥 Return Book                          ║")
        print("║  [5] 🔍 Search Books & Members               ║")
        print("║  [6] 📊 Reports & Summary Dashboard          ║")
        print("║  [7] ⚙️  Database Settings & Connection      ║")
        print("║  [0] 🚪 Exit Application                     ║")
        print("╚" + "═" * 46 + "╝")

        choice = input("Enter your choice (0-7): ").strip()
        if choice == "1":
            book_management_menu()
        elif choice == "2":
            member_management_menu()
        elif choice == "3":
            issue_book_flow()
        elif choice == "4":
            return_book_flow()
        elif choice == "5":
            search_menu()
        elif choice == "6":
            reports_menu()
        elif choice == "7":
            database_settings_menu()
        elif choice == "0":
            print("\nThank you for using the Library Management System. Goodbye! 👋\n")
            sys.exit(0)
        else:
            print("❌ Invalid selection. Please enter a number between 0 and 7.")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\nOperation cancelled by user. Exiting...")
        sys.exit(0)
