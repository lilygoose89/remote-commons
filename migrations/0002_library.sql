-- Public research catalogue.
-- SQLite rejects subqueries inside CHECK (a json_each probe fails at CREATE),
-- so the array shape uses scalar JSON functions. Each topic string is checked
-- by the triggers, which are allowed to read json_each.
-- official_url may be absent only when access is not_found.

PRAGMA foreign_keys = ON;

CREATE TABLE library_items (
  id TEXT PRIMARY KEY CHECK (
    length(id) BETWEEN 1 AND 80
    AND id NOT GLOB '*[^a-z0-9-]*'
    AND id NOT GLOB '-*'
    AND id NOT GLOB '*-'
    AND id NOT GLOB '*--*'
  ),
  title TEXT NOT NULL CHECK (length(trim(title)) BETWEEN 1 AND 400),
  authors TEXT CHECK (authors IS NULL OR length(trim(authors)) BETWEEN 1 AND 400),
  organization TEXT CHECK (
    organization IS NULL OR length(trim(organization)) BETWEEN 1 AND 400
  ),
  year INTEGER CHECK (year IS NULL OR (year >= 1900 AND year <= 2100)),
  pub_date TEXT CHECK (
    pub_date IS NULL
    OR pub_date GLOB '[0-9][0-9][0-9][0-9]'
    OR pub_date GLOB '[0-9][0-9][0-9][0-9]-[0-9][0-9]'
    OR pub_date GLOB '[0-9][0-9][0-9][0-9]-[0-9][0-9]-[0-9][0-9]'
  ),
  official_url TEXT CHECK (
    official_url IS NULL
    OR (
      length(official_url) BETWEEN 8 AND 500
      AND (official_url LIKE 'https://%' OR official_url LIKE 'http://%')
    )
  ),
  access TEXT NOT NULL CHECK (access IN ('free', 'registration', 'paid', 'not_found')),
  topics TEXT NOT NULL CHECK (
    json_valid(topics)
    AND json_type(topics) = 'array'
    AND json_array_length(topics) BETWEEN 1 AND 8
  ),
  last_checked TEXT NOT NULL CHECK (
    last_checked GLOB '[0-9][0-9][0-9][0-9]-[0-9][0-9]-[0-9][0-9]'
  ),
  CHECK (official_url IS NOT NULL OR access = 'not_found')
);

CREATE INDEX library_items_access ON library_items (access);
CREATE INDEX library_items_year ON library_items (year);

CREATE TRIGGER library_items_topics_insert
BEFORE INSERT ON library_items
FOR EACH ROW
BEGIN
  SELECT RAISE(ABORT, 'invalid library topic')
  WHERE EXISTS (
    SELECT 1
    FROM json_each(NEW.topics)
    WHERE json_each.type != 'text'
      OR length(json_each.value) = 0
      OR json_each.value GLOB '*[^a-z0-9-]*'
      OR json_each.value GLOB '-*'
      OR json_each.value GLOB '*-'
      OR json_each.value GLOB '*--*'
  );
END;

CREATE TRIGGER library_items_topics_update
BEFORE UPDATE OF topics ON library_items
FOR EACH ROW
BEGIN
  SELECT RAISE(ABORT, 'invalid library topic')
  WHERE EXISTS (
    SELECT 1
    FROM json_each(NEW.topics)
    WHERE json_each.type != 'text'
      OR length(json_each.value) = 0
      OR json_each.value GLOB '*[^a-z0-9-]*'
      OR json_each.value GLOB '-*'
      OR json_each.value GLOB '*-'
      OR json_each.value GLOB '*--*'
  );
END;
