# Topic + Script Department — implementation checkpoint

## Implemented in this branch
- Five specialist role contracts are registered in `creator_studio.topic_script.AGENT_ROLES`.
- SQLite schema creates durable channel, video, transcript, transcript-file, analysis, idea, script, job, agent-event and citation tables.
- Channel and video upserts are idempotent.
- Transcript records are SHA-256 deduplicated and retain source type, source reference, retrieval timestamp and optional archive mapping.
- ZIP ingestion supports TXT, Markdown, SRT, VTT and JSON; rejects path traversal and files over 10 MiB; reports unmatched and rejected members.
- Transcript status values match the canonical handoff: available, user_supplied, permission_required, not_available, not_checked.
- CLI supports database initialisation and inventory export:
  `python -m creator_studio.topic_script init data/creator_studio.sqlite3`
  `python -m creator_studio.topic_script inventory data/creator_studio.sqlite3`

## Verification
The implementation was locally exercised against an in-memory/temp SQLite database. Unit coverage checks idempotent channel/video registration, transcript hash deduplication, VTT cleanup, ZIP ingestion and path traversal rejection.

## Explicitly not implemented yet
- YouTube channel identity resolution and public video inventory adapter.
- OAuth/API credentials and authorised transcript acquisition.
- LLM/provider-backed agent execution, topic scoring, factual research and script generation.
- Supabase/Postgres migration and object-storage adapter.
- Dashboard and production workflow orchestration.

These are separate next increments. No third-party video is downloaded or scraped. Public visibility alone does not grant caption-download permission. The existing Blender build/render scripts and workflows remain untouched.
