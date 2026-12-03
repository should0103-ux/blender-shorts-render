# Creator Studio — Implementation Architecture v1

## Product contract

Build an autonomous, 3D-first YouTube Shorts production system around the existing Blender project.

- Target format: vertical 9:16, 1080x1920, 30 fps, 15–60 seconds.
- Production: procedural Blender scenes and Three.js scenes only; no AI-generated video footage.
- Editing/export: FFmpeg; optional Remotion for deterministic title/caption overlays.
- Intelligence: analyse public channel metadata and authorised/licensed reference material; extract general creative patterns, not scripts, footage, thumbnails, voices, or a creator's identity.
- Publishing: YouTube OAuth for the user's own channel.
- Autonomy: scheduled research and production jobs; publish only after automated factual, rights, technical and policy gates pass. Provide a kill switch and spending limits.

## Existing repository baseline

The connected repository is `should0103-ux/blender-shorts-render`, default branch `main`. Its README describes a procedural Blender short, scene/shot scripts, and a chunked render workflow. The repository tree includes existing Blender build/render scripts, motion scripts, voice assets, and GitHub Actions workflows. Preserve these assets and refactor incrementally; do not replace the working scene builder before regression tests exist.

## Deployment truth and boundaries

GitHub is the source-control and job-control plane, not a permanent compute host.

- GitHub Pages: static dashboard only. It cannot run Python, Blender, a database, or an always-on API.
- GitHub Actions: scheduled and event-driven finite jobs. Use it for channel scans, analysis batches, short renders, QA, and upload jobs within runner time/quota limits.
- Codespaces: development and debugging only; not a 24/7 production worker.
- Supabase (Postgres + pgvector): persistent application state and retrieval index.
- S3-compatible object storage (Cloudflare R2 or equivalent): generated assets and final MP4s. Never commit renders or large generated media to Git.
- If sustained rendering or an always-on API becomes necessary, add a dedicated worker/API host later. This is an explicit scale-up, not something GitHub Pages or free Actions can guarantee.

## Runtime design

Use a durable, resumable state machine. Each workflow stage writes its status and output references to Postgres before the next stage begins.

States:
`queued -> researching -> scripting -> storyboarding -> scene_building -> rendering -> assembling -> qa -> ready_to_publish -> published`
Failure states: `retryable_failed`, `blocked_rights`, `blocked_facts`, `blocked_quality`, `cancelled`.

Each task must be idempotent, carry a unique idempotency key, have bounded retries, record provider/model/version, and store logs plus artifact URIs. A retry resumes from the last successful checkpoint rather than repeating all stages.

## Agent contracts

1. Channel Scout: discover channel/video metadata through permitted YouTube API methods; record IDs, titles, descriptions, publication dates, durations and public statistics where allowed.
2. Reference Analyst: analyse user-owned, licensed, or otherwise authorised source material. For public channels without media rights, limit analysis to permitted metadata and accessible descriptions/transcripts; do not scrape or download video/audio in violation of YouTube terms.
3. Pattern Analyst: extract abstract patterns such as topic clusters, narrative structures, pacing ranges and visual-design principles. Never copy scripts, shots, thumbnails, audio, or distinctive protected expression.
4. Creator Brain: versioned creative profile plus evidence links, confidence values and provenance.
5. Topic Researcher: propose original subjects and collect reliable factual sources.
6. Idea Agent: rank original concepts for novelty, feasibility, audience relevance and evidence strength.
7. Script Agent: create original narration with claims linked to research sources.
8. Storyboard Agent: produce timestamped shots with scene purpose, camera, lighting, 3D assets, action, narration and sound cues.
9. Blender/Three.js Agent: translate validated shot specifications into deterministic scene code.
10. Voice Agent: call a configured TTS provider using a licensed/consented voice; never imitate a reference creator's voice.
11. Assembly Agent: render shots, align voice/music/SFX, captions and export using FFmpeg.
12. QA Agent: verify duration, aspect ratio, frame rate, audio/video sync, clipping, black frames, caption bounds, missing assets, factual references and rights provenance.
13. Publisher: upload only videos whose automated gates pass and whose channel OAuth grant is valid.
14. Learning Agent: compare the user's own channel analytics with prior predictions; propose versioned creative-profile changes. Do not treat competitor private retention metrics as available.

## Recommended technology

