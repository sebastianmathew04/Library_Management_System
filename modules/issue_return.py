"""
Issue and Return Transactions Module.
Handles:
- Issuing books to registered members
- Returning books and recording return dates
- Automatically updating available book quantities
- Tracking currently issued books
"""
from database.db_connection import get_connection

def issue_book(book_id: int, member_id: int):
    """
    Issue a book to a registered member:
    1. Validates that the member exists.
    2. Validates that the book exists and has available copies (available_quantity > 0).
    3. Prevents duplicate active issues of the same book to the same member.
    4. Creates an issued_books record with status 'Issued' and current date.
    5. Decrements available_quantity by 1 in the books table.
    """
    conn = get_connection()
    try:
        with conn.cursor() as cursor:
            # 1. Validate Member
            cursor.execute("SELECT name, email FROM members WHERE member_id = %s;", (member_id,))
            member = cursor.fetchone()
            if not member:
                return False, f"Member with ID {member_id} does not exist."

            # 2. Validate Book
            cursor.execute("SELECT title, available_quantity FROM books WHERE book_id = %s;", (book_id,))
            book = cursor.fetchone()
            if not book:
                return False, f"Book with ID {book_id} does not exist."

            if book["available_quantity"] <= 0:
                return False, f"Cannot issue: '{book['title']}' is currently out of stock (0 copies available)."

            # 3. Check for existing active issue for this member and book
            cursor.execute(
                "SELECT issue_id FROM issued_books WHERE book_id = %s AND member_id = %s AND status = 'Issued';",
                (book_id, member_id)
            )
            if cursor.fetchone():
                return False, f"Member '{member['name']}' already has an active copy of '{book['title']}'."

            # 4. Insert into issued_books
            insert_query = """
                INSERT INTO issued_books (book_id, member_id, issue_date, status)
                VALUES (%s, %s, CURDATE(), 'Issued');
            """
            cursor.execute(insert_query, (book_id, member_id))
            issue_id = cursor.lastrowid

            # 5. Decrement available_quantity in books
            update_query = """
                UPDATE books
                SET available_quantity = available_quantity - 1
                WHERE book_id = %s;
            """
            cursor.execute(update_query, (book_id,))

        conn.commit()
        return True, (
            f"Book '{book['title']}' (ID: {book_id}) successfully issued to "
            f"'{member['name']}' (ID: {member_id}). Transaction ID: {issue_id}."
        )
    except Exception as e:
        conn.rollback()
        return False, f"Failed to issue book: {e}"
    finally:
        conn.close()

def return_book(issue_id: int):
    """
    Return an issued book:
    1. Validates that the issue record exists and is currently 'Issued'.
    2. Updates return_date to CURDATE() and status to 'Returned'.
    3. Increments available_quantity by 1 in the books table.
    """
    conn = get_connection()
    try:
        with conn.cursor() as cursor:
            # 1. Check issue record
            query = """
                SELECT ib.issue_id, ib.book_id, ib.member_id, ib.issue_date, ib.return_date, ib.status,
                       b.title AS book_title, m.name AS member_name
                FROM issued_books ib
                JOIN books b ON ib.book_id = b.book_id
                JOIN members m ON ib.member_id = m.member_id
                WHERE ib.issue_id = %s;
            """
            cursor.execute(query, (issue_id,))
            record = cursor.fetchone()

            if not record:
                return False, f"Issue record with Transaction ID {issue_id} not found."

            if record["status"] == "Returned":
                return False, f"This book was already returned on {record['return_date']}."

            book_id = record["book_id"]

            # 2. Update issue record
            update_issue_query = """
                UPDATE issued_books
                SET return_date = CURDATE(), status = 'Returned'
                WHERE issue_id = %s;
            """
            cursor.execute(update_issue_query, (issue_id,))

            # 3. Increment available_quantity in books
            update_book_query = """
                UPDATE books
                SET available_quantity = available_quantity + 1
                WHERE book_id = %s;
            """
            cursor.execute(update_book_query, (book_id,))

        conn.commit()
        return True, (
            f"Book '{record['book_title']}' successfully returned by '{record['member_name']}'. "
            f"Available quantity updated."
        )
    except Exception as e:
        conn.rollback()
        return False, f"Failed to return book: {e}"
    finally:
        conn.close()

def get_issued_books(active_only: bool = True):
    """
    Retrieve list of issued books.
    If active_only is True, retrieves only currently unreturned books.
    """
    conn = get_connection()
    try:
        with conn.cursor() as cursor:
            query = """
                SELECT ib.issue_id, ib.book_id, b.title AS book_title,
                       ib.member_id, m.name AS member_name, m.phone AS member_phone,
                       ib.issue_date, ib.return_date, ib.status
                FROM issued_books ib
                JOIN books b ON ib.book_id = b.book_id
                JOIN members m ON ib.member_id = m.member_id
            """
            if active_only:
                query += " WHERE ib.status = 'Issued'"
            query += " ORDER BY ib.issue_id DESC;"

            cursor.execute(query)
            records = cursor.fetchall()
            return True, records
    except Exception as e:
        return False, f"Failed to fetch issued books: {e}"
    finally:
        conn.close()
