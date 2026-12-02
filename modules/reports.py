"""
Reports Module.
Generates comprehensive reports and summaries for the Library Management System:
- View all books with availability stats
- View all registered members
- View currently issued books (active borrows)
- View library dashboard analytics summary
"""
from database.db_connection import get_connection

def get_all_books_report():
    """Retrieve full book inventory with stock and issue metrics."""
    conn = get_connection()
    try:
        with conn.cursor() as cursor:
            query = """
                SELECT b.book_id, b.title, b.author, b.category,
                       b.total_quantity, b.available_quantity,
                       (b.total_quantity - b.available_quantity) AS issued_count
                FROM books b
                ORDER BY b.book_id ASC;
            """
            cursor.execute(query)
            return True, cursor.fetchall()
    except Exception as e:
        return False, f"Failed to generate books report: {e}"
    finally:
        conn.close()

def get_members_report():
    """Retrieve all members with their active borrowed books count."""
    conn = get_connection()
    try:
        with conn.cursor() as cursor:
            query = """
                SELECT m.member_id, m.name, m.email, m.phone, m.membership_date,
                       COUNT(CASE WHEN ib.status = 'Issued' THEN 1 END) AS active_borrows,
                       COUNT(ib.issue_id) AS total_borrows_history
                FROM members m
                LEFT JOIN issued_books ib ON m.member_id = ib.member_id
                GROUP BY m.member_id, m.name, m.email, m.phone, m.membership_date
                ORDER BY m.member_id ASC;
            """
            cursor.execute(query)
            return True, cursor.fetchall()
    except Exception as e:
        return False, f"Failed to generate members report: {e}"
    finally:
        conn.close()

def get_issued_books_report(status_filter: str = "Issued"):
    """
    Retrieve report on issued books.
    status_filter can be 'Issued', 'Returned', or 'All'.
    """
    conn = get_connection()
    try:
        with conn.cursor() as cursor:
            query = """
                SELECT ib.issue_id, ib.book_id, b.title AS book_title, b.category,
                       ib.member_id, m.name AS member_name, m.phone AS member_phone,
                       ib.issue_date, ib.return_date, ib.status,
                       DATEDIFF(CURDATE(), ib.issue_date) AS days_issued
                FROM issued_books ib
                JOIN books b ON ib.book_id = b.book_id
                JOIN members m ON ib.member_id = m.member_id
            """
            if status_filter in ("Issued", "Returned"):
                query += f" WHERE ib.status = '{status_filter}'"
            query += " ORDER BY ib.issue_id DESC;"

            cursor.execute(query)
            return True, cursor.fetchall()
    except Exception as e:
        return False, f"Failed to generate issued books report: {e}"
    finally:
        conn.close()

def get_dashboard_summary():
    """Generate high-level library statistics summary."""
    conn = get_connection()
    try:
        with conn.cursor() as cursor:
            # Books stats
            cursor.execute("""
                SELECT 
                    COUNT(*) AS total_unique_titles,
                    COALESCE(SUM(total_quantity), 0) AS total_copies,
                    COALESCE(SUM(available_quantity), 0) AS available_copies,
                    COALESCE(SUM(total_quantity - available_quantity), 0) AS issued_copies
                FROM books;
            """)
            book_stats = cursor.fetchone()

            # Member stats
            cursor.execute("SELECT COUNT(*) AS total_members FROM members;")
            member_stats = cursor.fetchone()

            # Issue transaction stats
            cursor.execute("""
                SELECT 
                    COUNT(*) AS total_transactions,
                    SUM(CASE WHEN status = 'Issued' THEN 1 ELSE 0 END) AS active_issues,
                    SUM(CASE WHEN status = 'Returned' THEN 1 ELSE 0 END) AS completed_returns
                FROM issued_books;
            """)
            issue_stats = cursor.fetchone()

            summary = {
                "unique_titles": book_stats["total_unique_titles"],
                "total_copies": book_stats["total_copies"],
                "available_copies": book_stats["available_copies"],
                "issued_copies": book_stats["issued_copies"],
                "total_members": member_stats["total_members"],
                "total_transactions": issue_stats["total_transactions"],
                "active_issues": issue_stats["active_issues"],
                "completed_returns": issue_stats["completed_returns"]
            }
            return True, summary
    except Exception as e:
        return False, f"Failed to load summary: {e}"
    finally:
        conn.close()