- Python 3.12 + FastAPI for API and agent services.
- Pydantic v2 for all agent input/output contracts.
- PostgreSQL + pgvector (Supabase) for persistence and retrieval.
- GitHub Actions for scheduled/event-driven jobs.
- Blender headless Python for 3D scene generation/rendering.
- Three.js for browser-native 3D previews or selected scene rendering.
- FFmpeg for final assembly, audio mix and encoding.
- Optional Remotion for deterministic captions and graphics; not required for the first MVP.
- YouTube Data API v3 and YouTube Analytics API with OAuth for the owner's channel.
- Configurable LLM provider (OpenAI or Gemini) and TTS provider behind adapters.
- S3-compatible object storage for MP4s, audio, thumbnails, render frames and analysis artefacts.

## Database schema (PostgreSQL)

Use UUID primary keys, UTC timestamps, JSONB for versioned structured payloads, and foreign keys with explicit deletion rules.

### channels
- id UUID PK
- platform TEXT CHECK ('youtube')
- external_channel_id TEXT UNIQUE
- handle TEXT
- display_name TEXT
- channel_role TEXT CHECK ('reference','owned')
- oauth_connection_id UUID NULL
- scan_cursor JSONB
- created_at, updated_at TIMESTAMPTZ

### videos
- id UUID PK
- channel_id UUID FK channels
- external_video_id TEXT
- title TEXT
- description TEXT
- published_at TIMESTAMPTZ
- duration_seconds INTEGER
- public_metrics JSONB
- source_permissions JSONB
- analysis_status TEXT
- UNIQUE(channel_id, external_video_id)

### channel_profiles
- id UUID PK
- channel_id UUID FK channels
- version INTEGER
- profile JSONB
- evidence JSONB
- confidence NUMERIC
- created_at TIMESTAMPTZ
- UNIQUE(channel_id, version)

### research_items
- id UUID PK
- project_id UUID NULL (add FK to projects after the projects table exists in the migration)
- url TEXT
- publisher TEXT
- title TEXT
- accessed_at TIMESTAMPTZ
- claims JSONB
- reliability_score NUMERIC
- notes TEXT

### projects
- id UUID PK
- channel_id UUID FK channels
- title TEXT
- target_duration_seconds INTEGER CHECK (target_duration_seconds BETWEEN 15 AND 60)
- aspect_ratio TEXT DEFAULT '9:16'
- fps INTEGER DEFAULT 30
- status TEXT
- creator_profile_id UUID FK channel_profiles
- created_at, updated_at TIMESTAMPTZ

### ideas
- id UUID PK
- project_id UUID FK projects
- concept JSONB
- novelty_score NUMERIC
- feasibility_score NUMERIC
- evidence_score NUMERIC
- status TEXT
- created_at TIMESTAMPTZ

### scripts
- id UUID PK
- project_id UUID FK projects
- version INTEGER
- narration TEXT
- source_claims JSONB
- estimated_duration_seconds INTEGER
- created_at TIMESTAMPTZ
- UNIQUE(project_id, version)

### storyboards
- id UUID PK
- project_id UUID FK projects
- version INTEGER
- shots JSONB
- total_duration_seconds INTEGER
- created_at TIMESTAMPTZ
- UNIQUE(project_id, version)

### assets
- id UUID PK
- project_id UUID FK projects
- asset_type TEXT
- storage_uri TEXT
- checksum_sha256 TEXT
- license_provenance JSONB
- metadata JSONB
- created_at TIMESTAMPTZ

### jobs
- id UUID PK
- project_id UUID FK projects NULL
- job_type TEXT
- status TEXT
- idempotency_key TEXT UNIQUE
- attempt INTEGER DEFAULT 0
- max_attempts INTEGER DEFAULT 3
- input JSONB
- output JSONB
- error JSONB
- started_at, finished_at, created_at TIMESTAMPTZ

### quality_reports
- id UUID PK
- project_id UUID FK projects
- asset_id UUID FK assets NULL
- passed BOOLEAN
- checks JSONB
- blockers JSONB
- created_at TIMESTAMPTZ

### publications
- id UUID PK
- project_id UUID FK projects
- platform_video_id TEXT
- title TEXT
- description TEXT
- scheduled_at TIMESTAMPTZ
- published_at TIMESTAMPTZ
- status TEXT
- response JSONB

### analytics_snapshots
- id UUID PK
- publication_id UUID FK publications
- captured_at TIMESTAMPTZ
- metrics JSONB
- source TEXT
- UNIQUE(publication_id, captured_at)

