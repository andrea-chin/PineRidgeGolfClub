from database import get_connection

try:
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT current_database();")
            result = cur.fetchone()

            print("Database connected successfully!")
            print("Connected to:", result[0])

except Exception as e:
    print("Database connection failed!")
    print("Error:", e)
