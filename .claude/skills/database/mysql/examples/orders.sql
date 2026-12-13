CREATE TEMPORARY TABLE skill_orders (
    id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT PRIMARY KEY,
    account_id BIGINT UNSIGNED NOT NULL,
    created_at DATETIME NOT NULL,
    total_cents BIGINT NOT NULL CHECK (total_cents >= 0),
    INDEX skill_orders_account_created_idx (account_id, created_at DESC, id DESC)
) ENGINE=InnoDB;

INSERT INTO skill_orders (account_id, created_at, total_cents) VALUES
    (1, '2025-01-01 00:00:00', 250),
    (1, '2025-01-02 00:00:00', 700),
    (2, '2025-01-03 00:00:00', 900);

START TRANSACTION;
UPDATE skill_orders SET total_cents = 999 WHERE id = 1;
ROLLBACK;

SELECT id, total_cents FROM skill_orders
WHERE account_id = 1 ORDER BY created_at DESC, id DESC LIMIT 20;
EXPLAIN SELECT id, total_cents FROM skill_orders
WHERE account_id = 1 ORDER BY created_at DESC, id DESC LIMIT 20;
DROP TEMPORARY TABLE skill_orders;
