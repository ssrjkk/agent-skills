-- Requires the vector extension already installed in a disposable PostgreSQL DB.
BEGIN;
CREATE TEMP TABLE skill_docs (
    id bigint PRIMARY KEY,
    scope text NOT NULL,
    embedding vector(2) NOT NULL
);
INSERT INTO skill_docs VALUES (1, 'a', '[1,0]'), (2, 'b', '[1,0.01]'), (3, 'a', '[0,1]');
SELECT id, 1 - (embedding <=> '[1,0]'::vector) AS cosine_similarity
FROM skill_docs WHERE scope = 'a'
ORDER BY embedding <=> '[1,0]'::vector LIMIT 2;
ROLLBACK;
