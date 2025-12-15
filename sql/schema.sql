CREATE TABLE IF NOT EXISTS series (
    series_id INT PRIMARY KEY,
    title TEXT NOT NULL,
    reddit_series TEXT UNIQUE NOT NULL,
    release_year INT,
    country_of_origin TEXT,
    original_language TEXT,
    num_seasons INT,
    num_episodes INT,
    network TEXT,
    genre TEXT[]
);

CREATE TABLE IF NOT EXISTS seasons (
    season_id INT PRIMARY KEY,
    series_id INT REFERENCES series(series_id) ON DELETE CASCADE,
    season_number INT,
    num_episodes INT,
    first_release_date DATE,
    last_release_date DATE,
    avg_us_viewers_millions FLOAT,
    synopsis TEXT
);

CREATE TABLE IF NOT EXISTS episodes (
    episode_id INT PRIMARY KEY,
    series_id INT REFERENCES series(series_id) ON DELETE CASCADE,
    season_id INT REFERENCES seasons(season_id) ON DELETE CASCADE,
    episode_number_overall INT,
    episode_number_in_season INT,
    title TEXT,
    directed_by TEXT,
    written_by TEXT,
    original_release_date DATE,
    us_viewers_millions FLOAT
);

CREATE TABLE IF NOT EXISTS posts (
    post_id TEXT PRIMARY KEY,
    series_id INT REFERENCES series(series_id) ON DELETE CASCADE,
    subreddit TEXT,
    subreddit_id TEXT,
    author TEXT,
    created_datetime TIMESTAMP,
    created_utc BIGINT,
    series TEXT,
    title TEXT,
    score INT,
    num_comments INT,
    selftext TEXT
);

CREATE TABLE IF NOT EXISTS comments (
    comment_id TEXT PRIMARY KEY,
    series_id INT REFERENCES series(series_id) ON DELETE CASCADE,
    post_id TEXT REFERENCES posts(post_id) ON DELETE CASCADE,
    link_id TEXT,
    parent_id TEXT,
    parent_type TEXT CHECK (parent_type IN ('post', 'comment')),
    subreddit TEXT,
    subreddit_id TEXT,
    author TEXT,
    body TEXT,
    created_utc BIGINT,
    score INT,
    ups INT,
    downs INT,
    controversiality INT,
    edited BOOLEAN,
    archived BOOLEAN,
    edited_utc BIGINT
);

CREATE TABLE IF NOT EXISTS characters (
    character_id INT PRIMARY KEY,
    series_id INT REFERENCES series(series_id) ON DELETE CASCADE,
    name TEXT,
    role_type TEXT CHECK (role_type IN ('main', 'supporting')),
    wiki_link TEXT,
    description TEXT
);

CREATE TABLE IF NOT EXISTS annotations (
    annotation_id INT PRIMARY KEY,
    post_id TEXT REFERENCES posts(post_id) ON DELETE CASCADE,
    series_id INT REFERENCES series(series_id) ON DELETE CASCADE,
    character_id INT REFERENCES characters(character_id) ON DELETE CASCADE,
    sentiment_negative_majority INT,
    sentiment_positive_majority INT,
    sentiment_neutral_majority INT,
    positive_reasons_majority TEXT[],
    negative_reasons_majority TEXT[]
);

ALTER TABLE posts
ADD COLUMN episode_id INT REFERENCES episodes(episode_id);

ALTER TABLE posts
ADD COLUMN season_id INT REFERENCES seasons(season_id);


CREATE EXTENSION IF NOT EXISTS vector;

SELECT extname FROM pg_extension WHERE extname = 'vector';

CREATE TABLE post_embeddings (
    post_id TEXT PRIMARY KEY
        REFERENCES posts(post_id) ON DELETE CASCADE,
    embedding VECTOR(384),
    model_name TEXT,
    created_at TIMESTAMP DEFAULT NOW()
);

CREATE TABLE comment_embeddings (
    comment_id TEXT PRIMARY KEY
        REFERENCES comments(comment_id) ON DELETE CASCADE,
    embedding VECTOR(384),
    model_name TEXT,
    created_at TIMESTAMP DEFAULT NOW()
);


CREATE INDEX post_embedding_idx
ON post_embeddings
USING ivfflat (embedding vector_cosine_ops)
WITH (lists = 100);

CREATE INDEX comment_embedding_idx
ON comment_embeddings
USING ivfflat (embedding vector_cosine_ops)
WITH (lists = 100);
