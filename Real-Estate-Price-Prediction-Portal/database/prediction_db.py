from database.database import get_connection


# ==========================================================
# Save Prediction
# ==========================================================

def save_prediction(
    user_id,
    area,
    bedrooms,
    bathrooms,
    location,
    predicted_price
):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        """
        INSERT INTO predictions
        (
            user_id,
            area,
            bedrooms,
            bathrooms,
            location,
            predicted_price
        )
        VALUES (?, ?, ?, ?, ?, ?)
        """,
        (
            user_id,
            area,
            bedrooms,
            bathrooms,
            location,
            predicted_price
        )
    )

    conn.commit()
    conn.close()


# ==========================================================
# User Prediction History
# ==========================================================

def get_user_predictions(user_id):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        """
        SELECT
            id,
            user_id,
            area,
            bedrooms,
            bathrooms,
            location,
            predicted_price,
            prediction_date
        FROM predictions
        WHERE user_id=?
        ORDER BY id DESC
        """,
        (user_id,)
    )

    data = cursor.fetchall()

    conn.close()

    return data


# ==========================================================
# User Statistics
# ==========================================================

def get_total_user_predictions(user_id):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        """
        SELECT COUNT(*)
        FROM predictions
        WHERE user_id=?
        """,
        (user_id,)
    )

    total = cursor.fetchone()[0]

    conn.close()

    return total


def get_average_user_price(user_id):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        """
        SELECT AVG(predicted_price)
        FROM predictions
        WHERE user_id=?
        """,
        (user_id,)
    )

    avg = cursor.fetchone()[0]

    conn.close()

    return avg if avg else 0


def get_highest_user_price(user_id):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        """
        SELECT MAX(predicted_price)
        FROM predictions
        WHERE user_id=?
        """,
        (user_id,)
    )

    high = cursor.fetchone()[0]

    conn.close()

    return high if high else 0


def get_lowest_user_price(user_id):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        """
        SELECT MIN(predicted_price)
        FROM predictions
        WHERE user_id=?
        """,
        (user_id,)
    )

    low = cursor.fetchone()[0]

    conn.close()

    return low if low else 0


# ==========================================================
# Search Prediction
# ==========================================================

def search_user_predictions(user_id, keyword):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        """
        SELECT
            id,
            user_id,
            area,
            bedrooms,
            bathrooms,
            location,
            predicted_price,
            prediction_date
        FROM predictions
        WHERE user_id=?
        AND location LIKE ?
        ORDER BY id DESC
        """,
        (
            user_id,
            f"%{keyword}%"
        )
    )

    data = cursor.fetchall()

    conn.close()

    return data


# ==========================================================
# Filter By City
# ==========================================================

def filter_user_predictions_by_city(user_id, city):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        """
        SELECT
            id,
            user_id,
            area,
            bedrooms,
            bathrooms,
            location,
            predicted_price,
            prediction_date
        FROM predictions
        WHERE user_id=?
        AND location LIKE ?
        ORDER BY id DESC
        """,
        (
            user_id,
            f"%{city}%"
        )
    )

    data = cursor.fetchall()

    conn.close()

    return data


# ==========================================================
# Delete Prediction - Admin
# ==========================================================

def delete_prediction(prediction_id):
    conn = get_connection()
    cursor = conn.cursor()

    try:
        # Remove related favorites first
        cursor.execute(
            """
            DELETE FROM favorites
            WHERE prediction_id=?
            """,
            (prediction_id,)
        )

        # Delete prediction
        cursor.execute(
            """
            DELETE FROM predictions
            WHERE id=?
            """,
            (prediction_id,)
        )

        deleted = cursor.rowcount > 0

        conn.commit()

        return deleted

    except Exception:
        conn.rollback()
        return False

    finally:
        conn.close()


# ==========================================================
# Secure User Prediction Delete
# ==========================================================

def delete_user_prediction(user_id, prediction_id):
    """
    Deletes a prediction only when it belongs to
    the currently logged-in user.
    """

    conn = get_connection()
    cursor = conn.cursor()

    try:
        # Verify prediction ownership
        cursor.execute(
            """
            SELECT id
            FROM predictions
            WHERE id=?
            AND user_id=?
            """,
            (
                prediction_id,
                user_id
            )
        )

        prediction = cursor.fetchone()

        if not prediction:
            return False

        # Remove favorite relation
        cursor.execute(
            """
            DELETE FROM favorites
            WHERE user_id=?
            AND prediction_id=?
            """,
            (
                user_id,
                prediction_id
            )
        )

        # Delete only user's prediction
        cursor.execute(
            """
            DELETE FROM predictions
            WHERE id=?
            AND user_id=?
            """,
            (
                prediction_id,
                user_id
            )
        )

        deleted = cursor.rowcount > 0

        conn.commit()

        return deleted

    except Exception:
        conn.rollback()
        return False

    finally:
        conn.close()


# ==========================================================
# Admin - All Predictions
# ==========================================================

def get_all_predictions():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        """
        SELECT *
        FROM predictions
        ORDER BY id DESC
        """
    )

    data = cursor.fetchall()

    conn.close()

    return data


def get_total_predictions():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        """
        SELECT COUNT(*)
        FROM predictions
        """
    )

    total = cursor.fetchone()[0]

    conn.close()

    return total


