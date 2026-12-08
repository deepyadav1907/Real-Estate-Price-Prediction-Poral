from database.auth_db import register_user
from authentication.hash_password import hash_password


def register(username, email, password, role="user"):
    """
    Register a new user.
    """

    # Convert plain password into hashed password
    hashed_password = hash_password(password)

    # Save user into database
    return register_user(
        username,
        email,
        hashed_password,
        role
    )