import psycopg2
from sentence_transformers import SentenceTransformer
from tqdm import tqdm
from db_config import DB_CONFIG

MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"

model = SentenceTransformer(MODEL_NAME)

def embed_posts():
    with psycopg2.connect(**DB_CONFIG) as conn:
        with conn.cursor() as cur:

            cur.execute("""
                SELECT post_id, title, selftext
                FROM posts
                WHERE post_id NOT IN (
                    SELECT post_id FROM post_embeddings
                )
            """)

            posts = cur.fetchall()

            texts = [
                (pid, f"{title or ''}\n{selftext or ''}".strip())
                for pid, title, selftext in posts
            ]

            embeddings = model.encode(
                [t[1] for t in texts],
                show_progress_bar=True
            )
            print(f"Generated embeddings for {len(embeddings)} posts.")
            for (post_id, _), emb in zip(texts, embeddings):
                cur.execute("""
                    INSERT INTO post_embeddings (post_id, embedding, model_name)
                    VALUES (%s, %s, %s)
                """, (post_id, emb.tolist(), MODEL_NAME))

        conn.commit()

def embed_comments():
    with psycopg2.connect(**DB_CONFIG) as conn:
        with conn.cursor() as cur:

            cur.execute("""
                SELECT comment_id, body
                FROM comments
                WHERE comment_id NOT IN (
                    SELECT comment_id FROM comment_embeddings
                )
            """)

            comments = cur.fetchall()

            texts = [
                (cid, body.strip())
                for cid, body in comments
                if body and body.strip()
            ]

            embeddings = model.encode(
                [t[1] for t in texts],
                show_progress_bar=True
            )

            for (comment_id, _), emb in zip(texts, embeddings):
                cur.execute("""
                    INSERT INTO comment_embeddings (comment_id, embedding, model_name)
                    VALUES (%s, %s, %s)
                """, (comment_id, emb.tolist(), MODEL_NAME))

        conn.commit()

if __name__ == "__main__":
    embed_posts()
    embed_comments()
    print("✅ Embeddings generated and stored")
