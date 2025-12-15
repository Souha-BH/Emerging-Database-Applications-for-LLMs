import psycopg2
from db_config import DB_CONFIG

try:
    conn = psycopg2.connect(**DB_CONFIG)
    conn.close()
    print("✅ Connected to PostgreSQL successfully!")
except Exception as e:
    print("❌ Connection failed:", e)