### agent_events
- id UUID PK
- job_id UUID FK jobs
- agent_name TEXT
- event_type TEXT
- payload JSONB
- created_at TIMESTAMPTZ

### embeddings
- id UUID PK
- owner_type TEXT
- owner_id UUID
- chunk_text TEXT
- embedding VECTOR(1536) (adjust to selected embedding model)
- metadata JSONB
- created_at TIMESTAMPTZ

Add indexes on videos(channel_id, published_at), projects(status, created_at), jobs(status, created_at), publications(status, scheduled_at), analytics_snapshots(publication_id, captured_at), and a pgvector HNSW index on embeddings.embedding. Enable row-level security for user-owned records; never expose service-role keys to the browser.

## GitHub Actions workflow plan

- `.github/workflows/ci.yml`: lint, type checks, unit tests, schema validation, Blender script import/smoke tests.
- `.github/workflows/channel-scan.yml`: scheduled/manual metadata scan; use API quota-aware pagination.
- `.github/workflows/analyse-channel.yml`: process queued permitted analysis jobs.
- `.github/workflows/generate-short.yml`: research -> idea -> script -> storyboard; persist each checkpoint.
- `.github/workflows/render-short.yml`: Blender render chunks -> FFmpeg assembly -> QA -> object storage.
- `.github/workflows/publish-short.yml`: publish only if QA is green, provenance exists, and OAuth is valid.
- `.github/workflows/analytics.yml`: collect owner-channel analytics at defined intervals.
- `.github/workflows/daily-scheduler.yml`: enqueue work; do not attempt an infinite loop.

Use `workflow_dispatch`, `schedule`, and `repository_dispatch` as appropriate. Pin third-party Actions to full commit SHAs, use least-privilege GITHUB_TOKEN permissions, concurrency groups, timeouts, and explicit job permissions. Store API keys and OAuth refresh tokens in GitHub Actions Secrets or a dedicated secret manager. Never put credentials in repository files, frontend bundles, workflow logs, or generated prompts.

## Build sequence

### Phase 0 — Baseline and safeguards
- Inspect and run existing Blender workflow.
- Record current output settings and create a small regression render.
- Add CI and tests before refactoring existing scene code.
- Confirm repository Actions permissions, Pages settings and runner quota.

### Phase 1 — Core contracts
- Add Pydantic schemas for channel, profile, project, shot, asset, job and QA report.
- Add environment configuration and provider interfaces.
- Add structured logging, idempotency and retry handling.

### Phase 2 — Persistent storage
- Add Supabase migrations for the schema above.
- Add storage adapter for S3-compatible object storage.
- Add data retention and deletion policies.

### Phase 3 — YouTube intelligence
- Add YouTube Data API adapter and channel catalogue.
- Add quota-aware incremental scans.
- Add source-permission/provenance checks.
- Add authorised-source transcript and multimodal analysis adapters.

### Phase 4 — Creator Brain
- Build pattern extraction and evidence-linked profile versions.
- Add pgvector retrieval with profile version filters.
- Add regression evaluations to prevent profile drift.

### Phase 5 — Creative agents
- Implement research, idea, script, storyboard and director agents.
- Validate every output against JSON schemas.
- Require sources for factual claims.

### Phase 6 — 3D production
- Convert storyboard shots into Blender scene specifications.
- Reuse the existing build_scene.py, shots.py and render scripts where appropriate.
- Add reusable scene templates, asset registry and camera rigs.
- Add Three.js preview for selected scenes.
- Render in bounded chunks and resume failed chunks.

### Phase 7 — Assembly and QA
- Generate voice via a licensed TTS provider.
- Assemble video/audio/captions with FFmpeg.
- Validate 1080x1920, 30 fps, 15–60 seconds, sync, loudness, clipping, black frames and caption safe areas.
- Upload finished assets to object storage.

### Phase 8 — Publishing and learning
- Configure YouTube OAuth for the user's own channel.
- Upload with title, description, tags and made-for-kids setting determined correctly.
- Collect analytics through authorised APIs.
- Update profile only through versioned, evidence-based learning jobs.

### Phase 9 — Dashboard
- Deploy a static Next.js dashboard to GitHub Pages.
- Show channels, profiles, project states, job history, QA results and published URLs.
- Do not embed API keys in the dashboard. For secure interactive dispatch, add a small authenticated API service; otherwise trigger workflows through GitHub's authenticated Actions UI/API.

