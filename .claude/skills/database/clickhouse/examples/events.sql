CREATE TABLE skill_events
(
    ts DateTime('UTC'),
    account_id UInt64,
    action LowCardinality(String),
    units UInt32
)
ENGINE = MergeTree
ORDER BY (account_id, ts);

INSERT INTO skill_events VALUES
    ('2025-01-01 12:00:00', 1, 'view', 2),
    ('2025-01-02 12:00:00', 1, 'purchase', 3),
    ('2025-01-02 12:00:00', 2, 'purchase', 7);

SELECT throwIf(count() != 2 OR sum(units) != 5, 'wrong account totals')
FROM skill_events
WHERE account_id = 1 AND ts >= toDateTime('2025-01-01 00:00:00', 'UTC')
                    AND ts < toDateTime('2025-02-01 00:00:00', 'UTC');

EXPLAIN indexes = 1
SELECT sum(units) FROM skill_events WHERE account_id = 1;
