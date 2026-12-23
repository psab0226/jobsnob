CREATE TABLE tracker_versions (
 owner TEXT NOT NULL,
 revision INTEGER NOT NULL,
 request_id TEXT NOT NULL,
 request_hash TEXT NOT NULL,
 body TEXT NOT NULL,
 created_at TEXT NOT NULL,
 PRIMARY KEY(owner, revision),
 UNIQUE(owner, request_id)
);
