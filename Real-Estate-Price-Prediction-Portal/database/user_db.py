from database.database import get_connection
from authentication.hash_password import hash_password



# ==========================================
# Add New User
# ==========================================

def add_user(username, email, password, role="user"):
    """
    Add a new user to users table.
    Default role is user.
    """

    conn = get_connection()
    cursor = conn.cursor()


    # Check existing user

    cursor.execute(
        """
        SELECT id
        FROM users
        WHERE username=? OR email=?
        """,
        (
            username,
            email
        )
    )


    existing_user = cursor.fetchone()


    if existing_user:

        conn.close()

        return False



    query = """
    INSERT INTO users
    (
        username,
        email,
        password,
        role
    )
    VALUES (?, ?, ?, ?)
    """


    cursor.execute(
        query,
        (
            username,
            email,
            hash_password(password),
            role
        )
    )


    conn.commit()
    conn.close()


    return True





# ==========================================
# Add Admin
# ==========================================

def add_admin(username, email, password):
    """
    Create a new admin account.
    """


    conn = get_connection()
    cursor = conn.cursor()



    # Check duplicate admin/user

    cursor.execute(
        """
        SELECT id
        FROM users
        WHERE username=? OR email=?
        """,
        (
            username,
            email
        )
    )


    existing_admin = cursor.fetchone()



    if existing_admin:

        conn.close()

        return False




    query = """
    INSERT INTO users
    (
        username,
        email,
        password,
        role
    )
    VALUES (?, ?, ?, ?)
    """



    cursor.execute(
        query,
        (
            username,
            email,
            hash_password(password),
            "admin"
        )
    )


    conn.commit()
    conn.close()


    return True


# ==========================================
# Get All Users
# ==========================================

def get_all_users():
    """
    Fetch all users for admin dashboard.
    """

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        """
        SELECT
            id,
            username,
            email,
            role
        FROM users
        ORDER BY username
        """
    )

    users = cursor.fetchall()

    conn.close()

    return users


# ==========================================
# Delete User
# ==========================================

def delete_user(user_id):
    """
    Delete user and related predictions.
    """


    conn = get_connection()
    cursor = conn.cursor()


    try:


        cursor.execute(
            """
            DELETE FROM predictions
            WHERE user_id=?
            """,
            (
                user_id,
            )
        )



        cursor.execute(
            """
            DELETE FROM users
            WHERE id=?
            """,
            (
                user_id,
            )
        )

        conn.commit()



    except Exception as e:

        conn.rollback()

        print(
            "Delete Error:",
            e
        )

        return False



    finally:


        conn.close()



    return True


# ==========================================
# Get Total Users
# ==========================================

def get_total_users():
    """
    Return total registered users.
    """


    conn = get_connection()
    cursor = conn.cursor()



    cursor.execute(
        """
        SELECT COUNT(*)
        FROM users
        """
    )



    total = cursor.fetchone()[0]

    conn.close()

    return total


# ==========================================
# Get User By Username / Email
# ==========================================

def get_user(username_or_email):
    """
    Used for login.
    Search user by username or email.
    """

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        """
        SELECT *
        FROM users
        WHERE username=? OR email=?
        """,
        (
            username_or_email,
            username_or_email
        )
    )

    user = cursor.fetchone()

    conn.close()

    return user

# ==========================================
# Get Total Admins
# ==========================================

def get_total_admins():

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT COUNT(*)
        FROM users
        WHERE role='admin'
    """)

    total = cursor.fetchone()[0]

    conn.close()

    return total

# ==========================================
# Get Recent Users
# ==========================================

def get_recent_users(limit=5):

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT
            username,
            email,
            role
        FROM users
        ORDER BY id DESC
        LIMIT ?
    """, (limit,))

    users = cursor.fetchall()

    conn.close()

    return users

