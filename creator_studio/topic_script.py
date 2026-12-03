"""Durable Topic + Script MVP storage. Standard-library only; no unauthorised media fetching."""
from __future__ import annotations
import argparse, hashlib, json, re, sqlite3, zipfile
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import PurePosixPath
from typing import Any

SCHEMA_VERSION = 1
STATUSES = {"available", "user_supplied", "permission_required", "not_available", "not_checked"}
SUPPORTED = {".txt", ".md", ".srt", ".vtt", ".json"}
AGENT_ROLES = {
    "topic_discovery": "Find original topics; attach evidence, category, premise and feasibility.",
    "story_structure": "Map authorised narratives into abstract beats; separate observations from hypotheses.",
    "hook_analysis": "Classify opening-hook patterns without copying distinctive wording or shots.",
    "script_research": "Verify factual claims; attach source URLs, access dates and confidence.",
    "original_script_writer": "Write original narration with beat map, target duration and originality notes.",
}
def now():
    return datetime.now(timezone.utc).isoformat()
def js(v):
    return json.dumps(v, ensure_ascii=False, sort_keys=True)
def clean_transcript(text: str) -> str:
    text = text.replace("\ufeff", "")
    text = re.sub(r"(?m)^\s*\d+\s*$", "", text)
    text = re.sub(r"(?m)^\s*(?:WEBVTT|NOTE).*$", "", text)
    text = re.sub(r"(?m)^\s*\d{2}:\d{2}:\d{2}[,.]\d{3}\s+-->.*$", "", text)
    text = re.sub(r"(?m)^\s*\d{2}:\d{2}\.\d{3}\s+-->.*$", "", text)
    text = re.sub(r"<[^>]+>", "", text)
    return re.sub(r"\n{3,}", "\n\n", text).strip()

@dataclass(frozen=True)
class IngestReport:
    added: int
    duplicates: int
    unmatched: tuple[str, ...]
    rejected: tuple[str, ...]

