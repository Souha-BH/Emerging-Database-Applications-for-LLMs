import psycopg2
from db_config import DB_CONFIG

CHECKS = {
    "Orphan comments": """
        SELECT COUNT(*) FROM comments c
        LEFT JOIN posts p ON c.post_id = p.post_id
        WHERE p.post_id IS NULL;
    """,
    "Annotations per character": """
        SELECT c.name, COUNT(a.annotation_id)
        FROM characters c
        LEFT JOIN annotations a ON c.character_id = a.character_id
        GROUP BY c.name;
    """
}

def run_checks():
    with psycopg2.connect(**DB_CONFIG) as conn:
        with conn.cursor() as cur:
            for name, query in CHECKS.items():
                cur.execute(query)
                print(name, cur.fetchall())

if __name__ == "__main__":
    run_checks()
