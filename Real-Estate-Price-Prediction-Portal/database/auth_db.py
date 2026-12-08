from database.database import get_connection


def register_user(username, email, password, role="user"):
    """
    Register a new user in the database.
    """

    conn = get_connection()
    cursor = conn.cursor()

    # Check if username already exists
    cursor.execute(
        "SELECT id FROM users WHERE username = ?",
        (username,)
    )

    if cursor.fetchone():
        conn.close()
        return False

    # Check if email already exists
    cursor.execute(
        "SELECT id FROM users WHERE email = ?",
        (email,)
    )

    if cursor.fetchone():
        conn.close()
        return False

    # Insert new user
    cursor.execute(
        """
        INSERT INTO users
        (username, email, password, role)
        VALUES (?, ?, ?, ?)
        """,
        (username, email, password, role)
    )

    conn.commit()
    conn.close()

    return True


def login_user(username_or_email):
    """
    Get user details using username or email.
    """

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        """
        SELECT *
        FROM users
        WHERE username = ?
           OR email = ?
        """,
        (username_or_email, username_or_email)
    )

    user = cursor.fetchone()

    conn.close()

    return user