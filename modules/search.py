"""
Search Module.
Allows searching books by title, author, or category,
as well as searching members by name, email, or phone.
"""
from database.db_connection import get_connection

def search_books(criterion: str, query: str):
    """
    Search books based on specific criteria:
    - 'title': Search in title
    - 'author': Search in author name
    - 'category': Search in category
    - 'all': Search across title, author, and category
    """
    if not query or not query.strip():
        return False, "Search query cannot be empty."

    search_term = f"%{query.strip()}%"
    conn = get_connection()
    try:
        with conn.cursor() as cursor:
            if criterion == "title":
                sql = "SELECT * FROM books WHERE title LIKE %s ORDER BY book_id ASC;"
                cursor.execute(sql, (search_term,))
            elif criterion == "author":
                sql = "SELECT * FROM books WHERE author LIKE %s ORDER BY book_id ASC;"
                cursor.execute(sql, (search_term,))
            elif criterion == "category":
                sql = "SELECT * FROM books WHERE category LIKE %s ORDER BY book_id ASC;"
                cursor.execute(sql, (search_term,))
            else:  # 'all'
                sql = """
                    SELECT * FROM books
                    WHERE title LIKE %s OR author LIKE %s OR category LIKE %s
                    ORDER BY book_id ASC;
                """
                cursor.execute(sql, (search_term, search_term, search_term))

            results = cursor.fetchall()
            return True, results
    except Exception as e:
        return False, f"Error searching books: {e}"
    finally:
        conn.close()

def search_members(query: str):
    """Search registered members across name, email, or phone."""
    if not query or not query.strip():
        return False, "Search query cannot be empty."

    search_term = f"%{query.strip()}%"
    conn = get_connection()
    try:
        with conn.cursor() as cursor:
            sql = """
                SELECT * FROM members
                WHERE name LIKE %s OR email LIKE %s OR phone LIKE %s
                ORDER BY member_id ASC;
            """
            cursor.execute(sql, (search_term, search_term, search_term))
            results = cursor.fetchall()
            return True, results
    except Exception as e:
        return False, f"Error searching members: {e}"
    finally:
        conn.close()