class TopicScriptStore:
    def __init__(self, database: str):
        self.db = sqlite3.connect(database)
        self.db.row_factory = sqlite3.Row
        self.db.execute("PRAGMA foreign_keys=ON")
        self.db.executescript("""
        CREATE TABLE IF NOT EXISTS schema_meta(key TEXT PRIMARY KEY,value TEXT NOT NULL);
        INSERT OR IGNORE INTO schema_meta VALUES('schema_version','1');
        CREATE TABLE IF NOT EXISTS channels(
          id INTEGER PRIMARY KEY, external_channel_id TEXT UNIQUE, canonical_url TEXT NOT NULL,
          handle TEXT, display_name TEXT, channel_role TEXT NOT NULL CHECK(channel_role IN ('reference','owned')),
          identity_status TEXT NOT NULL DEFAULT 'unverified', provenance TEXT NOT NULL DEFAULT '{}',
          created_at TEXT NOT NULL, updated_at TEXT NOT NULL);
        CREATE TABLE IF NOT EXISTS videos(
          id INTEGER PRIMARY KEY, channel_id INTEGER NOT NULL REFERENCES channels(id) ON DELETE CASCADE,
          external_video_id TEXT NOT NULL, title TEXT NOT NULL, url TEXT NOT NULL, published_at TEXT,
          duration_seconds INTEGER, views INTEGER, topic_tags TEXT NOT NULL DEFAULT '[]',
          metadata_provenance TEXT NOT NULL DEFAULT '{}',
          transcript_status TEXT NOT NULL DEFAULT 'not_checked'
            CHECK(transcript_status IN ('available','user_supplied','permission_required','not_available','not_checked')),
          created_at TEXT NOT NULL, updated_at TEXT NOT NULL,
          UNIQUE(channel_id,external_video_id));
        CREATE TABLE IF NOT EXISTS transcripts(
          id INTEGER PRIMARY KEY, video_id INTEGER NOT NULL REFERENCES videos(id) ON DELETE CASCADE,
          source_type TEXT NOT NULL CHECK(source_type IN ('official','authorised','user_supplied')),
          source_ref TEXT, language TEXT, text TEXT NOT NULL, sha256 TEXT NOT NULL, retrieved_at TEXT NOT NULL,
          UNIQUE(video_id,sha256));
        CREATE TABLE IF NOT EXISTS transcript_files(
          id INTEGER PRIMARY KEY, transcript_id INTEGER NOT NULL REFERENCES transcripts(id) ON DELETE CASCADE,
          archive_name TEXT NOT NULL, archive_member TEXT NOT NULL, sha256 TEXT NOT NULL,
          UNIQUE(archive_name,archive_member));
        CREATE TABLE IF NOT EXISTS video_analyses(
          id INTEGER PRIMARY KEY, video_id INTEGER NOT NULL REFERENCES videos(id) ON DELETE CASCADE,
          transcript_id INTEGER REFERENCES transcripts(id) ON DELETE SET NULL, version INTEGER NOT NULL,
          analysis TEXT NOT NULL, evidence TEXT NOT NULL DEFAULT '[]', confidence REAL, created_at TEXT NOT NULL,
          UNIQUE(video_id,version));
        CREATE TABLE IF NOT EXISTS ideas(
          id INTEGER PRIMARY KEY, title TEXT NOT NULL, premise TEXT NOT NULL, category TEXT, hook TEXT,
          narrative_structure TEXT, target_duration_seconds INTEGER NOT NULL
            CHECK(target_duration_seconds BETWEEN 15 AND 60), source_refs TEXT NOT NULL DEFAULT '[]',
          originality_notes TEXT NOT NULL DEFAULT '', status TEXT NOT NULL DEFAULT 'draft', created_at TEXT NOT NULL);
        CREATE TABLE IF NOT EXISTS scripts(
          id INTEGER PRIMARY KEY, idea_id INTEGER REFERENCES ideas(id) ON DELETE SET NULL,
          version INTEGER NOT NULL, narration TEXT NOT NULL, estimated_duration_seconds INTEGER NOT NULL,
          source_claims TEXT NOT NULL DEFAULT '[]', originality_check TEXT NOT NULL DEFAULT '',
          created_at TEXT NOT NULL, UNIQUE(idea_id,version));
        CREATE TABLE IF NOT EXISTS jobs(
          id INTEGER PRIMARY KEY, job_type TEXT NOT NULL, idempotency_key TEXT NOT NULL UNIQUE,
          status TEXT NOT NULL DEFAULT 'queued', input TEXT NOT NULL DEFAULT '{}', output TEXT,
          error TEXT, created_at TEXT NOT NULL, updated_at TEXT NOT NULL);
        CREATE TABLE IF NOT EXISTS agent_events(
          id INTEGER PRIMARY KEY, job_id INTEGER REFERENCES jobs(id) ON DELETE CASCADE,
          agent_name TEXT NOT NULL, event_type TEXT NOT NULL, payload TEXT NOT NULL DEFAULT '{}',
          created_at TEXT NOT NULL);
        CREATE TABLE IF NOT EXISTS source_citations(
          id INTEGER PRIMARY KEY, video_id INTEGER REFERENCES videos(id) ON DELETE CASCADE,
          url TEXT NOT NULL, title TEXT, publisher TEXT, accessed_at TEXT NOT NULL, claim TEXT, confidence REAL);
        CREATE INDEX IF NOT EXISTS idx_videos_channel_date ON videos(channel_id,published_at);
        CREATE INDEX IF NOT EXISTS idx_transcripts_video ON transcripts(video_id);
        CREATE INDEX IF NOT EXISTS idx_jobs_status_date ON jobs(status,created_at);
        """)
        self.db.commit()

    def close(self):
        self.db.close()

    def register_channel(self, canonical_url: str, channel_role: str,
                         external_channel_id: str | None = None, handle: str | None = None,
                         display_name: str | None = None, identity_status: str = "unverified",
                         provenance: dict | None = None) -> int:
        stamp = now()
        row = self.db.execute("""SELECT id FROM channels
          WHERE (external_channel_id=? AND ? IS NOT NULL) OR canonical_url=? ORDER BY id LIMIT 1""",
          (external_channel_id, external_channel_id, canonical_url)).fetchone()
        if row:
            cid = int(row["id"])
            self.db.execute("""UPDATE channels SET external_channel_id=COALESCE(?,external_channel_id),
              canonical_url=?,handle=?,display_name=?,channel_role=?,identity_status=?,provenance=?,updated_at=?
              WHERE id=?""", (external_channel_id,canonical_url,handle,display_name,channel_role,
              identity_status,js(provenance or {}),stamp,cid))
        else:
            cur = self.db.execute("""INSERT INTO channels(external_channel_id,canonical_url,handle,
              display_name,channel_role,identity_status,provenance,created_at,updated_at)
              VALUES(?,?,?,?,?,?,?,?,?)""", (external_channel_id,canonical_url,handle,display_name,
              channel_role,identity_status,js(provenance or {}),stamp,stamp))
            cid = int(cur.lastrowid)
        self.db.commit()
        return cid

    def upsert_video(self, channel_id: int, external_video_id: str, title: str, url: str, **meta: Any) -> int:
        stamp = now()
        status = meta.get("transcript_status") or "not_checked"
        if status not in STATUSES: raise ValueError(f"Invalid transcript status: {status}")
        self.db.execute("""INSERT INTO videos(channel_id,external_video_id,title,url,published_at,
          duration_seconds,views,topic_tags,metadata_provenance,transcript_status,created_at,updated_at)
          VALUES(?,?,?,?,?,?,?,?,?,?,?,?) ON CONFLICT(channel_id,external_video_id) DO UPDATE SET
          title=excluded.title,url=excluded.url,published_at=excluded.published_at,
          duration_seconds=excluded.duration_seconds,views=excluded.views,topic_tags=excluded.topic_tags,
          metadata_provenance=excluded.metadata_provenance,updated_at=excluded.updated_at""",
          (channel_id,external_video_id,title,url,meta.get("published_at"),meta.get("duration_seconds"),
           meta.get("views"),js(meta.get("topic_tags",[])),js(meta.get("metadata_provenance",{})),
           status,stamp,stamp))
        row = self.db.execute("SELECT id FROM videos WHERE channel_id=? AND external_video_id=?",
                              (channel_id,external_video_id)).fetchone()
        self.db.commit()
        return int(row["id"])

    def add_transcript(self, video_id: int, text: str, source_type: str,
                       source_ref: str | None = None, language: str | None = None,
                       archive_name: str | None = None, archive_member: str | None = None):
        if source_type not in {"official","authorised","user_supplied"}:
            raise ValueError("source_type must be official, authorised or user_supplied")
        cleaned = clean_transcript(text)
        digest = hashlib.sha256(cleaned.encode("utf-8")).hexdigest()
        cur = self.db.execute("""INSERT OR IGNORE INTO transcripts
          (video_id,source_type,source_ref,language,text,sha256,retrieved_at) VALUES(?,?,?,?,?,?,?)""",
          (video_id,source_type,source_ref,language,cleaned,digest,now()))
        row = self.db.execute("SELECT id FROM transcripts WHERE video_id=? AND sha256=?",
                              (video_id,digest)).fetchone()
        if archive_name and archive_member:
            self.db.execute("""INSERT OR IGNORE INTO transcript_files
              (transcript_id,archive_name,archive_member,sha256) VALUES(?,?,?,?)""",
              (row["id"],archive_name,archive_member,digest))
        self.db.execute("UPDATE videos SET transcript_status=?,updated_at=? WHERE id=?",
          ("user_supplied" if source_type=="user_supplied" else "available",now(),video_id))
        self.db.commit()
        return int(row["id"]), cur.rowcount == 1

    def ingest_zip(self, zip_path: str, video_mapping: dict[str,str],
                   source_type: str = "user_supplied") -> IngestReport:
        added = duplicates = 0
        unmatched, rejected = [], []
        archive_name = PurePosixPath(zip_path).name
        with zipfile.ZipFile(zip_path) as archive:
            for info in archive.infolist():
                name = info.filename
                path = PurePosixPath(name)
                if info.is_dir(): continue
                if path.is_absolute() or ".." in path.parts or "\\" in name:
                    rejected.append(name); continue
                if path.suffix.lower() not in SUPPORTED: continue
                external_id = video_mapping.get(path.stem)
                video = self.db.execute("SELECT id FROM videos WHERE external_video_id=? LIMIT 1",
                                         (external_id,)).fetchone() if external_id else None
                if not video:
                    unmatched.append(name); continue
                try:
                    raw = archive.read(info)
                    if len(raw) > 10*1024*1024: rejected.append(name); continue
                    value = raw.decode("utf-8-sig")
                    if path.suffix.lower()==".json":
                        payload = json.loads(value)
                        if isinstance(payload,dict): value = payload.get("text") or payload.get("transcript") or ""
                        elif isinstance(payload,list):
                            value = "\n".join(str(x.get("text","")) for x in payload if isinstance(x,dict))
                    _, inserted = self.add_transcript(int(video["id"]),value,source_type,
                        source_ref=f"{archive_name}:{name}",archive_name=archive_name,archive_member=name)
                    added += int(inserted); duplicates += int(not inserted)
                except (UnicodeDecodeError,json.JSONDecodeError):
                    rejected.append(name)
        return IngestReport(added,duplicates,tuple(unmatched),tuple(rejected))

    def inventory(self):
        rows = self.db.execute("""SELECT c.display_name,c.canonical_url,c.channel_role,c.identity_status,
          v.external_video_id,v.title,v.url,v.published_at,v.duration_seconds,v.views,v.transcript_status
          FROM videos v JOIN channels c ON c.id=v.channel_id ORDER BY v.published_at DESC,v.id""")
        return [dict(row) for row in rows]

@dataclass(frozen=True)
class IngestReport:
    added: int
    duplicates: int
    unmatched: tuple[str,...]
    rejected: tuple[str,...]

def main():
    parser = argparse.ArgumentParser(description="Creator Studio Topic + Script MVP")
    sub = parser.add_subparsers(dest="cmd",required=True)
    init = sub.add_parser("init"); init.add_argument("database")
    inv = sub.add_parser("inventory"); inv.add_argument("database")
    args = parser.parse_args()
    store = TopicScriptStore(args.database)
    try:
        if args.cmd=="init":
            print(js({"ok":True,"schema_version":SCHEMA_VERSION,"agents":list(AGENT_ROLES)}))
        else: print(json.dumps(store.inventory(),ensure_ascii=False,indent=2))
    finally: store.close()
if __name__=="__main__": main()
