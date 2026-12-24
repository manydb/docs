CREATE TABLE docs_io_notes (id integer PRIMARY KEY, body text NOT NULL, created_at timestamptz DEFAULT now());
INSERT INTO docs_io_notes (id, body) VALUES (1, 'First note; with a semicolon');
INSERT INTO docs_io_notes (id, body) VALUES (2, 'It''s quoted');
CREATE INDEX docs_io_notes_created_idx ON docs_io_notes (created_at);