def count_user_predictions(user_id):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        """
        SELECT COUNT(*)
        FROM predictions
        WHERE user_id=?
        """,
        (user_id,)
    )

    total = cursor.fetchone()[0]

    conn.close()

    return total


def get_average_price():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        """
        SELECT AVG(predicted_price)
        FROM predictions
        """
    )

    avg = cursor.fetchone()[0]

    conn.close()

    return avg if avg else 0


def get_highest_prediction_price():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        """
        SELECT MAX(predicted_price)
        FROM predictions
        """
    )

    price = cursor.fetchone()[0]

    conn.close()

    return price if price else 0


def get_lowest_prediction_price():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        """
        SELECT MIN(predicted_price)
        FROM predictions
        """
    )

    price = cursor.fetchone()[0]

    conn.close()

    return price if price else 0


# ==========================================================
# Latest Predictions For Admin Analytics
# ==========================================================

def get_latest_predictions(limit=100):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        """
        SELECT
            p.id,
            u.username,
            p.area,
            p.location,
            p.predicted_price,
            p.bedrooms,
            p.bathrooms
        FROM predictions p
        JOIN users u
        ON p.user_id = u.id
        ORDER BY p.id DESC
        LIMIT ?
        """,
        (limit,)
    )

    data = cursor.fetchall()

    conn.close()

    return data


# ==========================================================
# Favorites
# ==========================================================

def add_favorite(user_id, prediction_id):
    conn = get_connection()
    cursor = conn.cursor()

    try:
        # Check prediction ownership
        cursor.execute(
            """
            SELECT id
            FROM predictions
            WHERE id=?
            AND user_id=?
            """,
            (
                prediction_id,
                user_id
            )
        )

        prediction = cursor.fetchone()

        if not prediction:
            return False

        # Prevent duplicate favorite
        cursor.execute(
            """
            SELECT id
            FROM favorites
            WHERE user_id=?
            AND prediction_id=?
            """,
            (
                user_id,
                prediction_id
            )
        )

        existing = cursor.fetchone()

        if existing:
            return False

        cursor.execute(
            """
            INSERT INTO favorites
            (
                user_id,
                prediction_id
            )
            VALUES (?, ?)
            """,
            (
                user_id,
                prediction_id
            )
        )

        conn.commit()

        return True

    except Exception:
        conn.rollback()
        return False

    finally:
        conn.close()


def remove_favorite(user_id, prediction_id):
    conn = get_connection()
    cursor = conn.cursor()

    try:
        cursor.execute(
            """
            DELETE FROM favorites
            WHERE user_id=?
            AND prediction_id=?
            """,
            (
                user_id,
                prediction_id
            )
        )

        removed = cursor.rowcount > 0

        conn.commit()

        return removed

    except Exception:
        conn.rollback()
        return False

    finally:
        conn.close()


def get_user_favorites(user_id):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        """
        SELECT
            p.id,
            p.area,
            p.bedrooms,
            p.bathrooms,
            p.location,
            p.predicted_price,
            p.prediction_date
        FROM favorites f
        JOIN predictions p
        ON f.prediction_id = p.id
        WHERE f.user_id=?
        ORDER BY f.id DESC
        """,
        (user_id,)
    )

    data = cursor.fetchall()

    conn.close()

    return data


def check_favorite(user_id, prediction_id):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        """
        SELECT id
        FROM favorites
        WHERE user_id=?
        AND prediction_id=?
        """,
        (
            user_id,
            prediction_id
        )
    )

    result = cursor.fetchone()

    conn.close()

    return True if result else False


# ==========================================================
# User Analytics
# ==========================================================

def get_most_searched_city(user_id):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        """
        SELECT location
        FROM predictions
        WHERE user_id=?
        GROUP BY location
        ORDER BY COUNT(*) DESC
        LIMIT 1
        """,
        (user_id,)
    )

    result = cursor.fetchone()

    conn.close()

    return result[0] if result else "No Data"


def get_recent_predictions(user_id, limit=5):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        """
        SELECT
            id,
            area,
            location,
            predicted_price,
            prediction_date
        FROM predictions
        WHERE user_id=?
        ORDER BY id DESC
        LIMIT ?
        """,
        (
            user_id,
            limit
        )
    )

    data = cursor.fetchall()

    conn.close()

    return data


# ==========================================================
# Total Favorites
# ==========================================================

def get_total_favorites():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        """
        SELECT COUNT(*)
        FROM favorites
        """
    )

    total = cursor.fetchone()[0]

    conn.close()

    return total


# ==========================================================
# Total Cities
# ==========================================================

def get_total_cities():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        """
        SELECT COUNT(DISTINCT location)
        FROM predictions
        """
    )

    total = cursor.fetchone()[0]

    conn.close()

    return total


# ==========================================================
# Today's Predictions
# ==========================================================

def get_today_predictions():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        """
        SELECT COUNT(*)
        FROM predictions
        WHERE DATE(prediction_date)=DATE('now')
        """
    )

    total = cursor.fetchone()[0]

    conn.close()

    return total


# ==========================================================
# Last Prediction Time
# ==========================================================

def get_last_prediction_time():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        """
        SELECT prediction_date
        FROM predictions
        ORDER BY prediction_date DESC
        LIMIT 1
        """
    )

    result = cursor.fetchone()

    conn.close()

    return result[0] if result else "No Data"
