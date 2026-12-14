
WITH top_chunks AS (
    SELECT
        dc.id,
        d.filename AS document_name,
        dc.document_id,
        dc.page_number,
        dc.chunk_index,
        dc.chunk_text,

        dc.chunk_text_tsv <@> to_bm25query(
            to_tsvector('english', $3),
            'document_chunks_bm25_idx'::regclass
        ) AS bm25_score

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

    ORDER BY bm25_score ASC
    LIMIT 10
)

SELECT
    *,
    ROW_NUMBER() OVER (
        ORDER BY bm25_score ASC
    ) AS bm25_rank

FROM top_chunks
ORDER BY bm25_rank;
