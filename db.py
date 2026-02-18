import psycopg2
import streamlit as st
from pathlib import Path
from dotenv import dotenv_values

# ==========================
# LOAD DATABASE URL SAFELY
# ==========================

# Try Streamlit Cloud secrets first
if "NEON_DATABASE_URL" in st.secrets:
    DATABASE_URL = st.secrets["NEON_DATABASE_URL"]

# Otherwise load from local .env file
else:
    env_path = Path(__file__).parent / ".env"
    config = dotenv_values(env_path)
    DATABASE_URL = config.get("DATABASE_URL")

if not DATABASE_URL:
    raise Exception("❌ DATABASE_URL not found in Streamlit secrets or .env file")


# ==========================
# CREATE CONNECTION
# ==========================
def get_connection():
    return psycopg2.connect(DATABASE_URL)


# ==========================
# CREATE TABLE (Run Once)
# ==========================
def create_table():
    try:
        with get_connection() as conn:
            with conn.cursor() as cur:
                cur.execute("""
                    CREATE TABLE IF NOT EXISTS users (
                        id SERIAL PRIMARY KEY,
                        name VARCHAR(100),
                        mobile VARCHAR(15),
                        email VARCHAR(150),
                        recommended_career VARCHAR(150),
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                    );
                """)
            conn.commit()

        #st.write("✅ Table 'users' is ready")

    except Exception as e:
        st.error(f"❌ Error creating table: {e}")


# ==========================
# INSERT USER DATA
# ==========================
def insert_users(name, mobile, email, career):
    try:
        with get_connection() as conn:
            with conn.cursor() as cur:
                cur.execute("""
                    INSERT INTO users (name, mobile, email, recommended_career)
                    VALUES (%s, %s, %s, %s);
                """, (name, mobile, email, career))
            conn.commit()

        st.success("✅ Data saved successfully!")

    except Exception as e:
        st.error(f"❌ Error inserting data: {e}")

