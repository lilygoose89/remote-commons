-- Optional free reading URL. Empty on most rows.
-- A column CHECK cannot use a subquery, so this one only looks at free_url.
-- The API rejects a free_url unless access is free.

ALTER TABLE library_items ADD COLUMN free_url TEXT CHECK (
  free_url IS NULL
  OR (
    length(free_url) BETWEEN 8 AND 500
    AND (free_url LIKE 'https://%' OR free_url LIKE 'http://%')
  )
);
