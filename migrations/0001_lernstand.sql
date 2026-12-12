-- Lernstand für interaktive Lernmodule (D1-Datenbank "berning-ai-lernstand", Bindung LERNSTAND)
-- Nur Kurscode, selbst gewählter Spitzname, Übung, Punkte, Fehler-Kennungen und Zeitpunkt.
CREATE TABLE IF NOT EXISTS ergebnisse (
  kurs     TEXT NOT NULL,
  nick     TEXT NOT NULL,
  kapitel  TEXT NOT NULL,
  uebung   TEXT NOT NULL,
  punkte   INTEGER NOT NULL,
  max      INTEGER NOT NULL,
  fehler   TEXT,
  versuche INTEGER NOT NULL DEFAULT 1,
  zeit     TEXT NOT NULL,
  PRIMARY KEY (kurs, nick, uebung)
);
CREATE INDEX IF NOT EXISTS idx_ergebnisse_kurs ON ergebnisse (kurs);
