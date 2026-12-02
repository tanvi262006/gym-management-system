import psycopg2

def get_connection():
    try:
        conn = psycopg2.connect(
            host="localhost",
            database="gym_db",
            user="postgres",
            password="Tanvi2005",  # Replace with your actual PostgreSQL password
            port="5432"
        )
        return conn
    except psycopg2.Error as e:
        print("Database Connection Error:", e)
        return None

def create_tables():
    conn = get_connection()
    if conn is None:
        return

    cur = None
    try:
        cur = conn.cursor()

        # 1. Membership Plans Table
        cur.execute("""
            CREATE TABLE IF NOT EXISTS plans (
                plan_id SERIAL PRIMARY KEY,
                plan_name VARCHAR(100) NOT NULL,
                duration_months INT NOT NULL,
                fee NUMERIC(10, 2) NOT NULL
            )
        """)

        # 2. Members Table
        cur.execute("""
            CREATE TABLE IF NOT EXISTS members (
                member_id SERIAL PRIMARY KEY,
                name VARCHAR(100) NOT NULL,
                age INT,
                phone VARCHAR(20),
                plan_id INT REFERENCES plans(plan_id) ON DELETE SET NULL,
                join_date DATE DEFAULT CURRENT_DATE,
                expiry_date DATE NOT NULL
            )
        """)

        # 3. Payments Table
        cur.execute("""
            CREATE TABLE IF NOT EXISTS payments (
                payment_id SERIAL PRIMARY KEY,
                member_id INT REFERENCES members(member_id) ON DELETE CASCADE,
                plan_id INT REFERENCES plans(plan_id) ON DELETE SET NULL,
                amount_paid NUMERIC(10, 2) NOT NULL,
                payment_date DATE DEFAULT CURRENT_DATE,
                payment_mode VARCHAR(30)
            )
        """)

        conn.commit()
        print("All gym tables are ready.")

    except psycopg2.Error as e:
        conn.rollback()
        print("Table Creation Error:", e)

    finally:
        if cur is not None:
            cur.close()
        conn.close()