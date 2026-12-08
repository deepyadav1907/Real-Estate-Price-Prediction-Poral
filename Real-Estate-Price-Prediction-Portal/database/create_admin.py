import hashlib

from database.database import get_connection


username = "admin01"

email = "admin@gmail.com"

password = "admin123"



# Hash password

hashed_password = hashlib.sha256(
    password.encode()
).hexdigest()



connection = get_connection()

cursor = connection.cursor()



# Check existing user

cursor.execute(
    """
    SELECT *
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

    print("Username or Email already exists.")


else:


    cursor.execute(
        """
        INSERT INTO users
        (username, email, password, role)

        VALUES (?, ?, ?, ?)
        """,
        (
            username,
            email,
            hashed_password,
            "admin"
        )
    )


    connection.commit()


    print("Admin created successfully")



connection.close()