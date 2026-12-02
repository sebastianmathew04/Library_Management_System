"""
Member Management Module.
Implements complete CRUD operations for Library Members:
- Create: Register new member
- Read: View all members / get member details
- Update: Edit member name, email, phone
- Delete: Remove member record safely
"""
import re
from database.db_connection import get_connection

def is_valid_email(email: str) -> bool:
    """Basic validation for email format."""
    pattern = r"^[^@\s]+@[^@\s]+\.[^@\s]+$"
    return bool(re.match(pattern, email.strip()))

def register_member(name: str, email: str, phone: str):
    """Register a new member with name, email, and phone."""
    if not name or not name.strip():
        return False, "Member name cannot be empty."
    if not email or not is_valid_email(email):
        return False, "Please provide a valid email address (e.g. user@example.com)."
    if not phone or not phone.strip():
        return False, "Phone number cannot be empty."

    name = name.strip()
    email = email.strip().lower()
    phone = phone.strip()

    conn = get_connection()
    try:
        with conn.cursor() as cursor:
            # Check if email is already registered
            cursor.execute("SELECT member_id FROM members WHERE email = %s;", (email,))
            if cursor.fetchone():
                return False, f"A member with email '{email}' is already registered."

            query = """
                INSERT INTO members (name, email, phone, membership_date)
                VALUES (%s, %s, %s, CURDATE());
            """
            cursor.execute(query, (name, email, phone))
            member_id = cursor.lastrowid
        conn.commit()
        return True, f"Member '{name}' registered successfully with Member ID: {member_id}."
    except Exception as e:
        conn.rollback()
        return False, f"Failed to register member: {e}"
    finally:
        conn.close()

def view_all_members():
    """Retrieve all registered members."""
    conn = get_connection()
    try:
        with conn.cursor() as cursor:
            query = """
                SELECT member_id, name, email, phone, membership_date, created_at
                FROM members
                ORDER BY member_id ASC;
            """
            cursor.execute(query)
            members = cursor.fetchall()
            return True, members
    except Exception as e:
        return False, f"Failed to retrieve members: {e}"
    finally:
        conn.close()

def get_member_by_id(member_id: int):
    """Retrieve details of a single member by their ID."""
    conn = get_connection()
    try:
        with conn.cursor() as cursor:
            query = "SELECT * FROM members WHERE member_id = %s;"
            cursor.execute(query, (member_id,))
            member = cursor.fetchone()
            if member:
                return True, member
            return False, f"Member with ID {member_id} not found."
    except Exception as e:
        return False, f"Error fetching member: {e}"
    finally:
        conn.close()

def update_member(member_id: int, name: str = None, email: str = None, phone: str = None):
    """Update details of an existing member."""
    conn = get_connection()
    try:
        with conn.cursor() as cursor:
            # Check if member exists
            cursor.execute("SELECT * FROM members WHERE member_id = %s;", (member_id,))
            existing = cursor.fetchone()
            if not existing:
                return False, f"Member with ID {member_id} does not exist."

            new_name = name.strip() if name and name.strip() else existing["name"]
            new_phone = phone.strip() if phone and phone.strip() else existing["phone"]

            if email and email.strip():
                new_email = email.strip().lower()
                if not is_valid_email(new_email):
                    return False, "Invalid email address format."
                # Check email uniqueness if changed
                if new_email != existing["email"]:
                    cursor.execute("SELECT member_id FROM members WHERE email = %s;", (new_email,))
                    if cursor.fetchone():
                        return False, f"Email '{new_email}' is already in use by another member."
            else:
                new_email = existing["email"]

            query = """
                UPDATE members
                SET name = %s, email = %s, phone = %s
                WHERE member_id = %s;
            """
            cursor.execute(query, (new_name, new_email, new_phone, member_id))
        conn.commit()
        return True, f"Member ID {member_id} ('{new_name}') updated successfully."
    except Exception as e:
        conn.rollback()
        return False, f"Failed to update member: {e}"
    finally:
        conn.close()

def delete_member(member_id: int):
    """
    Delete a member record.
    Prevents deletion if the member currently has unreturned books.
    """
    conn = get_connection()
    try:
        with conn.cursor() as cursor:
            cursor.execute("SELECT name FROM members WHERE member_id = %s;", (member_id,))
            member = cursor.fetchone()
            if not member:
                return False, f"Member with ID {member_id} not found."

            # Check if the member has active unreturned books
            cursor.execute(
                "SELECT COUNT(*) AS active_count FROM issued_books WHERE member_id = %s AND status = 'Issued';",
                (member_id,)
            )
            res = cursor.fetchone()
            if res and res["active_count"] > 0:
                return False, (
                    f"Cannot delete Member ID {member_id} ('{member['name']}'): "
                    f"This member currently has {res['active_count']} unreturned book(s)."
                )

            # Delete historical returned records for this member first
            cursor.execute("DELETE FROM issued_books WHERE member_id = %s;", (member_id,))
            cursor.execute("DELETE FROM members WHERE member_id = %s;", (member_id,))
            
        conn.commit()
        return True, f"Member ID {member_id} ('{member['name']}') and their records deleted successfully."
    except Exception as e:
        conn.rollback()
        return False, f"Failed to delete member: {e}"
    finally:
        conn.close()
