"""
Book Management Module.
Implements complete CRUD operations for Books in the Library Management System:
- Create: Add new book
- Read: View all books / get book details
- Update: Edit title, author, category, quantity
- Delete: Remove book record safely
"""
from database.db_connection import get_connection

def add_book(title: str, author: str, category: str, total_quantity: int):
    """
    Add a new book to the library catalog.
    Initializes available_quantity equal to total_quantity.
    """
    if not title or not title.strip():
        return False, "Book title cannot be empty."
    if not author or not author.strip():
        return False, "Author name cannot be empty."
    if not category or not category.strip():
        return False, "Category cannot be empty."
    if total_quantity < 1:
        return False, "Total quantity must be at least 1."

    title = title.strip()
    author = author.strip()
    category = category.strip()

    conn = get_connection()
    try:
        with conn.cursor() as cursor:
            query = """
                INSERT INTO books (title, author, category, total_quantity, available_quantity)
                VALUES (%s, %s, %s, %s, %s);
            """
            cursor.execute(query, (title, author, category, total_quantity, total_quantity))
            book_id = cursor.lastrowid
        conn.commit()
        return True, f"Book '{title}' successfully added with Book ID: {book_id}."
    except Exception as e:
        conn.rollback()
        return False, f"Failed to add book: {e}"
    finally:
        conn.close()

def view_all_books():
    """Retrieve all books from the database."""
    conn = get_connection()
    try:
        with conn.cursor() as cursor:
            query = """
                SELECT book_id, title, author, category, total_quantity, available_quantity, created_at
                FROM books
                ORDER BY book_id ASC;
            """
            cursor.execute(query)
            books = cursor.fetchall()
            return True, books
    except Exception as e:
        return False, f"Failed to retrieve books: {e}"
    finally:
        conn.close()

def get_book_by_id(book_id: int):
    """Fetch details of a single book by its ID."""
    conn = get_connection()
    try:
        with conn.cursor() as cursor:
            query = "SELECT * FROM books WHERE book_id = %s;"
            cursor.execute(query, (book_id,))
            book = cursor.fetchone()
            if book:
                return True, book
            return False, f"Book with ID {book_id} not found."
    except Exception as e:
        return False, f"Error fetching book: {e}"
    finally:
        conn.close()

def update_book(book_id: int, title: str = None, author: str = None, category: str = None, total_quantity: int = None):
    """
    Update book details.
    When updating total_quantity, verifies that it does not fall below currently issued copies.
    """
    conn = get_connection()
    try:
        with conn.cursor() as cursor:
            # Check if book exists
            cursor.execute("SELECT * FROM books WHERE book_id = %s;", (book_id,))
            existing = cursor.fetchone()
            if not existing:
                return False, f"Book with ID {book_id} does not exist."

            new_title = title.strip() if title and title.strip() else existing["title"]
            new_author = author.strip() if author and author.strip() else existing["author"]
            new_category = category.strip() if category and category.strip() else existing["category"]
            
            # Calculate quantity adjustments
            old_total = existing["total_quantity"]
            old_available = existing["available_quantity"]
            currently_issued = old_total - old_available

            if total_quantity is not None:
                if total_quantity < 1:
                    return False, "Total quantity must be at least 1."
                if total_quantity < currently_issued:
                    return False, (
                        f"Cannot reduce total quantity to {total_quantity}. "
                        f"There are currently {currently_issued} copies issued to members."
                    )
                new_total = total_quantity
                new_available = new_total - currently_issued
            else:
                new_total = old_total
                new_available = old_available

            update_query = """
                UPDATE books
                SET title = %s, author = %s, category = %s, total_quantity = %s, available_quantity = %s
                WHERE book_id = %s;
            """
            cursor.execute(update_query, (new_title, new_author, new_category, new_total, new_available, book_id))
        conn.commit()
        return True, f"Book ID {book_id} ('{new_title}') updated successfully."
    except Exception as e:
        conn.rollback()
        return False, f"Failed to update book: {e}"
    finally:
        conn.close()

def delete_book(book_id: int):
    """
    Delete a book record.
    Prevents deletion if there are active unreturned copies issued.
    """
    conn = get_connection()
    try:
        with conn.cursor() as cursor:
            # Check if book exists
            cursor.execute("SELECT title FROM books WHERE book_id = %s;", (book_id,))
            book = cursor.fetchone()
            if not book:
                return False, f"Book with ID {book_id} not found."

            # Check for currently active issues
            cursor.execute(
                "SELECT COUNT(*) AS active_count FROM issued_books WHERE book_id = %s AND status = 'Issued';",
                (book_id,)
            )
            res = cursor.fetchone()
            if res and res["active_count"] > 0:
                return False, (
                    f"Cannot delete Book ID {book_id} ('{book['title']}'): "
                    f"{res['active_count']} copy/copies are currently issued and not returned."
                )

            # Delete historical issued records for this book first if any (to respect referential integrity)
            cursor.execute("DELETE FROM issued_books WHERE book_id = %s;", (book_id,))
            cursor.execute("DELETE FROM books WHERE book_id = %s;", (book_id,))
            
        conn.commit()
        return True, f"Book ID {book_id} ('{book['title']}') and its history deleted successfully."
    except Exception as e:
        conn.rollback()
        return False, f"Failed to delete book: {e}"
    finally:
        conn.close()
