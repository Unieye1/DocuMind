
WITH ranked_chunks AS (
    SELECT
        dc.id,
        d.filename AS document_name,
        dc.document_id,
        dc.page_number,
        dc.chunk_index,
        dc.chunk_text,

        paradedb.score(dc.id) AS bm25_score,

        ROW_NUMBER() OVER (
            ORDER BY paradedb.score(dc.id) DESC
        ) AS bm25_rank

    FROM document_chunks dc

    JOIN documents d
        ON d.id = dc.document_id

    JOIN conversation_documents cd
        ON cd.document_id = dc.document_id

    JOIN conversations c
        ON c.id = cd.conversation_id

    WHERE cd.conversation_id = $1
      AND c.user_id = $2
      AND d.user_id = $2
      AND dc.chunk_text @@@ $3
)

SELECT *
FROM ranked_chunks
ORDER BY bm25_rank
LIMIT 10;
