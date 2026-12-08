import hashlib


def hash_password(password):
    """
    Convert a plain-text password into a SHA-256 hash.
    """

    return hashlib.sha256(password.encode()).hexdigest()


def verify_password(password, hashed_password):
    """
    Check if the entered password matches the stored hash.
    """

    return hash_password(password) == hashed_password