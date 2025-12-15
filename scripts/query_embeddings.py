import psycopg2
from sentence_transformers import SentenceTransformer
from db_config import DB_CONFIG

# Load model
model = SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2")

# Create query embedding
query_text = "The battle at Winterfell where many characters died"
query_embedding = model.encode(query_text).tolist()

# SQL query
sql = """
SELECT
    p.post_id,
    p.title,
    1 - (e.embedding <=> %s::vector) AS similarity
FROM post_embeddings e
JOIN posts p ON e.post_id = p.post_id
WHERE p.series_id = 1
ORDER BY e.embedding <=> %s::vector
LIMIT 10;
"""

# Run query
with psycopg2.connect(**DB_CONFIG) as conn:
    with conn.cursor() as cur:
        cur.execute(sql, (query_embedding, query_embedding))
        results = cur.fetchall()

# Print results
for post_id, title, sim in results:
    print(f"{sim:.3f} | {title}")
