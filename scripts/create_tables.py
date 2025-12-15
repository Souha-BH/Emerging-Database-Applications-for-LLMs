import psycopg2
from db_config import DB_CONFIG

def create_tables():
    with psycopg2.connect(**DB_CONFIG) as conn:
        with conn.cursor() as cur:
            with open("sql/schema.sql", "r") as f:
                cur.execute(f.read())
        conn.commit()

if __name__ == "__main__":
    create_tables()
    print("✅ Tables created successfully")
