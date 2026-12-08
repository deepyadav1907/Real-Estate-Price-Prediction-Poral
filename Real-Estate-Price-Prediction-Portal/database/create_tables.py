from database.database import get_connection


def create_tables():

    conn = get_connection()
    cursor = conn.cursor()

    # ======================================================
    # Users Table
    # ======================================================

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS users(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE NOT NULL,
        email TEXT UNIQUE NOT NULL,
        password TEXT NOT NULL,
        role TEXT DEFAULT 'user'
    )
    """)

    # ======================================================
    # Predictions Table
    # ======================================================

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS predictions(

        id INTEGER PRIMARY KEY AUTOINCREMENT,

        user_id INTEGER NOT NULL,

        area REAL,

        bedrooms INTEGER,

        bathrooms INTEGER,

        location TEXT,

        predicted_price REAL,

        prediction_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

        FOREIGN KEY(user_id) REFERENCES users(id)

    )
    """)

 # ==========================================================
# Favorites Table
# ==========================================================

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS favorites(
        id INTEGER PRIMARY KEY AUTOINCREMENT,

        user_id INTEGER NOT NULL,

        prediction_id INTEGER NOT NULL,

        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

        FOREIGN KEY(user_id)
        REFERENCES users(id)
        ON DELETE CASCADE,

        FOREIGN KEY(prediction_id)
        REFERENCES predictions(id)
        ON DELETE CASCADE
    )
    """)
    conn.commit()
    conn.close()

    print("✅ Database tables created successfully.")


if __name__ == "__main__":
    create_tables()