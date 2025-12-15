import psycopg2
from openai import OpenAI
from db_config import DB_CONFIG

client = OpenAI(api_key="")

SYSTEM_PROMPT = """
You translate natural-language questions into SQL queries.
Rules:
- PostgreSQL only
- SELECT queries only
- Use explicit JOINs
- Use the provided schema
- Return SQL only
"""

SCHEMA = """
Tables:
series(series_id,title,reddit_series,release_year,country_of_origin,original_language,num_seasons,num_episodes,network,genre)
posts(post_id,series_id,subreddit,subreddit_id,author,created_datetime,created_utc,series,title,score,num_comments,selftext)
characters(character_id,series_id,name,role_type,wiki_link,description)
comments(comment_id,series_id,post_id,link_id,parent_id,parent_type,subreddit,subreddit_id,author,body,created_utc,score,ups,downs,controversiality,edited,archived,edited_utc)
seasons(season_id,series_id,season_number,num_episodes,first_release_date,last_release_date,avg_us_viewers_millions,synopsis)
annotations(annotation_id ,post_id,series_id,character_id,sentiment_negative_Majority,
            sentiment_positive_Majority,sentiment_neutral_Majority,
            positive_reasons_majority TEXT[],
            negative_reasons_majority TEXT[])
Valid sentiment reason labels (case-sensitive):

- Moral_Evaluation
- Narrative_Engagement
- Character_Writing_and_Consistency
- Humor_or_Entertainment
- Relatability
- Viewpoint_Divergence
- Loyalty_Reward
- Fandom_Echo
- Adaptation_Difference
- Actor_Appearance/Performance
"""

def nl_to_sql(question):
    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "system", "content": SCHEMA},
            {"role": "user", "content": question}
        ],
        temperature=0
    )
    return response.choices[0].message.content.strip()

def run_query(sql):
    # Remove ```sql and ``` if present
    sql = sql.strip()
    if sql.startswith("```"):
        sql = sql.replace("```sql", "").replace("```", "").strip()

    # Safety check
    if not sql.lower().startswith("select"):
        raise ValueError("Only SELECT queries allowed")

    with psycopg2.connect(**DB_CONFIG) as conn:
        with conn.cursor() as cur:
            cur.execute(sql)
            return cur.fetchall()


if __name__ == "__main__":
    question = input("Ask a question: ")
    sql = nl_to_sql(question)
    print("\nGenerated SQL:\n", sql)

    results = run_query(sql)
    print("\nResults:")
    for row in results[:10]:
        print(row)