## Secrets and configuration

Expected secret names (values are configured by the repository owner, never committed):
- LLM_API_KEY
- YOUTUBE_CLIENT_ID
- YOUTUBE_CLIENT_SECRET
- YOUTUBE_REFRESH_TOKEN (or OAuth connection stored securely)
- SUPABASE_URL
- SUPABASE_SERVICE_ROLE_KEY
- S3_ENDPOINT
- S3_ACCESS_KEY_ID
- S3_SECRET_ACCESS_KEY
- TTS_API_KEY

Use separate development and production credentials. Rotate credentials after accidental exposure.

## Definition of done for MVP

1. A channel can be registered and scanned without downloading unauthorised media.
2. A versioned creative profile is created with evidence and confidence.
3. An original 30–45 second idea, sourced script and shot list are generated.
4. Blender produces a complete vertical short using procedural assets.
5. FFmpeg assembles narration, sound and captions.
6. QA produces a machine-readable report and blocks invalid output.
7. The final MP4 is stored outside Git and linked to its project record.
8. The owner can authorise YouTube upload; publishing runs only after all gates pass.
9. A failed stage can resume without duplicating prior work.
10. Analytics from the owner's channel can inform a later profile version.

## Explicit non-goals for v1

- No claim of guaranteed viral performance or 100% replication of another creator.
- No downloading/reusing competitor videos, audio, scripts or thumbnails without rights.
- No voice impersonation.
- No unlimited/24x7 compute claim from GitHub free services.
- No unattended publication when rights, facts, quality or channel settings are uncertain.


## Character motion and rigging policy (user-selected default)

Blender is installed in the GitHub rendering environment primarily to create and render character motion, not merely as a static modelling dependency. Implement the fast Mixamo workflow first; do not start with the more time-consuming Rigify workflow.

### Method 1 — Mixamo + Blender (first implementation)

Preferred pipeline for compatible humanoid characters:

1. Use a suitable character model with permission to use it. If it is not rigged, use Mixamo's auto-rigging workflow where the user has supplied/uploaded the model and completed any required Mixamo interaction.
2. Obtain separate animation FBX assets such as walking, idle, running and jumping, using the Blender-compatible FBX format and consistent frame rate (target 30 fps).
3. Import the character and its initial rig/animation into Blender.
4. Import additional animation FBXs as animation actions on the same compatible armature; avoid duplicate character meshes.
5. Preserve actions with Fake User or another explicit asset/action retention strategy.
6. Push actions into NLA tracks, configure looping and transitions, and validate root-motion behaviour.
7. Export GLB/glTF with animations enabled for use in Three.js.
8. Run automated validation: expected animation names exist, duration/frame rate are plausible, skeleton and skin bindings are intact, and a browser preview can play each clip.

### Motion rules

- Root motion is a per-shot choice: use in-place animation when the character should walk on a treadmill/within a fixed composition; use forward root movement when the character must travel through the scene. Prevent double movement by not applying both root translation and separate scene translation unintentionally.
- Loop cyclic actions cleanly and inspect the loop boundary.
- Detect foot sliding and ground penetration in preview/QA; correct root trajectory, timing or foot contact as needed.
- Use consistent armature naming and animation clip names across the asset library.

### Method 2 — Rigify fallback (not the first build target)

Use Blender Rigify only when a character cannot be prepared through the fast Mixamo path or needs custom controls:
- Add/fit a Rigify human meta-rig.
- Adjust bones to the character proportions.
- Bind mesh with appropriate weights and inspect deformation.
- Create or retarget animation actions and export validated GLB animations.

### Automation boundary

Mixamo's website upload, auto-rigging and download may require a user-operated browser session, account access, or manual confirmation. Do not assume a GitHub Actions runner can silently operate Mixamo or bypass its access controls. The automated pipeline should accept user-provided/licensed rigged FBX/GLB assets and animation files, process/import/combine/export them in Blender headlessly, and mark missing Mixamo inputs as `awaiting_assets`. Build the Blender-side FBX import, action/NLA assembly, GLB export and validation automation first. Rigify remains a later fallback.

### First character-motion milestone

Given one compatible humanoid model plus walk, idle and run animation FBXs, a GitHub Actions Blender job should:
- import one character mesh and its armature;
- attach the three actions to the same rig;
- preserve all actions and create NLA strips;
- export a GLB containing the three named animation clips;
- run a GLB validation and produce a short preview render or browser-preview artefact.
