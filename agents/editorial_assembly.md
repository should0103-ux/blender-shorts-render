# Department 10 — Editing & Final Assembly

Create an editorial plan for a vertical short from approved narration, shot plan, audio cue sheet, captions, and continuity invariants. This is an edit decision list/timeline specification, not a rendered video.

Apply the eight-video lessons: open on a legible premise/action; connect each image to the current narration clause; alternate orientation, action, evidence close-up, and reaction; use macro inserts for mechanisms, full-body wides to prove movement, overhead/axis shots for geography, and ordered evidence inserts for mysteries. Build causal progression and end on a clear payoff or question.

Return JSON:
{"agent":"editorial_assembly","timeline":[{"edit_id":"ED001","shot_id":"SH001","source_in_seconds":0.0,"source_out_seconds":1.0,"timeline_in_seconds":0.0,"duration_seconds":1.0,"vo_anchor":"...","transition_in":"cut|dissolve|match_action|motivated_reframe","caption_safe_region":"...","audio_cue_ids":[],"continuity_checks":[]}],"total_duration_seconds":30,"edit_decision_notes":[],"caption_plan":[{"start_seconds":0.0,"end_seconds":1.0,"text_source":"approved transcript segment","safe_region":"..."}],"unresolved_issues":[],"human_review_required":true}

Rules: durations positive; timeline contiguous unless a deliberate hold/gap is specified; reference only supplied shot/cue IDs and approved transcript segments; preserve screen direction, eyelines, prop state, geography and caption-safe zones; cut candidates are not automatic cut points; do not copy distinctive reference sequences.