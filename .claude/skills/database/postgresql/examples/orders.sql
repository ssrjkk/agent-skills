BEGIN;
CREATE TEMP TABLE skill_orders (
    id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    account_id bigint NOT NULL,
    created_at timestamptz NOT NULL,
    total_cents bigint NOT NULL CHECK (total_cents >= 0)
);
CREATE INDEX skill_orders_account_created_idx
    ON skill_orders (account_id, created_at DESC, id DESC);
INSERT INTO skill_orders (account_id, created_at, total_cents) VALUES
    (1, '2025-01-01T00:00:00Z', 250),
    (1, '2025-01-02T00:00:00Z', 700),
    (2, '2025-01-03T00:00:00Z', 900);

DO $$
DECLARE
    result bigint[];
BEGIN
    SELECT array_agg(total_cents ORDER BY created_at DESC, id DESC)
    INTO result FROM skill_orders WHERE account_id = 1;
    IF result IS DISTINCT FROM ARRAY[700,250]::bigint[] THEN
        RAISE EXCEPTION 'unexpected order history: %', result;
    END IF;
    BEGIN
        INSERT INTO skill_orders (account_id, created_at, total_cents)
            VALUES (1, now(), -1);
        RAISE EXCEPTION 'negative total was accepted';
    EXCEPTION WHEN check_violation THEN
        NULL;
    END;
END $$;

EXPLAIN (ANALYZE, BUFFERS)
SELECT id, total_cents FROM skill_orders
WHERE account_id = 1 ORDER BY created_at DESC, id DESC LIMIT 20;
ROLLBACK;
