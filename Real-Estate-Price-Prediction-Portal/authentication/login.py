import sqlite3

from database.database import get_connection
from authentication.hash_password import hash_password



def login_user(username_or_email, password):


    conn = get_connection()


    cursor = conn.cursor()


    hashed_password = hash_password(password)



    cursor.execute(
        """
        SELECT *
        FROM users
        WHERE 
        (username = ? OR email = ?)
        AND password = ?
        """,
        (
            username_or_email,
            username_or_email,
            hashed_password
        )
    )


    user = cursor.fetchone()


    conn.close()



    if user:

        return user


    else:

        return None