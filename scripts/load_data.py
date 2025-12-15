import psycopg2
from db_config import DB_CONFIG
import os

DATA_PATH = "data"

TABLES = [
    "series",
    "seasons",
    "episodes",
    "posts",
    "comments",
    "characters",
    "annotations"
]

def table_is_empty(cur, table):
    cur.execute(f"SELECT COUNT(*) FROM {table};")
    return cur.fetchone()[0] == 0

def load_csv(table):
    path = os.path.join(DATA_PATH, f"{table}.csv")
    if not os.path.exists(path):
        print(f"⚠️  {table}.csv not found — skipping")
        return

    with psycopg2.connect(**DB_CONFIG) as conn:
        with conn.cursor() as cur:

            if not table_is_empty(cur, table):
                print(f"⏭️  {table} already has data — skipping")
                return

            print(f"📥 Loading {table}.csv...")
            with open(path, "r", encoding="utf-8") as f:
                cur.copy_expert(
                    f"COPY {table} FROM STDIN WITH CSV HEADER",
                    f
                )

        conn.commit()
        print(f"✅ Loaded {table}")

if __name__ == "__main__":
    for table in TABLES:
        load_csv(table)

    print("🎉 Data loading completed")
