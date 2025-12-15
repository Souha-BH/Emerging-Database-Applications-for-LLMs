import pandas as pd

posts_df = pd.read_csv("posts.csv", dtype={"post_id": str})
comments_df = pd.read_csv("got_comments.csv", dtype=str)

# Extract normalized post_id from link_id
comments_df["post_id"] = comments_df["link_id"].str.replace("t3_", "", regex=False)

# Keep only comments for known posts
comments_df = comments_df[
    comments_df["post_id"].isin(posts_df["post_id"])
].copy()

# Normalize parent_id and label parent_type
def normalize_parent(pid):
    if pid.startswith("t3_"):
        return pid.replace("t3_", ""), "post"
    elif pid.startswith("t1_"):
        return pid.replace("t1_", ""), "comment"
    return pid, None

comments_df[["parent_id", "parent_type"]] = comments_df["parent_id"].apply(
    lambda x: pd.Series(normalize_parent(x))
)

# Add series_id (Game of Thrones)
comments_df["series_id"] = 1

# Select final columns
final_comments = comments_df[[
    "id",
    "series_id",
    "post_id",
    "link_id",
    "parent_id",
    "parent_type",
    "subreddit",
    "subreddit_id",
    "author",
    "body",
    "created_utc",
    "score",
    "ups",
    "downs",
    "controversiality",
    "edited",
    "archived"
]].rename(columns={"id": "comment_id"})

final_comments.to_csv("comments.csv", index=False)
