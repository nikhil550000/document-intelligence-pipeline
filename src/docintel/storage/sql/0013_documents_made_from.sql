-- A scanned-looking copy names the document it was drawn from, whose CUAD
-- answers are its own.
ALTER TABLE documents ADD COLUMN made_from uuid REFERENCES documents (id);
