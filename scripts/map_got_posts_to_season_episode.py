import psycopg2
import re
from datetime import datetime
from db_config import DB_CONFIG

EP_REGEX = re.compile(r"S(\d{1,2})E(\d{1,2})", re.IGNORECASE)
SEASON_REGEX = re.compile(r"Season\s*(\d{1,2})|S(\d{1,2})", re.IGNORECASE)

def extract_episode(title):
    if not title:
        return None, None
    m = EP_REGEX.search(title)
    if m:
        return int(m.group(1)), int(m.group(2))
    return None, None

def extract_season(title):
    if not title:
        return None
    m = SEASON_REGEX.search(title)
    if m:
        return int(m.group(1) or m.group(2))
    return None

def map_posts():
    with psycopg2.connect(**DB_CONFIG) as conn:
        with conn.cursor() as cur:

            # Fetch episodes for GoT
            cur.execute("""
                SELECT
                    e.episode_id,
                    s.season_id,
                    s.season_number,
                    e.episode_number_in_season,
                    e.original_release_date
                FROM episodes e
                JOIN seasons s ON e.season_id = s.season_id
                WHERE s.series_id = 1
            """)
            episodes = cur.fetchall()

            # Fetch seasons for GoT
            cur.execute("""
                SELECT season_id, season_number
                FROM seasons
                WHERE series_id = 1
            """)
            seasons = cur.fetchall()

            # Fetch unmapped GoT posts
            cur.execute("""
                SELECT post_id, title, created_utc
                FROM posts
                WHERE series_id = 1
                  AND season_id IS NULL
            """)
            posts = cur.fetchall()

            for post_id, title, created_utc in posts:
                chosen_season = None
                chosen_episode = None

                # ---------- Tier 1: explicit episode ----------
                season_num, ep_num = extract_episode(title)
                if season_num and ep_num:
                    for eid, sid, sn, en, air_date in episodes:
                        if sn == season_num and en == ep_num:
                            chosen_episode = eid
                            chosen_season = sid
                            break

                # ---------- Tier 2: explicit season ----------
                if not chosen_season:
                    season_only = extract_season(title)
                    if season_only:
                        for sid, sn in seasons:
                            if sn == season_only:
                                chosen_season = sid
                                break

                # ---------- Tier 3: date proximity (±7 days) ----------
                if not chosen_episode and created_utc:
                    post_date = datetime.utcfromtimestamp(created_utc).date()
                    closest = None
                    min_days = 999

                    for eid, sid, sn, en, air_date in episodes:
                        if not air_date:
                            continue
                        delta = abs((post_date - air_date).days)
                        if delta <= 7 and delta < min_days:
                            min_days = delta
                            closest = (eid, sid)

                    if closest:
                        chosen_episode, chosen_season = closest

                # ---------- Update ----------
                if chosen_season or chosen_episode:
                    cur.execute("""
                        UPDATE posts
                        SET season_id = %s,
                            episode_id = %s
                        WHERE post_id = %s
                    """, (chosen_season, chosen_episode, post_id))

        conn.commit()

if __name__ == "__main__":
    map_posts()
    print("✅ Game of Thrones posts mapped to seasons / episodes")
