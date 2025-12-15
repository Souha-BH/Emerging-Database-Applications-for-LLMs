import psycopg2
import pandas as pd
import matplotlib.pyplot as plt

from db_config import DB_CONFIG

def fetch_df(query):
    with psycopg2.connect(**DB_CONFIG) as conn:
        return pd.read_sql(query, conn)

def plot_character_positive_reasons(character_name):
    query = f"""
    SELECT
        s.season_number,
        reason,
        COUNT(*) AS count
    FROM annotations a
    JOIN posts p ON a.post_id = p.post_id
    JOIN seasons s ON p.season_id = s.season_id
    JOIN characters c ON a.character_id = c.character_id
    CROSS JOIN LATERAL unnest(
        COALESCE(a.positive_reasons_majority, '{{}}') 
    ) AS reason
    WHERE c.name = '{character_name}'
    GROUP BY s.season_number, reason
    ORDER BY s.season_number;
    """
    df = fetch_df(query)
    pivot = df.pivot(index="season_number", columns="reason", values="count").fillna(0)
    pivot.plot(kind="bar", stacked=True, figsize=(10,6))
    plt.title(f"{character_name} — Positive Sentiment Reasons by Season")
    plt.xlabel("Season")
    plt.ylabel("Mentions")
    plt.show()


def plot_character_negative_reasons(character_name):
    query = f"""
    SELECT
        s.season_number,
        reason,
        COUNT(*) AS count
    FROM annotations a
    JOIN posts p ON a.post_id = p.post_id
    JOIN seasons s ON p.season_id = s.season_id
    JOIN characters c ON a.character_id = c.character_id
    CROSS JOIN LATERAL unnest(
        COALESCE(a.negative_reasons_majority, '{{}}') 
    ) AS reason
    WHERE c.name = '{character_name}'
    GROUP BY s.season_number, reason
    ORDER BY s.season_number;
    """
    df = fetch_df(query)
    pivot = df.pivot(index="season_number", columns="reason", values="count").fillna(0)
    pivot.plot(kind="bar", stacked=True, figsize=(10,6))
    plt.title(f"{character_name} — Negative Sentiment Reasons by Season")
    plt.xlabel("Season")
    plt.ylabel("Mentions")
    plt.show()

if __name__ == "__main__":
    plot_character_positive_reasons("Arya Stark")
    plot_character_negative_reasons("Daenerys Targaryen")