import mysql.connector

def get_connection():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="Swati@9665",   # ✅ your password
        database="reviews_db",
        port=3307                # ✅ your port
    )


# ✅ INSERT (MULTIMODAL)
def insert_review(text, prediction, trust, sentiment, username, image_flag, length):
    try:
        conn = get_connection()
        cursor = conn.cursor()

        query = """
        INSERT INTO reviews 
        (text, prediction, trust_score, sentiment, username, image_flag, review_length)
        VALUES (%s, %s, %s, %s, %s, %s, %s)
        """

        cursor.execute(query, (
            text, prediction, trust, sentiment,
            username, image_flag, length
        ))

        conn.commit()

    except Exception as e:
        print("DB INSERT ERROR:", e)

    finally:
        cursor.close()
        conn.close()


# ✅ FETCH DATA
def fetch_reviews():
    try:
        conn = get_connection()
        cursor = conn.cursor(dictionary=True)

        query = "SELECT * FROM reviews ORDER BY created_at DESC"
        cursor.execute(query)

        data = cursor.fetchall()
        return data

    except Exception as e:
        print("DB FETCH ERROR:", e)
        return []

    finally:
        cursor.close()
        conn.close()