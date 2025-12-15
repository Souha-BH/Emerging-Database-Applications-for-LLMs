-- “Show me posts praising Arya Stark for her Character Development & Complexity.”
SELECT
    p.post_id,
    p.title,
    p.selftext,
    a.positive_reasons_majority
FROM annotations a
JOIN characters c ON a.character_id = c.character_id
JOIN posts p ON a.post_id = p.post_id
WHERE
    c.name = 'Arya Stark'
    AND a.sentiment_positive_majority = 1
    AND 'Character_Writing_and_Consistency' = ANY(a.positive_reasons_majority);


-- “Find posts criticizing Jon Snow for Moral Evaluation.”

SELECT
    p.post_id,
    p.title,
    p.selftext,
    a.negative_reasons_majority
FROM annotations a
JOIN characters c ON a.character_id = c.character_id
JOIN posts p ON a.post_id = p.post_id
WHERE
    c.name = 'Jon Snow'
    AND a.sentiment_negative_majority = 1
    AND 'Moral_Evaluation' = ANY(a.negative_reasons_majority);

-- Posts where Daenerys and Tyrion are mentioned together with opposite sentiments
SELECT DISTINCT
    p.post_id,
    p.title
FROM annotations a1
JOIN annotations a2
    ON a1.post_id = a2.post_id
JOIN characters c1 ON a1.character_id = c1.character_id
JOIN characters c2 ON a2.character_id = c2.character_id
JOIN posts p ON a1.post_id = p.post_id
WHERE
    c1.name = 'Daenerys Targaryen'
    AND c2.name = 'Tyrion Lannister'
    AND (
        (a1.sentiment_positive_majority = 1 AND a2.sentiment_negative_majority = 1)
        OR
        (a1.sentiment_negative_majority = 1 AND a2.sentiment_positive_majority = 1)
    );

-- Characters most often discussed with Moral Judgment reasons

SELECT
    c.name,
    COUNT(*) AS moral_judgment_mentions
FROM annotations a
JOIN characters c ON a.character_id = c.character_id
WHERE
    'Moral_Evaluation' = ANY(a.positive_reasons_majority)
    OR
    'Moral_Evaluation' = ANY(a.negative_reasons_majority)
GROUP BY c.name
ORDER BY moral_judgment_mentions DESC;


-- reason distribution for Daenerys Targaryen
SELECT
    reason,
    COUNT(*) AS count
FROM (
    SELECT unnest(positive_reasons_majority) AS reason
    FROM annotations a
    JOIN characters c ON a.character_id = c.character_id
    WHERE c.name = 'Daenerys Targaryen'
      AND a.sentiment_positive_majority = 1

    UNION ALL

    SELECT unnest(negative_reasons_majority) AS reason
    FROM annotations a
    JOIN characters c ON a.character_id = c.character_id
    WHERE c.name = 'Daenerys Targaryen'
      AND a.sentiment_negative_majority = 1
) reasons
GROUP BY reason
ORDER BY count DESC;

-- year-wise reason distribution for Daenerys Targaryen

SELECT
    date_part('year', to_timestamp(p.created_utc)) AS year,
    reason,
    COUNT(*) AS count
FROM annotations a
JOIN posts p ON a.post_id = p.post_id
JOIN characters c ON a.character_id = c.character_id
JOIN LATERAL (
    SELECT unnest(
        COALESCE(a.positive_reasons_majority, '{}') ||
        COALESCE(a.negative_reasons_majority, '{}')
    ) AS reason
) r ON TRUE
WHERE c.name = 'Daenerys Targaryen'
GROUP BY year, reason
ORDER BY year, count DESC;

-- season-wise reason distribution for Daenerys Targaryen
SELECT
    s.season_number,
    reason,
    COUNT(*) AS count
FROM annotations a
JOIN posts p ON a.post_id = p.post_id
JOIN seasons s ON p.season_id = s.season_id
JOIN characters c ON a.character_id = c.character_id
JOIN LATERAL (
    SELECT unnest(
        COALESCE(a.positive_reasons_majority, '{}') ||
        COALESCE(a.negative_reasons_majority, '{}')
    ) AS reason
) r ON TRUE
WHERE c.name = 'Daenerys Targaryen'
GROUP BY s.season_number, reason
ORDER BY s.season_number, count DESC;
