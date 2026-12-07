-- Evidence database. Every death, count and model figure must cite a source.
PRAGMA foreign_keys = ON;
CREATE TABLE source (
  id TEXT PRIMARY KEY, outlet TEXT NOT NULL, title TEXT NOT NULL, published TEXT,
  url TEXT NOT NULL CHECK (url LIKE 'https://%'),
  access TEXT NOT NULL CHECK (access IN ('read', 'not read')));   -- did we read it, or rely on others quoting it?
CREATE TABLE person (
  id INTEGER PRIMARY KEY, name TEXT NOT NULL UNIQUE, age TEXT,
  month TEXT NOT NULL CHECK (month GLOB '20[0-9][0-9]-[01][0-9]'), when_text TEXT NOT NULL,
  date_basis TEXT NOT NULL CHECK (date_basis IN ('day', 'month', 'approx', 'latest')),  -- latest = last month it can have been
  place TEXT NOT NULL, country TEXT NOT NULL,
  lat REAL NOT NULL CHECK (lat BETWEEN -90 AND 90), lon REAL NOT NULL CHECK (lon BETWEEN -180 AND 180),
  place_basis TEXT NOT NULL CHECK (place_basis IN ('place', 'area', 'country')),
  cause TEXT NOT NULL CHECK (cause IN ('hiv', 'hunger', 'malaria', 'cholera', 'birth', 'other')),
  link TEXT NOT NULL CHECK (link IN ('health', 'account', 'uncertain')),                -- who ties the death to the cuts
  summary TEXT NOT NULL);
CREATE TABLE person_source (
  person_id INTEGER NOT NULL REFERENCES person, source_id TEXT NOT NULL REFERENCES source, PRIMARY KEY (person_id, source_id));
CREATE TABLE local_count (
  id INTEGER PRIMARY KEY, label TEXT NOT NULL, n INTEGER NOT NULL CHECK (n > 0),
  month TEXT NOT NULL CHECK (month GLOB '20[0-9][0-9]-[01][0-9]'), period TEXT NOT NULL,
  place TEXT NOT NULL, country TEXT NOT NULL, lat REAL NOT NULL, lon REAL NOT NULL,
  kind TEXT NOT NULL CHECK (kind IN ('attributed', 'measured', 'rise', 'total')),
  summary TEXT NOT NULL);
CREATE TABLE count_source (
  count_id INTEGER NOT NULL REFERENCES local_count, source_id TEXT NOT NULL REFERENCES source, PRIMARY KEY (count_id, source_id));
CREATE TABLE claim (
  id INTEGER PRIMARY KEY, month TEXT NOT NULL, when_text TEXT NOT NULL,
  kind TEXT NOT NULL CHECK (kind IN ('event', 'denial')), who TEXT, text TEXT NOT NULL,
  source_id TEXT NOT NULL REFERENCES source);
CREATE TABLE model_country (
  polygon TEXT PRIMARY KEY, aid_2024_musd INTEGER, cut_pct INTEGER,
  gross INTEGER NOT NULL, net INTEGER NOT NULL,                                          -- lives a year no longer saved
  source_id TEXT NOT NULL REFERENCES source);
