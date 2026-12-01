# FILE 01: MASTER 84-JOB FORENSIC ANALYSIS SPECIFICATION (17-VIDEO CORPUS)

> **INPUT ORDER:** `01 of 04` — Hand **ONLY THIS FILE** to Claude first.  
> **HARD BOUNDARY:** Claude stays **100% locked inside Stage 1 (Forensic Analysis)** until all **84 atomic jobs** have been executed across **all 17 reference videos**, saved in GitHub, verified, and committed. Do **NOT** invent build code, do **NOT** compile skills, and do **NOT** start the 4-video bake-off until the user hands you **File 02**.

---

## 1. Mission & Non-Negotiable Operating Laws

You are reverse-engineering the **Rick's Clips** 3D stylized YouTube Shorts aesthetic to **95–98% visual, behavioral, editorial, and acoustic fidelity** across a corpus of **17 complete reference videos** (`video_01` through `video_17`).

### The 6 Iron Laws (Zero Hallucination, Zero Data Loss)
1. **Breadth-First Per-Job Execution Across All 17 Videos:** Every single job (`Job 01` → `Job 84`) MUST be executed individually on **ALL 17 VIDEOS** before moving to the next job. Never skip a video, never sample only 2–3 videos and generalize, and never merge two jobs together.
2. **One Unified Report Per Job (All 17 Videos + Merged Consensus):** For each Job `NN`, save **ONE comprehensive report file** at `analysis/pillar_PP/job_NN_<slug>/job_NN_master_report.md` containing:
   - **Section 1:** Job Header, Corpus Verification Table (`17/17` videos audited), & Dependencies Checked.
   - **Section 2:** **Individual Full-Depth Video Breakdowns (`Video 01` through `Video 17`)** — every single video gets its own complete forensic analysis with exact frame citations (`0000..N-1`), ledgers, anomalies, and metrics. Zero lazy `"similar to video 01"` shortcuts.
   - **Section 3:** **Merged Final Cross-Video Consensus Report (Inside the Exact Same File)** — synthesizes immutable channel constants, numeric min/max/median/percentile ranges, story-variable rules, and edge-case exceptions across all 17 videos.
   - **Companion Machine-Readable File:** Save `analysis/pillar_PP/job_NN_<slug>/job_NN_data.json` with keys `"per_video": {"video_01": ..., ..., "video_17": ...}` and `"merged_consensus": {...}`.
3. **Complete Frames + Full Video + Full Audio Inspection:** Every job inspects native full-resolution frames (`0000..N-1`), HUD-stamped frames, 5x5 contact sheets, 1-frame micro-strips around every cut/shift/impact, full `.mp4` motion reference, and separated lossless audio stems (`48kHz/24-bit WAV`). Zero hardcoded frame counts — dynamically read each video's exact `N` and `FPS`.
4. **RTX 3050 (4GB VRAM) Safe Local Ingestion:** Local ingestion scripts run on CPU for heavy neural tasks (specifically `demucs --device cpu` for audio stem separation so 4GB VRAM never hits CUDA OOM).
5. **Atomic Save → Git Commit → Hard Stop (`Wait for "next"`):** After completing Job `NN` across all 17 videos, writing both `job_NN_master_report.md` and `job_NN_data.json`, updating `pipeline_state.json`, and committing cleanly to GitHub, you MUST output a structured completion summary and **HARD-STOP**. Do **NOT** begin `Job NN+1` until the user explicitly types **`next`**.
6. **Zero Context Rot Protocol:** Because 17 videos × deep inspection consumes context, after committing Job `NN` and stopping, the user may run `/clear` before typing `next`. On resume, you MUST read `CLAUDE.md`, `pipeline_state.json`, and only the upstream dependency JSONs listed for `Job NN+1` — never guess prior results from memory.

---

## 2. Step-by-Step GitHub Setup & Repository Architecture

Execute this setup **once** during Bootstrap (before Job 01):

### 2.1 Initialize Repository & Branch Hygiene
```bash
mkdir ricks-clips-reverse-engineering
cd ricks-clips-reverse-engineering
git init -b main
```

### 2.2 Mandatory `.gitignore` (Keep Raw Media Local, Push 100% of Knowledge to GitHub)
Create `.gitignore` at repo root so heavy `.mp4`/`.png`/`.wav` media stays safely on local disk while every Markdown report, JSON ledger, Python script, `CLAUDE.md`, and state file syncs cleanly to GitHub:
```gitignore
# Heavy local reference media & extracted frames (never push to GitHub)
local_media/
*.mp4
*.mov
*.avi
*.mkv
*.wav
*.flac
*.mp3
local_extracted/
**/frames_raw/
**/frames_hud/
**/contact_sheets/
**/micro_strips/
**/audio_stems/
**/telemetry_plots/

# Python / OS / Editor
__pycache__/
*.pyc
.venv/
.DS_Store
Thumbs.db
```

### 2.3 Canonical Directory Tree (Stage 1 Scope)
```text
ricks-clips-reverse-engineering/
├── CLAUDE.md                                   # Active Stage 1 Operating Rulebook
├── .gitignore
├── pipeline_state.json                         # Master single-source-of-truth state tracker
├── docs/
│   ├── 01_MASTER_84_JOB_FORENSIC_ANALYSIS_SPEC.md
│   ├── 02_TRANSLATION_LAYER_AND_12_PILLAR_SKILLS_COMPILER.md   # Added in Stage 2
│   ├── 03_KIT_CONTRACT_AND_4_VIDEO_VOICECLIP_BAKEOFF.md        # Added in Stage 3
│   └── 04_PRODUCTION_12_PILLAR_BUILD_AND_MASTER_PROMPTS.md     # Added in Stage 4
├── local_media/                                # Local only (gitignored): 17 source .mp4 files
│   ├── video_01.mp4
│   ├── ...
│   └── video_17.mp4
├── local_extracted/                            # Local only (gitignored): lossless frames + stems
│   └── video_01..video_17/
│       ├── meta.json                           # ffprobe metadata (exact N, FPS, WxH)
│       ├── frames_raw/f00000.png..f{N-1}.png   # 100% native resolution PNGs
│       ├── frames_hud/f00000.png..f{N-1}.png   # Stamped: VIDEO_ID | FRAME | TC
│       ├── contact_sheets/sheet_001.png..      # 5x5 high-res grids
│       ├── micro_strips/                       # 1-frame strips around cuts/shifts/impacts
│       ├── audio_stems/                        # mix.wav, vocals.wav, music.wav, drums.wav, other.wav
│       └── telemetry_plots/                    # waveform.png, spectrogram.png, lufs.json, beats.json
├── scripts/
│   ├── ingest_corpus.py                        # Deterministic 17-video lossless extraction (4GB VRAM safe)
│   └── validate_job_output.py                  # Verifies 17/17 videos + merged report + valid JSON
└── analysis/
    ├── pillar_01/
    │   ├── job_01_technical_container/
    │   │   ├── job_01_master_report.md         # All 17 individual reports + Merged Final Report
    │   │   └── job_01_data.json                # Structured per_video (1..17) + merged_consensus
    │   └── ...
    └── ...
    └── pillar_12/
        └── job_84_production_blueprint/
            ├── job_84_master_report.md
            └── job_84_data.json
```

### 2.4 Stage 1 `CLAUDE.md` (Drop Directly at Repo Root)
```markdown
# CLAUDE.md — STAGE 1: FORENSIC ANALYSIS MODE (LOCKED)

## Current Pipeline Stage
- Active Stage: **STAGE_1_ANALYSIS**
- Corpus Size: **17 Videos** (`video_01` through `video_17`)
- Total Atomic Jobs: **84** (`job_01` through `job_84` across 12 Pillars)
- Execution Order: **STRICTLY SEQUENTIAL (`Job 01` -> `Job 84`), ONE JOB PER TURN**

## Hard Non-Negotiable Rules
1. **NO SKIPPING, NO MERGING:** Run exactly ONE job per turn. Apply that job individually to ALL 17 videos (`video_01`..`video_17`).
2. **NO SHORTCUTS / NO HALLUCINATION:** Never write `"same as video_01"` or guess frame numbers. Every claim must cite real extracted frames, `meta.json`, or audio telemetry from `local_extracted/video_XX/`.
3. **UNIFIED SINGLE REPORT FORMAT:** For Job `NN`, write:
   - `analysis/pillar_PP/job_NN_<slug>/job_NN_master_report.md` containing:
     - Part 1: Verification Header & 17-Video Coverage Table
     - Part 2: Individual Detailed Forensic Reports for ALL 17 Videos (`Video 01` .. `Video 17`)
     - Part 3: Merged Final Cross-Video Consensus Report (constants, ranges, rules, exceptions)
   - `analysis/pillar_PP/job_NN_<slug>/job_NN_data.json` containing `"per_video"` (all 17 keys) and `"merged_consensus"`.
4. **DEPENDENCY GATE:** Before starting Job `NN`, verify in `pipeline_state.json` that all upstream dependencies have `"status": "COMPLETED"` and `"videos_audited": 17`.
5. **VALIDATION & ATOMIC COMMIT:** Run `python scripts/validate_job_output.py --job NN`, update `pipeline_state.json`, then run:
   `git add analysis/pillar_PP/job_NN_* pipeline_state.json && git commit -m "chore(analysis): complete job_NN across all 17 videos + merged consensus"`
6. **MANDATORY HARD STOP:** After committing Job `NN`, print a concise completion summary and STOP IMMEDIATELY. Wait for the user to type `next` before touching Job `NN+1`.
7. **STAGE LOCK:** Do NOT compile skills, do NOT write Blender/Godot/Three.js build scripts, and do NOT proceed past Job 84 until the user supplies File 02.
```

### 2.5 Initial `pipeline_state.json` Schema
```json
{
  "project": "ricks-clips-reverse-engineering",
  "active_stage": "STAGE_1_ANALYSIS",
  "hardware_profile": "RTX_3050_4GB_VRAM_LAPTOP",
  "corpus_video_count": 17,
  "videos": [
    "video_01", "video_02", "video_03", "video_04", "video_05",
    "video_06", "video_07", "video_08", "video_09", "video_10",
    "video_11", "video_12", "video_13", "video_14", "video_15",
    "video_16", "video_17"
  ],
  "ingestion_complete": false,
  "stage_1_analysis": {
    "completed_count": 0,
    "total_jobs": 84,
    "next_job": "01",
    "jobs": {
      "01": { "pillar": "01", "status": "PENDING", "videos_audited": 0, "merged_report_saved": false, "commit_sha": null }
    }
  },
  "stage_2_translation_and_skills": { "unlocked": false, "skills_compiled": 0 },
  "stage_3_kit_and_bakeoff": { "unlocked": false, "winner_engine": null },
  "stage_4_production": { "unlocked": false }
}
```
*(During Bootstrap, Claude populates all 84 job keys `"01"` through `"84"` inside `pipeline_state.json`.)*

---

## 3. Complete-Frame, Full-Video & Full-Audio Ingestion Pipeline (4GB VRAM Safe)

Before running Job 01, Claude writes and executes `scripts/ingest_corpus.py` across `local_media/video_01.mp4` .. `video_17.mp4`.

### Required Extraction Outputs Per Video (`video_01`..`video_17`)
1. **`meta.json`:** Extracted via `ffprobe -v quiet -print_format json -show_format -show_streams` storing exact `width`, `height`, `fps`, `total_frames` (`0000..N-1`), `duration_sec`, `codec`, `color_space`, `audio_sr`.
2. **Complete Native-Resolution Frames (`frames_raw/f00000.png` .. `f{N-1}.png`):**
   ```bash
   ffmpeg -i local_media/video_XX.mp4 -vsync 0 -start_number 0 local_extracted/video_XX/frames_raw/f%05d.png
   ```
   *(Zero downscaling so glossy specular highlights, surface grime, and micro-text gags remain 100% legible.)*
3. **HUD-Stamped Inspection Frames (`frames_hud/`):** Python/Pillow stamps a subtle top-left corner pill (`V01 | F:00687 | 00:22.900`) outside the focal zone so Claude never hallucinates frame indexes.
4. **High-Res 5x5 Contact Sheets (`contact_sheets/sheet_XXX.png`):** Every frame represented in sequential 25-frame grids (at `270×480` per tile = `1350×2400` sheet) for rapid macro scanning without dropping frames.
5. **Dynamic 1-Frame Micro-Strips (`micro_strips/`):** Auto-generated around scene-cut candidates (via PySceneDetect / histogram delta) and on-demand around dissolves, camera shifts, face swaps, and impact frames.
6. **Lossless Audio + 4-Stem Separation (CPU-Forced for RTX 3050 4GB):**
   ```bash
   ffmpeg -i local_media/video_XX.mp4 -vn -acodec pcm_s24le -ar 48000 -ac 2 local_extracted/video_XX/audio_stems/mix.wav
   demucs --device cpu -n htdemucs -o local_extracted/video_XX/audio_stems/ local_extracted/video_XX/audio_stems/mix.wav
   ```
   *(CRITICAL: `--device cpu` prevents CUDA Out-of-Memory crashes on a 4GB RTX 3050 laptop. Takes ~30–60s per 60s Short.)*
7. **Audio & Transcript Telemetry (`telemetry_plots/`):**
   - Word-level timestamps (`faster-whisper` on CPU/int8 or WhisperX) mapped to exact frame numbers (`frame = round(sec * fps)`).
   - `pyloudnorm` integrated + short-term LUFS curve (`lufs.json`).
   - `librosa` BPM/beat grid (`beats.json`), frame-aligned waveform PNG, and Mel-spectrogram PNG.

---

## 4. Mandatory Unified Single-Report Standard (Enforced on Every Job 01–84)

Every `analysis/pillar_PP/job_NN_<slug>/job_NN_master_report.md` MUST contain these exact 3 Parts (with zero truncation):

```markdown
# JOB NN: <Exact Job Title> (Pillar PP — 17-Video Master Report)

## PART 1: JOB METADATA & 17-VIDEO COVERAGE GATE
- **Job ID:** `job_NN` | **Pillar:** `pillar_PP`
- **Upstream Dependencies Verified:** `[list]`
- **Corpus Coverage Table:** Table listing `video_01` through `video_17` with exact `total_frames`, `fps`, `frames_inspected`, `audio_stems_used`, and `status: VERIFIED`.

## PART 2: INDIVIDUAL IN-DEPTH FORENSIC REPORTS (ALL 17 VIDEOS)

### Video 01 (`video_01.mp4` — `N` frames @ `FPS`)
1. **Executive Diagnostic Findings:** Dominant mechanisms, rules, and unique traits for Job NN in Video 01.
2. **Complete Frame-Indexed Data Ledger:** 100% coverage across `0000..N-1` (zero unindexed gaps).
3. **Granular Frame-by-Frame / Event Forensic Notes:** Exact frame citations (`f00142`, `f00687`), micro-details, anomalies, edge cases.
4. **Quantitative Distribution Metrics:** Exact counts, percentages, min/max/avg durations, frequencies.

### Video 02 (`video_02.mp4` — `N` frames @ `FPS`)
*(Identical 4-part rigor... repeated explicitly for EVERY video through Video 17 — ZERO skipping or "see above" shortcuts.)*

### Video 17 (`video_17.mp4` — `N` frames @ `FPS`)
*(Identical 4-part rigor.)*

## PART 3: MERGED FINAL CROSS-VIDEO CONSENSUS REPORT (ALL 17 VIDEOS)
1. **Cross-Video Quantitative Synthesis Table:** Metric-by-metric Mean, Median, Min, Max, and 10th–90th Percentile across all 17 videos.
2. **Immutable Channel DNA (Present in 85–100% of Corpus):** Exact numeric constants ready for `dna/channel_dna.json`.
3. **Conditional Direction Rules (Context/Story-Driven):** Exact `IF <story/beat trigger> THEN <visual/camera/audio rule>` patterns ready for `dna/direction_rules.json`.
4. **Outliers, Edge Cases & Anti-Patterns:** Things observed only in 1–2 videos and mistakes to explicitly prevent during building.
5. **Job Completion Gate & Advance Signal:** Confirm `17/17` videos + merged consensus + valid `job_NN_data.json` saved and committed. **HARD STOP — AWAITING USER `next`.**
```

---

## 5. Complete 84-Job Atomic Forensic Specification (Pillars 01–12)



---

### PILLAR 01: Technical Intake & Structural Anchors

#### Job 01: Technical Container, 9:16 Resolution, Native FPS & Total Frame Count Audit
- **Output Paths:** `analysis/pillar_01/job_01_technical_container_9_16_resolution/job_01_master_report.md` & `job_01_data.json`
- **Single Responsibility:** Measure exact technical specs, compression artifacts, native frame rate, and exact 0-indexed frame count (0000..N-1) for every video.
- **Upstream Dependencies:** `None (Entry Gate)`
- **Required Inputs (All 17 Videos):** Raw `.mp4` via `ffprobe`, full-res PNG frames `f00000.png..f{N-1}.png`
- **Granular Inspection Checks (Apply Individually to Video 01–17, Then Merge):**
  - Verify exact width x height (1080x1920 expected), DAR/SAR, pixel format (yuv420p), color space/primaries (BT.709), bitrate, codec.
  - Confirm exact native FPS (constant vs variable frame rate) and exact total frame count N (`0000` to `N-1`).
  - Check for dropped/duplicate frames, compression banding in dark blue/orange gradients, and chroma subsampling bleed on thin black outlines.
  - Document audio sample rate (44.1kHz/48kHz), channel layout, loudness baseline, and duration parity against video stream.
- **Required `per_video[vid]` JSON Record Shape:**
```json
{"video_id":"video_XX","width":1080,"height":1920,"fps":30.0,"total_frames":1800,"codec":"h264","color_space":"bt709","dup_frames":[],"audio_sr":48000,"duration_sec":60.0}
```

#### Job 02: Frame-Exact Cut, Scene & Single-Take Beat Ledger
- **Output Paths:** `analysis/pillar_01/job_02_frame_exact_cut_scene_single/job_02_master_report.md` & `job_02_data.json`
- **Single Responsibility:** Map every single hard cut, cross-dissolve boundary, scene change, and internal continuous-take beat pivot across 0000..N-1 with zero unindexed frames.
- **Upstream Dependencies:** `Job 01`
- **Required Inputs (All 17 Videos):** HUD-stamped full-res frames, 5x5 contact sheets, 1-frame micro-strips around every cut/dissolve, full `.mp4`
- **Granular Inspection Checks (Apply Individually to Video 01–17, Then Merge):**
  - Log exact `start_frame` and `end_frame` of every shot (`shot_001..shot_M`) covering 100% of `0000..N-1`.
  - Classify every shot boundary: `hard_cut`, `cross_dissolve`, `whip_transition`, `match_cut_portal`, or `single_take_internal_beat`.
  - Calculate exact duration in frames and seconds for each shot and each internal single-take beat.
  - Flag multi-beat uninterrupted single takes so Pillar 06 can inspect their continuous camera paths.
- **Required `per_video[vid]` JSON Record Shape:**
```json
{"shots":[{"shot_id":"S01","start_frame":0,"end_frame":84,"duration_frames":85,"entry_type":"video_start","exit_type":"hard_cut","is_single_take_multi_beat":true,"internal_beat_frames":[38,64]}]}
```

#### Job 03: Master Entity Registry (Characters, Crowds, Hero Props, Vehicles & Locations)
- **Output Paths:** `analysis/pillar_01/job_03_master_entity_registry_characters_crowds/job_03_master_report.md` & `job_03_data.json`
- **Single Responsibility:** Assign immutable canonical IDs to every character, crowd group, hero prop, vehicle, and 3D environment across each video and cross-video archetypes.
- **Upstream Dependencies:** `Job 01, Job 02`
- **Required Inputs (All 17 Videos):** All HUD-stamped frames, 5x5 contact sheets
- **Granular Inspection Checks (Apply Individually to Video 01–17, Then Merge):**
  - Catalog every unique character (`CHAR_01..`), noting role (protagonist, antagonist, authority, victim, NPC crowd) and exact frame spans of visibility.
  - Catalog every hero prop (`PROP_01..`), vehicle (`VEH_01..`), and 3D location/set (`LOC_01..`) with exact frame spans.
  - Record whether each entity is a recurring Rick's Clips modular archetype (e.g., standard glossy bean/humanoid, guard, suit worker, brick room, open road) vs story-unique.
- **Required `per_video[vid]` JSON Record Shape:**
```json
{"characters":[{"id":"CHAR_01","role":"protagonist","archetype":"standard_humanoid","visible_frames":[[0,410],[520,1799]]}],"props":[],"vehicles":[],"locations":[]}
```

#### Job 04: Verbatim Frame-Aligned Script, Narrator vs. Quoted Character Lines & Pause Map
- **Output Paths:** `analysis/pillar_01/job_04_verbatim_frame_aligned_script_narrator/job_04_master_report.md` & `job_04_data.json`
- **Single Responsibility:** Transcribe every spoken word with exact start/end frames, distinguishing 3rd-person narrator VO from quoted character dialogue and logging every silence/breath gap.
- **Upstream Dependencies:** `Job 01, Job 02`
- **Required Inputs (All 17 Videos):** Separated `vocals.wav`, frame-aligned waveform, full `.mp4`
- **Granular Inspection Checks (Apply Individually to Video 01–17, Then Merge):**
  - Transcribe verbatim text word-by-word with `start_frame`, `end_frame`, and duration in frames.
  - Tag every clause as `narrator_vo` or `quoted_character_line` (linked to `CHAR_ID`) and note pitch/persona shifts.
  - Measure every micro-pause (>3 frames) and verify zero-dead-air breath-trimmed editing patterns.
  - Calculate exact words-per-minute (WPM) globally and per narrative act.
- **Required `per_video[vid]` JSON Record Shape:**
```json
{"wpm_overall":174.2,"words":[{"word":"In","start_frame":2,"end_frame":6,"speaker_mode":"narrator_vo","char_id":null}],"pauses":[{"start_frame":182,"end_frame":189,"duration_frames":8,"purpose":"comedic_beat"}]}
```

#### Job 05: Master Audio Stem Matrix & Layer Density Timeline
- **Output Paths:** `analysis/pillar_01/job_05_master_audio_stem_matrix_layer/job_05_master_report.md` & `job_05_data.json`
- **Single Responsibility:** Map active/inactive frame spans and relative energy across all 6 audio layers (VO, Quoted Speech, Music, Foley, Hard SFX, Ambience) across 0000..N-1.
- **Upstream Dependencies:** `Job 01, Job 04`
- **Required Inputs (All 17 Videos):** Full `mix.wav`, 4 separated stems (`vocals`, `music`, `sfx/other`, `drums/impacts`), Mel-spectrogram, LUFS timeline
- **Granular Inspection Checks (Apply Individually to Video 01–17, Then Merge):**
  - Log exact active frame ranges for all 6 layers from `0000` to `N-1`.
  - Identify every deliberate audio drop-out (music cut to silence before a punchline or shock beat).
  - Compute simultaneous layer density count per frame (e.g., 1 layer = dead-silence punchline; 5 layers = climax chaos).
- **Required `per_video[vid]` JSON Record Shape:**
```json
{"timeline_segments":[{"start_frame":0,"end_frame":120,"vo":true,"music":true,"foley":true,"hard_sfx":false,"ambience":true,"density_score":4,"drop_out_flag":false}]}
```


---

### PILLAR 02: World Architecture, Set Dressing & Micro-Detail

#### Job 06: 3D Production Pipeline & Hybrid Layer Architecture
- **Output Paths:** `analysis/pillar_02/job_06_3d_production_pipeline_hybrid_layer/job_06_master_report.md` & `job_06_data.json`
- **Single Responsibility:** Reverse-engineer the exact hybrid layer stack combining low-poly 3D geometry, rigged characters, 2D face decals, 2D-in-3D VFX planes, and post overlays.
- **Upstream Dependencies:** `Job 02, Job 03`
- **Required Inputs (All 17 Videos):** Native full-res frames across all shots
- **Granular Inspection Checks (Apply Individually to Video 01–17, Then Merge):**
  - Separate every frame element into layer classes: `3d_world_mesh`, `3d_char_rig`, `2d_face_decal_or_uv`, `2d_in_3d_fx_card`, `2d_screen_overlay`, `post_caption_hud`.
  - Verify polygon complexity / bevel style (low-to-mid poly clean silhouettes with rounded bevels on hero props and characters).
  - Identify how 2D elements integrate with 3D lighting (unlit flat white eyes/mouths vs lit 3D heads, unlit anime lightning vs 3D bloom).
- **Required `per_video[vid]` JSON Record Shape:**
```json
{"layer_stack":[{"layer":"3d_world_mesh","shading":"stylized_pbr_toon","outline":true},{"layer":"2d_face_uv","lit_by_scene":false,"swap_method":"step_constant"}]}
```

#### Job 07: Architectural Environments, Terrain & Era/Genre Shorthand
- **Output Paths:** `analysis/pillar_02/job_07_architectural_environments_terrain_era_genre/job_07_master_report.md` & `job_07_data.json`
- **Single Responsibility:** Catalog how locations communicate historical era, geography, and mood instantly using minimalist architectural geometry and iconic silhouette cues.
- **Upstream Dependencies:** `Job 03, Job 06`
- **Required Inputs (All 17 Videos):** Establishing shots and wide frames per `LOC_ID`
- **Granular Inspection Checks (Apply Individually to Video 01–17, Then Merge):**
  - Analyze room dimensions, ceiling height, wall geometry, window ratios, floor tile grids, and outdoor horizon treatments.
  - Document era/genre shorthand cues (e.g., 1920s brick & wood, Edo bamboo & lanterns, Japanese fluorescent cubicle grid, orbital capsule).
  - Note background skyboxes/backdrops (flat gradient skies, distant low-poly skyline cards, giant full moon, stylized clouds).
- **Required `per_video[vid]` JSON Record Shape:**
```json
{"locations":[{"loc_id":"LOC_01","era":"modern_japan_office","floor_grid":"blue_carpet_tiles","ceiling":"dropped_fluorescent_grid","horizon_backdrop":"2d_skyline_cards"}]}
```

#### Job 08: Hero Props, Interactive Mechanisms & Storytelling Objects
- **Output Paths:** `analysis/pillar_02/job_08_hero_props_interactive_mechanisms_storytelling/job_08_master_report.md` & `job_08_data.json`
- **Single Responsibility:** Inspect every plot-critical 3D prop, mechanical device, and interactive tool for geometry simplification, readable color contrast, and moving parts.
- **Upstream Dependencies:** `Job 03, Job 06`
- **Required Inputs (All 17 Videos):** Close-ups and hero prop frames
- **Granular Inspection Checks (Apply Individually to Video 01–17, Then Merge):**
  - Measure prop silhouette readability at phone scale (oversized proportions, thick handles, exaggerated dials/buttons/switches).
  - Log every articulated sub-part (hinges, triggers, wipers, fuses, gauges, doors, drawers) and its mechanical range of motion.
  - Verify how hero props visually separate from set dressing (higher gloss, thicker outline, or accent color pop).
- **Required `per_video[vid]` JSON Record Shape:**
```json
{"hero_props":[{"prop_id":"PROP_01","scale_exaggeration":"1.35x","articulated_parts":["switch_lever"],"color_pop_hex":"#E63946","outline_weight":"medium"}]}
```

#### Job 09: Micro-Detail Set Dressing, Architectural Wear & Surface Grime
- **Output Paths:** `analysis/pillar_02/job_09_micro_detail_set_dressing_architectural/job_09_master_report.md` & `job_09_data.json`
- **Single Responsibility:** Audit the micro-details that prevent low-poly 3D sets from looking sterile: floor litter, cracks, grout lines, scuffs, wood grain, pebbles, and clutter.
- **Upstream Dependencies:** `Job 07, Job 08`
- **Required Inputs (All 17 Videos):** Native full-res frames (100% zoom, zero downscaling)
- **Granular Inspection Checks (Apply Individually to Video 01–17, Then Merge):**
  - Catalog every surface wear motif: brick mortar cracks, floor scuffs, stained corners, scattered pebbles/rubble, crumpled papers, desk clutter.
  - Measure density of micro-detail (clustered around floor/wall baseboards, corners, and hero work surfaces while keeping upper walls clean for readability).
  - Differentiate painted texture grime (matte roughness) vs geometric micro-props (3D bricks, stones, trash, leaves).
- **Required `per_video[vid]` JSON Record Shape:**
```json
{"wear_motifs":[{"loc_id":"LOC_01","surface":"floor","grime_type":"scuff_and_debris","clustering_zone":"corners_and_foreground","is_matte_contrast":true}]}
```

#### Job 10: Diegetic Visual Gags, Background Signage & Micro-Text Easter Eggs
- **Output Paths:** `analysis/pillar_02/job_10_diegetic_visual_gags_background_signage/job_10_master_report.md` & `job_10_data.json`
- **Single Responsibility:** Log every hidden joke, sign, label, whiteboard, breaker switch, or workbench inscription embedded inside the 3D world.
- **Upstream Dependencies:** `Job 03, Job 07`
- **Required Inputs (All 17 Videos):** All full-res frames across 0000..N-1
- **Granular Inspection Checks (Apply Individually to Video 01–17, Then Merge):**
  - Transcribe every piece of diegetic text in the 3D scene (`HOPE` breaker switch, `P-618` formula, `TARGET FIXATION` sign, `KEN` mug, `SURE THING MINE`).
  - Record exact frame span, screen-space location, legibility duration, font style (handwritten vs bold stencil), and whether narrator mentions it or leaves it silent.
  - Measure the frequency of diegetic visual gags per 60-second video to codify channel quota rules.
- **Required `per_video[vid]` JSON Record Shape:**
```json
{"gags":[{"gag_id":"GAG_01","text":"HOPE","prop_id":"PROP_BREAKER","frames":[1120,1245],"narrator_acknowledged":false,"comedy_function":"visual_irony"}]}
```

#### Job 11: Background Crowd, NPC Population & World-Life Staging
- **Output Paths:** `analysis/pillar_02/job_11_background_crowd_npc_population_world/job_11_master_report.md` & `job_11_data.json`
- **Single Responsibility:** Analyze how background characters, crowds, and ambient life (marching armies, office workers, spectators, inmates) are populated, shaded, and animated.
- **Upstream Dependencies:** `Job 03, Job 07`
- **Required Inputs (All 17 Videos):** Wide and medium shots containing 2+ background entities
- **Granular Inspection Checks (Apply Individually to Video 01–17, Then Merge):**
  - Count NPCs per shot and note simplification rules (fewer facial details, silhouette-only distant figures, repeated base rigs with shirt/hair color swaps).
  - Log ambient life cycles (idle bobbing, typing, synchronized head-turns, marching cadence, swaying grass/flags).
  - Verify how crowds avoid stealing focus from the foreground protagonist (desaturation, darker value, lower outline contrast, or DOF blur).
- **Required `per_video[vid]` JSON Record Shape:**
```json
{"crowd_shots":[{"shot_id":"S04","npc_count":14,"variation_method":"shirt_color_and_hair_swap","animation_mode":"synchronized_head_turn","focus_suppression":"value_drop_and_dof"}]}
```


---

### PILLAR 03: Character Architecture, Proportions & Wardrobe

#### Job 12: Character Geometry, Proportions & Archetype Silhouette Variations
- **Output Paths:** `analysis/pillar_03/job_12_character_geometry_proportions_archetype_silhouette/job_12_master_report.md` & `job_12_data.json`
- **Single Responsibility:** Measure exact anatomical proportions (head-to-body ratio, oval/capsule torso, stick limbs, hand/foot geometry) and body-type variants (tall, wide, muscular, heavy).
- **Upstream Dependencies:** `Job 03, Job 06`
- **Required Inputs (All 17 Videos):** Front/3-4/profile full-body frames for every `CHAR_ID`
- **Granular Inspection Checks (Apply Individually to Video 01–17, Then Merge):**
  - Measure head height vs torso height vs leg length ratios (e.g., large rounded head ~35-42% of total height, pill/oval torso, thin dark cylindrical stick arms/legs).
  - Catalog archetype body deformations (standard worker vs 300-lb wide inmate vs hunched old man vs authority figure).
  - Inspect joint bend topology (smooth rubber-hose arc bends vs sharp elbow/knee creases) and hand/shoe silhouettes.
- **Required `per_video[vid]` JSON Record Shape:**
```json
{"archetypes":[{"name":"standard_humanoid","head_to_total_ratio":0.38,"torso_shape":"tapered_capsule","limb_thickness_m":0.035,"bend_style":"smooth_tube_bend"}]}
```

#### Job 13: Character Costume, 3D Accessories, Hairpieces & Held Props
- **Output Paths:** `analysis/pillar_03/job_13_character_costume_3d_accessories_hairpieces/job_13_master_report.md` & `job_13_data.json`
- **Single Responsibility:** Audit how costumes, hair helmets, hats, glasses, mustaches, uniforms, and held objects attach to the base character rig.
- **Upstream Dependencies:** `Job 12`
- **Required Inputs (All 17 Videos):** Medium and close-up character frames
- **Granular Inspection Checks (Apply Individually to Video 01–17, Then Merge):**
  - Classify wardrobe construction: painted/vertex-colored torso shirts vs extruded 3D collars, coats, aprons, belts, and ties.
  - Inspect hairpiece construction (chunky sculpted 3D glossy cap with painted/carved highlight streaks and bangs).
  - Catalog socketed accessories (wireframe/thick-rim glasses, peaked caps, helmets, headphones, badges) and hand-grip attachment styles.
- **Required `per_video[vid]` JSON Record Shape:**
```json
{"costumes":[{"char_id":"CHAR_01","torso_color_hex":"#7B4AE2","hair_style":"glossy_parted_cap","accessories":["rectangular_glasses"],"held_props":["coffee_cup"]}]}
```

#### Job 14: On-Model & Wardrobe Continuity Audit Across Shots & Scenes
- **Output Paths:** `analysis/pillar_03/job_14_on_model_wardrobe_continuity_audit/job_14_master_report.md` & `job_14_data.json`
- **Single Responsibility:** Verify strict visual consistency of every character's proportions, hair, glasses, shirt color, and held props across every cut, angle, and lighting shift.
- **Upstream Dependencies:** `Job 02, Job 12, Job 13`
- **Required Inputs (All 17 Videos):** Cross-shot character comparison strips
- **Granular Inspection Checks (Apply Individually to Video 01–17, Then Merge):**
  - Compare each `CHAR_ID` across all shots where they appear for head scale, hair part direction, glasses thickness, and costume color stability.
  - Document intentional costume/state changes (e.g., clean suit → torn/dusty, prison jumpsuit, winter coat) and exact transition frames.
  - Flag any continuity errors or deliberate comedic cheats (e.g., prop teleporting into hand off-camera).
- **Required `per_video[vid]` JSON Record Shape:**
```json
{"continuity_checks":[{"char_id":"CHAR_01","shots_audited":12,"intentional_wardrobe_changes":[],"unintentional_drift_flags":[]}]}
```


---

### PILLAR 04: 3D Shading, Tonal Color, Outlines & Material Gloss

#### Job 15: 3-Tier Tonal Shading Model (Highlights, Base Albedo & Hue-Shifted Shadows)
- **Output Paths:** `analysis/pillar_04/job_15_3_tier_tonal_shading_model/job_15_master_report.md` & `job_15_data.json`
- **Single Responsibility:** Deconstruct the exact 3-band lighting falloff on characters and environments: bright specular/lit zone, saturated midtone base, and hue-shifted shadow core.
- **Upstream Dependencies:** `Job 06, Job 12`
- **Required Inputs (All 17 Videos):** Native full-res frames sampled with RGB/HSL pixel inspection
- **Granular Inspection Checks (Apply Individually to Video 01–17, Then Merge):**
  - Measure the luminance and saturation step between Lit Zone, Midtone Base, and Shadow Core on heads, shirts, walls, and props.
  - Measure shadow hue shift (e.g., warm skin/yellow shirts shifting toward cool purple/violet or deep burnt orange in shadows—never muddy pure gray/black).
  - Determine terminator edge softness (hybrid soft-gradient PBR falloff vs hard 2-step cel ramp).
- **Required `per_video[vid]` JSON Record Shape:**
```json
{"tonal_tiers":[{"surface":"char_shirt","lit_delta_l":0.18,"shadow_delta_l":-0.28,"shadow_hue_shift_deg":-18,"terminator_softness":"hybrid_soft_toon"}]}
```

#### Job 16: Full-Asset Material Gloss, Roughness Contrast & Clearcoat Specularity
- **Output Paths:** `analysis/pillar_04/job_16_full_asset_material_gloss_roughness/job_16_master_report.md` & `job_16_data.json`
- **Single Responsibility:** Quantify the signature Rick's Clips glossy/satin sheen across character heads, hair, clothes, arms, floors, and hero props contrasted against matte dirt, stone, and wood.
- **Upstream Dependencies:** `Job 15`
- **Required Inputs (All 17 Videos):** Native full-res frames under strong key lights and practical lamps
- **Granular Inspection Checks (Apply Individually to Video 01–17, Then Merge):**
  - Audit specular highlight presence and tightness across ALL character parts: head/skin, sculpted hair cap (crisp white/warm specular bands), clothing torso (subtle satin sheen), and stick limbs.
  - Audit environment material contrast: glossy/polished tiled floors, linoleum, metal, and painted props (`roughness 0.15-0.38`, clearcoat active) vs strictly matte dirt, rubble, brick, paper, and raw wood (`roughness 0.78-0.95`).
  - Estimate equivalent PBR roughness, specular IOR level, and clearcoat weight per material class.
- **Required `per_video[vid]` JSON Record Shape:**
```json
{"material_classes":[{"slot":"MAT_HAIR_GLOSS","roughness_range":[0.14,0.25],"clearcoat":0.85},{"slot":"MAT_CHAR_GLOSS","roughness_range":[0.22,0.36],"clearcoat":0.4},{"slot":"MAT_FLOOR_GLOSS","roughness_range":[0.18,0.32],"clearcoat":0.6},{"slot":"MAT_MATTE_DIRT","roughness_range":[0.82,0.96],"clearcoat":0.0}]}
```

#### Job 17: Surface Reflections & Environmental Specular Bounce
- **Output Paths:** `analysis/pillar_04/job_17_surface_reflections_environmental_specular_bounce/job_17_master_report.md` & `job_17_data.json`
- **Single Responsibility:** Inspect real-time or faked reflections on floors, walls, windows, water, mirrors, metallic surfaces, and sunglasses.
- **Upstream Dependencies:** `Job 16`
- **Required Inputs (All 17 Videos):** Full-res frames showing floors, puddles, mirrors, monitors, and polished walls
- **Granular Inspection Checks (Apply Individually to Video 01–17, Then Merge):**
  - Identify whether glossy floors show blurred vertical reflections of characters, overhead fluorescent lights, or glowing lanterns.
  - Measure reflection sharpness, fade-out distance, and tint.
  - Log special reflective hero surfaces (curved mirror optical bounce, aviator sunglasses reflection, wet windshield driver reflection).
- **Required `per_video[vid]` JSON Record Shape:**
```json
{"reflections":[{"loc_id":"LOC_01","surface":"office_floor","reflects_lights":true,"reflects_characters":true,"blur_level":"medium_satin"}]}
```

#### Job 18: Toon Outline Thickness, Line-Color Hierarchy & Edge Treatment
- **Output Paths:** `analysis/pillar_04/job_18_toon_outline_thickness_line_color/job_18_master_report.md` & `job_18_data.json`
- **Single Responsibility:** Measure exact pixel thickness, line color, and coverage hierarchy of outlines across characters, hero props, architecture, and distant backgrounds.
- **Upstream Dependencies:** `Job 06, Job 12`
- **Required Inputs (All 17 Videos):** 100% zoom native full-res frames
- **Granular Inspection Checks (Apply Individually to Video 01–17, Then Merge):**
  - Measure stroke width in pixels at 1080x1920 for: foreground characters, midground characters, hero props, interior furniture, and walls.
  - Verify whether outlines are pure black (`#000000`) or tinted dark charcoal/navy/brown, and whether distant backgrounds drop outlines entirely.
  - Check for uniform silhouette outlines (inverted hull) vs internal crease lines (Freestyle/Line Art/painted texture creases).
- **Required `per_video[vid]` JSON Record Shape:**
```json
{"outline_hierarchy":[{"target":"fg_character","px_width_1080p":[3.0,4.5],"color_hex":"#0A0A0D","internal_creases":true},{"target":"bg_architecture","px_width_1080p":[1.0,2.0],"drop_at_distance":true}]}
```

#### Job 19: Specialty Shaders: Refractive Glass, Stylized Water/Liquids & Metallic/Thermal Surfaces
- **Output Paths:** `analysis/pillar_04/job_19_specialty_shaders_refractive_glass_stylized/job_19_master_report.md` & `job_19_data.json`
- **Single Responsibility:** Isolate and reverse-engineer every non-standard material shader: glass domes/fishbowls/windshields, ocean waves/oil slicks/zero-G liquids, chrome, bronze, and heated metal.
- **Upstream Dependencies:** `Job 16, Job 17`
- **Required Inputs (All 17 Videos):** Full-res frames containing glass, liquid, metal, or emissive-heated surfaces
- **Granular Inspection Checks (Apply Individually to Video 01–17, Then Merge):**
  - Catalog glass treatment: diagonal white/cyan specular reflection bands, subtle tint, rim Fresnel, and transparency alpha.
  - Catalog liquid/water shaders: stylized cel-shaded foam crests, glossy smooth oil-slick contrast, boiling refractive orbs, pool ripple reflections.
  - Catalog metallic/thermal shaders: weathered bronze patina, chrome car paint, rainbow iridescent heat-sheen on rails.
- **Required `per_video[vid]` JSON Record Shape:**
```json
{"specialty_shaders":[{"type":"glass_dome_or_cooler","diagonal_highlight":true,"fresnel_rim":0.65,"alpha":0.28},{"type":"stylized_ocean","cel_foam":true,"oil_slick_roughness":0.08}]}
```

#### Job 20: Scene-by-Scene Dominant, Secondary & Accent Color Palettes (Hex/HSL)
- **Output Paths:** `analysis/pillar_04/job_20_scene_by_scene_dominant_secondary/job_20_master_report.md` & `job_20_data.json`
- **Single Responsibility:** Extract exact dominant (60%), secondary (30%), and accent (10%) hex/HSL palettes for every scene and narrative mood state.
- **Upstream Dependencies:** `Job 02, Job 15`
- **Required Inputs (All 17 Videos):** Representative full-res frames from every shot
- **Granular Inspection Checks (Apply Individually to Video 01–17, Then Merge):**
  - Sample exact hex and HSL values for walls, floors, ceilings, sky, character costumes, and focal accent props in each shot.
  - Map palette temperature shifts across the 60-second arc (e.g., sterile bright cyan-white office → golden sunset → eerie dark navy hallway).
  - Verify color-coding rules (e.g., danger/rage/payoff alerts = saturated crimson/orange; clinical/corporate = bright blue/mint/white).
- **Required `per_video[vid]` JSON Record Shape:**
```json
{"scene_palettes":[{"shot_id":"S01","mood":"corporate_bright","dominant_hex":["#EEF4F8","#1E48F5"],"secondary_hex":["#FF6B4A"],"accent_hex":["#7B4AE2","#FFD166"]}]}
```

#### Job 21: Chromatic Saturation Separation (Foreground Subject Pop vs. Background Control)
- **Output Paths:** `analysis/pillar_04/job_21_chromatic_saturation_separation_foreground_subject/job_21_master_report.md` & `job_21_data.json`
- **Single Responsibility:** Measure how foreground characters and hero props pop effortlessly against busy backgrounds on small mobile screens.
- **Upstream Dependencies:** `Job 18, Job 20`
- **Required Inputs (All 17 Videos):** Full-res frames converted to HSV saturation & luminance maps
- **Granular Inspection Checks (Apply Individually to Video 01–17, Then Merge):**
  - Compare mean HSV saturation and luminance contrast of focal subjects vs immediate background pixels.
  - Identify separation mechanisms used per shot: value inversion (white head on dark blue wall), saturation boost, rim light, or atmospheric haze.
- **Required `per_video[vid]` JSON Record Shape:**
```json
{"separation_metrics":[{"shot_id":"S01","fg_mean_sat":0.74,"bg_mean_sat":0.42,"luma_contrast_ratio":4.8,"primary_separator":"white_head_plus_black_outline"}]}
```


---

### PILLAR 05: Story-Driven Lighting, Color Moods & Atmospheric Volume

#### Job 22: Key Light 3D Direction, Sun Elevation & Shadow Edge Falloff
- **Output Paths:** `analysis/pillar_05/job_22_key_light_3d_direction_sun/job_22_master_report.md` & `job_22_data.json`
- **Single Responsibility:** Reverse-engineer 3D key light azimuth, elevation angle, color temperature, and cast shadow penumbra sharpness in every shot.
- **Upstream Dependencies:** `Job 02, Job 15`
- **Required Inputs (All 17 Videos):** Full-res frames across all shots
- **Granular Inspection Checks (Apply Individually to Video 01–17, Then Merge):**
  - Determine 3D key light source direction (front-3/4, top-down fluorescent, harsh side window, high noon sun, low sunset).
  - Measure shadow edge softness (crisp hard architectural shadows vs soft ambient ceiling panels).
  - Log key-to-fill lighting ratio per mood (flat high-key comedy ~1.5:1 vs dramatic thriller/horror ~6:1+).
- **Required `per_video[vid]` JSON Record Shape:**
```json
{"lighting_setups":[{"shot_id":"S01","key_azimuth_deg":42,"key_elevation_deg":55,"key_temp_k":5600,"key_to_fill_ratio":2.1,"shadow_edge":"soft_crisp"}]}
```

#### Job 23: Rim Light, Backlight & Silhouette Separation
- **Output Paths:** `analysis/pillar_05/job_23_rim_light_backlight_silhouette_separation/job_23_master_report.md` & `job_23_data.json`
- **Single Responsibility:** Analyze how rim lights, full moons, glowing doorways, and edge highlights carve character silhouettes out of dark or stormy scenes.
- **Upstream Dependencies:** `Job 21, Job 22`
- **Required Inputs (All 17 Videos):** Night, dark hallway, rainstorm, and dramatic reveal frames
- **Granular Inspection Checks (Apply Individually to Video 01–17, Then Merge):**
  - Catalog rim light color, angular coverage, and intensity (e.g., cold cyan moonlight rim vs warm orange fire/lantern rim).
  - Document full backlit silhouette reveals (character standing in glowing doorway, figures silhouetted against giant moon or explosion).
- **Required `per_video[vid]` JSON Record Shape:**
```json
{"rim_events":[{"shot_id":"S09","rim_color_hex":"#4CC9F0","intensity":"high","silhouette_reveal":true,"source":"backlit_doorway"}]}
```

#### Job 24: Window Gobos, Projected Light Patterns & Volumetric Sunbeams
- **Output Paths:** `analysis/pillar_05/job_24_window_gobos_projected_light_patterns/job_24_master_report.md` & `job_24_data.json`
- **Single Responsibility:** Measure crisp projected shadow gobos (jail bars, window panes, blinds) and diagonal volumetric light shafts cutting across interiors and skies.
- **Upstream Dependencies:** `Job 22`
- **Required Inputs (All 17 Videos):** Interior window, prison cell, hallway, and storm frames
- **Granular Inspection Checks (Apply Individually to Video 01–17, Then Merge):**
  - Log exact geometry of projected gobos (barred prison windows, rectangular sun patches on green tiles, moonbeam window bars across eyes).
  - Measure diagonal shaft angle, opacity falloff, edge softness, color warmth, and floating dust mote particles inside beams.
  - Note whether shafts behave like clean geometric light cones (replicable via Fresnel mesh cones on 4GB VRAM).
- **Required `per_video[vid]` JSON Record Shape:**
```json
{"beams_and_gobos":[{"shot_id":"S03","type":"diagonal_sunbeam_plus_bar_gobo","angle_deg":38,"color_hex":"#FFE09E","dust_motes":true,"mesh_cone_feasible":true}]}
```

#### Job 25: Warm-vs-Cool Practical Light Contrast & Glowing Emissives
- **Output Paths:** `analysis/pillar_05/job_25_warm_vs_cool_practical_light/job_25_master_report.md` & `job_25_data.json`
- **Single Responsibility:** Map every glowing practical light source (lanterns, wall sconces, desk lamps, neon signs, campfires, monitors, sky halos) and its complementary ambient contrast.
- **Upstream Dependencies:** `Job 20, Job 22`
- **Required Inputs (All 17 Videos):** Evening, night, cave, tent, highway, and dark-room frames
- **Granular Inspection Checks (Apply Individually to Video 01–17, Then Merge):**
  - Catalog warm practical light sources (`2200K-3200K` orange/amber/red) pitted against cool blue/teal ambient fills (`6500K-9000K`).
  - Measure emissive core brightness, surrounding bloom/halo radius, and local color bounce on nearby faces and glossy floors.
  - Log flickering/flashing light cadences (neon marquee blink, alarm strobe, flickering fluorescent).
- **Required `per_video[vid]` JSON Record Shape:**
```json
{"practicals":[{"shot_id":"S11","emitter":"wall_sconce","color_hex":"#FF9F1C","ambient_contrast_hex":"#0B1D3A","bloom_radius_px":28,"flicker_hz":0}]}
```

#### Job 26: Contact Ambient Occlusion (AO) & Grounded Cast Shadow Physics
- **Output Paths:** `analysis/pillar_05/job_26_contact_ambient_occlusion_ao_grounded/job_26_master_report.md` & `job_26_data.json`
- **Single Responsibility:** Verify how characters, props, and furniture sit physically grounded via dark contact AO shadows and directional floor shadows.
- **Upstream Dependencies:** `Job 16, Job 22`
- **Required Inputs (All 17 Videos):** Feet-to-floor and prop-to-desk contact zones at 100% zoom
- **Granular Inspection Checks (Apply Individually to Video 01–17, Then Merge):**
  - Inspect darkness, radius, and softness of contact AO under feet, tires, chairs, mugs, and wall-floor baseboards.
  - Check whether cast shadows match the key light azimuth or use simplified soft oval drop shadows under stick feet.
  - Flag any floating/ungrounded look to avoid in Stage 2/4.
- **Required `per_video[vid]` JSON Record Shape:**
```json
{"grounding":[{"shot_id":"S01","contact_ao_strength":0.72,"cast_shadow_type":"directional_soft","baseboard_ao":true}]}
```

#### Job 27: Story-Driven Lighting & Time-of-Day Color Mood Arcs
- **Output Paths:** `analysis/pillar_05/job_27_story_driven_lighting_time_of/job_27_master_report.md` & `job_27_data.json`
- **Single Responsibility:** Map how lighting color temperature and exposure dynamically evolve across the 60-second story to mirror emotional turns.
- **Upstream Dependencies:** `Job 02, Job 20, Job 25`
- **Required Inputs (All 17 Videos):** Full-video 5x5 contact sheets + shot-by-shot brightness/temperature telemetry
- **Granular Inspection Checks (Apply Individually to Video 01–17, Then Merge):**
  - Chart the macro lighting progression across acts (e.g., Act 1 Bright Daylight → Act 2 Golden Sunset → Act 3 Cold Blue Rainstorm with Orange Practicals → Act 4 Dawn/Payoff Flash).
  - Log exact frames of real-time mid-shot lighting transitions (lights snapping off, red alarm wash, sunset darkening, explosion flash).
  - Correlate every lighting shift directly to the spoken script beat that triggered it.
- **Required `per_video[vid]` JSON Record Shape:**
```json
{"lighting_arc":[{"act":1,"frames":[0,420],"mood":"sunny_high_key"},{"act":3,"frames":[950,1420],"mood":"cold_blue_tension_warm_practical","trigger_word":"realized"}]}
```


---

### PILLAR 06: Camera Choreography, Framing & Spatial Geography

#### Job 28: 9:16 Vertical Framing, Shot Scale & Extreme Macro-to-Aerial Scale Contrasts
- **Output Paths:** `analysis/pillar_06/job_28_9_16_vertical_framing_shot/job_28_master_report.md` & `job_28_data.json`
- **Single Responsibility:** Audit shot scales (ECU, CU, MCU, MS, WS, Aerial/Bird's-Eye) and deliberate vertical 9:16 composition contrasts.
- **Upstream Dependencies:** `Job 02`
- **Required Inputs (All 17 Videos):** All shots across 0000..N-1
- **Granular Inspection Checks (Apply Individually to Video 01–17, Then Merge):**
  - Classify every shot's starting and ending scale (`macro_ecu`, `cu`, `mcu`, `ms`, `ws`, `extreme_aerial`).
  - Log extreme scale whiplash cuts/pullouts (e.g., tight tool/mug macro cutting or craning straight out to an entire prison, skyscraper, or 10,000-man army).
  - Measure headroom, subject vertical anchor point (typically upper-middle 35-60% to clear bottom Shorts UI and captions).
- **Required `per_video[vid]` JSON Record Shape:**
```json
{"shot_scales":[{"shot_id":"S01","start_scale":"macro_ecu","end_scale":"ms","subject_y_center_pct":44,"scale_whiplash_exit":true}]}
```

#### Job 29: Camera Elevation, Pitch Angle & Horizon Roll (Dutch Tilt)
- **Output Paths:** `analysis/pillar_06/job_29_camera_elevation_pitch_angle_horizon/job_29_master_report.md` & `job_29_data.json`
- **Single Responsibility:** Measure vertical camera height, upward/downward pitch angles, and deliberate Dutch-angle horizon rolls used for dominance, dread, or comedy.
- **Upstream Dependencies:** `Job 02, Job 28`
- **Required Inputs (All 17 Videos):** All shots across 0000..N-1
- **Granular Inspection Checks (Apply Individually to Video 01–17, Then Merge):**
  - Classify camera height relative to subject eye-line: `worm_eye`, `low_angle`, `eye_level`, `high_angle`, `top_down_90deg`.
  - Measure horizon roll in degrees (`0°` locked vs `5°–18°` Dutch tilt during panic, rage, or surreal dread).
  - Correlate low-angle hero framing (power/intimidation) vs high-angle framing (helplessness/absurdity).
- **Required `per_video[vid]` JSON Record Shape:**
```json
{"camera_angles":[{"shot_id":"S05","elevation":"low_angle","pitch_deg":16,"dutch_roll_deg":-8.5,"emotional_intent":"intimidation"}]}
```

#### Job 30: Raw 6-DOF Camera Rig Motion & Easing Curves
- **Output Paths:** `analysis/pillar_06/job_30_raw_6_dof_camera_rig/job_30_master_report.md` & `job_30_data.json`
- **Single Responsibility:** Extract pure 6-DOF camera physics (X/Y/Z translation, pan/tilt/roll rotation, focal zoom) and exact mathematical easing profiles per shot.
- **Upstream Dependencies:** `Job 02, Job 28, Job 29`
- **Required Inputs (All 17 Videos):** Full `.mp4` + 1-frame micro-strips on moving shots
- **Granular Inspection Checks (Apply Individually to Video 01–17, Then Merge):**
  - Classify every camera move: `static_locked`, `slow_push_in`, `dolly_out`, `truck_lateral`, `crane_vertical`, `orbit_arc`, `whip_pan`, `crash_zoom`.
  - Identify easing curve shape: `linear_constant`, `ease_in_out_cubic`, `fast_out_slow_settle_expo`, `overshoot_bounce`, or `handheld_micro_drift`.
  - Estimate camera speed in relative scene units/second and distinguish steady creep vs snappy whip moves.
- **Required `per_video[vid]` JSON Record Shape:**
```json
{"camera_motions":[{"shot_id":"S02","move_type":"dolly_push_in","start_frame":85,"end_frame":160,"easing":"easeOutCubic","micro_handheld_amp_px":1.2}]}
```

#### Job 31: Single-Take Continuity & Multi-Beat Shot Architecture
- **Output Paths:** `analysis/pillar_06/job_31_single_take_continuity_multi_beat/job_31_master_report.md` & `job_31_data.json`
- **Single Responsibility:** Reverse-engineer uninterrupted single-take shots that string 2–5 distinct story beats together without cutting.
- **Upstream Dependencies:** `Job 02, Job 30`
- **Required Inputs (All 17 Videos):** All shots flagged `is_single_take_multi_beat=true` in Job 02
- **Granular Inspection Checks (Apply Individually to Video 01–17, Then Merge):**
  - Map each single take's full beat chain: `Beat 1 (frames A-B) → Transit Move (frames B-C) → Beat 2 (frames C-D) → ...`.
  - Measure total single-take duration, number of beats per take, and average hold duration at each rest position.
  - Document how pacing stays fast without cutting (camera motion speed ramps, foreground wipes, synchronized script pivots).
- **Required `per_video[vid]` JSON Record Shape:**
```json
{"single_takes":[{"shot_id":"S03","total_frames":210,"beat_count":3,"beats":[{"beat":1,"frames":[140,195],"anchor":"PROP_MUG"},{"beat":2,"frames":[212,280],"anchor":"CHAR_01"}]}]}
```

#### Job 32: Cutless Subject-to-Subject & Object-to-Character Camera Shifts
- **Output Paths:** `analysis/pillar_06/job_32_cutless_subject_to_subject_object/job_32_master_report.md` & `job_32_data.json`
- **Single Responsibility:** Isolate every intra-shot camera move that shifts viewer focus from Subject/Prop A to Subject/Character B with zero hard cuts.
- **Upstream Dependencies:** `Job 03, Job 30, Job 31`
- **Required Inputs (All 17 Videos):** Full `.mp4` + 1-frame micro-strips across every intra-shot focus transfer
- **Granular Inspection Checks (Apply Individually to Video 01–17, Then Merge):**
  - Log `from_entity_id`, `to_entity_id`, `shift_start_frame`, `shift_lock_frame`, transit duration in frames, and transfer move type (`pan_transfer`, `tilt_up_reveal`, `dolly_pull_reveal`, `orbit_around_prop`, `whip_pan_transfer`).
  - Measure `pre_shift_hold_frames` (time given to read Object A) and `post_land_hold_frames` (time given to absorb Reaction B).
  - Record exact spoken word or SFX cue that initiates the camera shift.
- **Required `per_video[vid]` JSON Record Shape:**
```json
{"subject_shifts":[{"shot_id":"S03","from_entity_id":"PROP_MUG","to_entity_id":"CHAR_01","shift_start_frame":195,"shift_lock_frame":212,"move_type":"tilt_up_and_pull_reveal","pre_hold_f":55,"post_hold_f":42,"trigger_word":"nobody"}]}
```

#### Job 33: Cutless Place-to-Place Spatial Camera Transitions
- **Output Paths:** `analysis/pillar_06/job_33_cutless_place_to_place_spatial/job_33_master_report.md` & `job_33_data.json`
- **Single Responsibility:** Reverse-engineer every single-take camera journey crossing physical rooms, walls, doorways, windows, underground strata, or interior/exterior boundaries without cutting.
- **Upstream Dependencies:** `Job 03, Job 30, Job 31`
- **Required Inputs (All 17 Videos):** Full `.mp4` + frame strips across spatial boundary crossings
- **Granular Inspection Checks (Apply Individually to Video 01–17, Then Merge):**
  - Log `from_location_id`, `to_location_id`, `transit_start_frame`, exact `boundary_cross_frame`, and `arrival_frame`.
  - Classify spatial bridge device: `doorway_pass_through`, `window_pass`, `floor_dive_underground`, `wall_wipe_occlusion`, `vertical_building_crane`, `aerial_pullout_to_new_zone`.
  - Note whether speed ramps during transit and whether lighting/color temperature dynamically morphs mid-flight.
- **Required `per_video[vid]` JSON Record Shape:**
```json
{"place_transitions":[{"shot_id":"S08","from_loc":"LOC_OFFICE","to_loc":"LOC_DARK_HALLWAY","transit_start_frame":840,"boundary_cross_frame":862,"arrival_frame":888,"bridge_device":"doorway_pass_through","mid_transit_lighting_shift":true}]}
```

#### Job 34: Character-Tethered Close Follow Choreography
- **Output Paths:** `analysis/pillar_06/job_34_character_tethered_close_follow_choreography/job_34_master_report.md` & `job_34_data.json`
- **Single Responsibility:** Audit shots where the camera locks tightly to a moving character, vehicle, or rolling object as a dynamic tracking rig.
- **Upstream Dependencies:** `Job 03, Job 30`
- **Required Inputs (All 17 Videos):** Tracking/chase shots in full `.mp4`
- **Granular Inspection Checks (Apply Individually to Video 01–17, Then Merge):**
  - Log `tethered_entity_id`, camera relative offset (`front_lead_cam`, `over_shoulder_follow`, `side_profile_track`, `ground_level_rolling_chase`, `ride_mounted_pov`).
  - Measure tracking rigidity (rigidly parented vs spring-damped lag) and stride/bounce coupling.
  - Note background parallax speed used to sell velocity.
- **Required `per_video[vid]` JSON Record Shape:**
```json
{"follow_shots":[{"shot_id":"S06","entity_id":"CHAR_01","rig_mode":"front_lead_cam","spring_lag_frames":3,"bob_coupled":true}]}
```

#### Job 35: Diegetic Optical Framing & Unconventional POV Devices
- **Output Paths:** `analysis/pillar_06/job_35_diegetic_optical_framing_unconventional_pov/job_35_master_report.md` & `job_35_data.json`
- **Single Responsibility:** Catalog every camera placed inside an optical frame, physical object, screen, or first-person device.
- **Upstream Dependencies:** `Job 08, Job 28`
- **Required Inputs (All 17 Videos):** All POV, mirror, windshield, screen, and object-interior shots
- **Granular Inspection Checks (Apply Individually to Video 01–17, Then Merge):**
  - Classify device: `circular_mirror_matte`, `car_dashboard_windshield_pov`, `magnifying_glass_lens`, `smartphone_screen_pov`, `trash_can_interior_up_pov`, `cctv_multi_monitor`, `video_call_screen`, `dashcam_rec_hud`, `foreground_jail_bars`.
  - Measure vignette/frame mask geometry, lens distortion, glass dirt/wipers, and HUD overlay graphics.
- **Required `per_video[vid]` JSON Record Shape:**
```json
{"optical_povs":[{"shot_id":"S12","device":"dashcam_rec_hud","mask_shape":"full_frame_overlay","has_glass_reflection":true,"has_rec_timestamp":true}]}
```

#### Job 36: Focal Length Perspective Compression, Shallow DOF & Radial Speed Blur
- **Output Paths:** `analysis/pillar_06/job_36_focal_length_perspective_compression_shallow/job_36_master_report.md` & `job_36_data.json`
- **Single Responsibility:** Measure lens focal length feel (wide distorted comedy vs telephoto compression), shallow depth-of-field blur, and radial motion-blur zooms.
- **Upstream Dependencies:** `Job 28, Job 30`
- **Required Inputs (All 17 Videos):** Native full-res frames across all shots
- **Granular Inspection Checks (Apply Individually to Video 01–17, Then Merge):**
  - Estimate equivalent 35mm focal length per shot (`18-24mm` exaggerated wide, `35-50mm` natural narrative, `85-135mm` compressed crowd/tension).
  - Log deliberate shallow DOF events (foreground head/prop blurred out vs sharp background subject, or rack-focus transitions).
  - Log extreme radial speed-blur whip zooms and shutter motion-blur intensity.
- **Required `per_video[vid]` JSON Record Shape:**
```json
{"optics":[{"shot_id":"S07","eq_focal_mm":28,"dof_active":true,"blur_zone":"foreground_head","radial_zoom_blur":false}]}
```

#### Job 37: 3D Scene Blocking, Top-Down Floorplan & Sightline Geography
- **Output Paths:** `analysis/pillar_06/job_37_3d_scene_blocking_top_down/job_37_master_report.md` & `job_37_data.json`
- **Single Responsibility:** Reconstruct an approximate 3D floorplan and blocking map for every location so camera moves and sightlines remain physically coherent.
- **Upstream Dependencies:** `Job 03, Job 07, Job 31`
- **Required Inputs (All 17 Videos):** All shots inside each `LOC_ID`
- **Granular Inspection Checks (Apply Individually to Video 01–17, Then Merge):**
  - Map relative X/Z positions of characters, doors, windows, desks, hero props, and camera waypoints.
  - Verify clear sightline corridors so background gags and secondary characters remain unobstructed.
  - Document foreground-midground-background depth layering distances.
- **Required `per_video[vid]` JSON Record Shape:**
```json
{"floorplans":[{"loc_id":"LOC_01","room_size_m":[8.0,12.0],"zones":{"hero_desk":[2.1,4.5],"window_wall":"north_z0","camera_path_points":[[0,8],[1.5,5.2]]}}]}
```

#### Job 38: Spatial Continuity, 180-Degree Axis & Cross-Cut Eye-Tracking Saccades
- **Output Paths:** `analysis/pillar_06/job_38_spatial_continuity_180_degree_axis/job_38_master_report.md` & `job_38_data.json`
- **Single Responsibility:** Audit screen-direction continuity and verify where viewer eyes land across every cut so mobile viewers never lose track of the focal point.
- **Upstream Dependencies:** `Job 02, Job 28, Job 37`
- **Required Inputs (All 17 Videos):** Cut-pair strips (last 2 frames of Shot A + first 2 frames of Shot B)
- **Granular Inspection Checks (Apply Individually to Video 01–17, Then Merge):**
  - Measure normalized screen coordinate `(x, y)` of the focal point on Shot A's exit frame vs Shot B's entry frame.
  - Compute eye-tracking jump distance (% of frame diagonal) and flag intentional visual whiplash vs seamless eye-trace continuity.
  - Verify 180-degree line adherence during two-character exchanges.
- **Required `per_video[vid]` JSON Record Shape:**
```json
{"cut_eye_traces":[{"cut_frame":185,"exit_xy":[0.48,0.42],"entry_xy":[0.51,0.44],"jump_dist_pct":3.6,"axis_preserved":true}]}
```


---

### PILLAR 07: Animation Mechanics, Physics, Impacts & VFX

#### Job 39: Animation Timing Cadence, Pose-to-Pose Snappiness & Held Beats
- **Output Paths:** `analysis/pillar_07/job_39_animation_timing_cadence_pose_to/job_39_master_report.md` & `job_39_data.json`
- **Single Responsibility:** Measure frame-rate stepping (1s vs 2s vs stepped holds), snappy pose transitions, and exact hold durations that create the Rick's Clips comedic rhythm.
- **Upstream Dependencies:** `Job 02, Job 12`
- **Required Inputs (All 17 Videos):** 1-frame micro-strips on character actions + full `.mp4`
- **Granular Inspection Checks (Apply Individually to Video 01–17, Then Merge):**
  - Determine whether character motion runs smooth on 1s (30fps), stepped on 2s (15fps), or hybrid (smooth camera on 1s + snappy 3-6 frame pose snaps with long deadpan holds).
  - Measure exact transition frame counts for fast gestures (head turn = 3-5f, arm raise = 4-7f) vs deadpan stillness holds (15-45f).
- **Required `per_video[vid]` JSON Record Shape:**
```json
{"timing_profile":{"camera_fps_mode":"on_1s","char_pose_snap_frames":[3,6],"deadpan_hold_frames":[18,42],"comedy_snappiness":"high_contrast_fast_snap_long_hold"}}
```

#### Job 40: Spacing Curves, Motion Arcs, Anticipation & Overshoot/Settle
- **Output Paths:** `analysis/pillar_07/job_40_spacing_curves_motion_arcs_anticipation/job_40_master_report.md` & `job_40_data.json`
- **Single Responsibility:** Inspect classical animation principles applied to low-poly rigs: anticipation dips, curved limb arcs, overshoot peaks, and elastic settle frames.
- **Upstream Dependencies:** `Job 39`
- **Required Inputs (All 17 Videos):** 1-frame motion strips of jumps, turns, throws, and impacts
- **Granular Inspection Checks (Apply Individually to Video 01–17, Then Merge):**
  - Log exact anticipation frame counts before major actions (crouch before leap, pull-back before swing, inhale before scream).
  - Measure overshoot percentage and settle frames on stops (e.g., head snaps 10% past target then settles in 2-3 frames).
  - Verify curved motion arcs on arms, heads, and thrown props.
- **Required `per_video[vid]` JSON Record Shape:**
```json
{"motion_mechanics":[{"event":"head_snap_turn","anticipation_f":2,"travel_f":4,"overshoot_f":2,"settle_f":2,"easing":"easeOutBack"}]}
```

#### Job 41: Squash, Stretch, Stick-Limb Deformation & Hit-Stop Freeze Timing
- **Output Paths:** `analysis/pillar_07/job_41_squash_stretch_stick_limb_deformation/job_41_master_report.md` & `job_41_data.json`
- **Single Responsibility:** Measure volumetric squash/stretch ratios, rubbery stick-arm/leg flexing, and impact hit-stop freeze frames.
- **Upstream Dependencies:** `Job 12, Job 39, Job 40`
- **Required Inputs (All 17 Videos):** 1-frame strips of collisions, bonks, jumps, and rage bursts
- **Granular Inspection Checks (Apply Individually to Video 01–17, Then Merge):**
  - Measure maximum vertical stretch and horizontal squash scale ratios on heads/torsos during impacts or shock.
  - Document stick-limb bending behavior (curved spline arcs vs rigid elbow bends, limb extension cheats to grab props).
  - Count exact hit-stop freeze frames (1-4 static frames on collision peak) before recoil/debris launch.
- **Required `per_video[vid]` JSON Record Shape:**
```json
{"deformations":[{"event_frame":612,"type":"head_bonk","squash_scale":[1.25,0.78,1.25],"hit_stop_frames":3}]}
```

#### Job 42: Grounding, Foot-Planting, Prop Grip & Vehicle/Prop Rig Kinematics
- **Output Paths:** `analysis/pillar_07/job_42_grounding_foot_planting_prop_grip/job_42_master_report.md` & `job_42_data.json`
- **Single Responsibility:** Audit physical contact reliability: walk-cycle foot planting (no skating), hand-to-prop locking, and vehicle/mechanical suspension physics.
- **Upstream Dependencies:** `Job 08, Job 12, Job 26`
- **Required Inputs (All 17 Videos):** Walk cycles, tool interactions, and vehicle/machine shots
- **Granular Inspection Checks (Apply Individually to Video 01–17, Then Merge):**
  - Inspect walk/run cycles: stride cadence (frames per step), torso vertical bounce, and foot contact locking.
  - Inspect prop grip behavior (hand parented cleanly to handle/mug/lever without mesh penetration).
  - Inspect vehicle kinematics (wheel rotation vs travel speed, chassis pitch on braking/acceleration, suspension bounce).
- **Required `per_video[vid]` JSON Record Shape:**
```json
{"kinematics":[{"entity":"CHAR_01","action":"walk","frames_per_step":11,"torso_bounce_cm":6,"foot_skate_detected":false}]}
```

#### Job 43: Physical Collisions, Impacts & Debris/Destruction Physics
- **Output Paths:** `analysis/pillar_07/job_43_physical_collisions_impacts_debris_destruction/job_43_master_report.md` & `job_43_data.json`
- **Single Responsibility:** Analyze crashes, head bonks, cracked floors, shattered walls, flying bricks, and explosion blast waves.
- **Upstream Dependencies:** `Job 39, Job 41`
- **Required Inputs (All 17 Videos):** 1-frame strips across every physical impact and destruction beat
- **Granular Inspection Checks (Apply Individually to Video 01–17, Then Merge):**
  - Log exact contact frame, peak deformation frame, and debris dispersal span.
  - Classify debris geometry (low-poly 3D rock/brick chunks, dust puffs, spiderweb ground crack decals, bent steel rails).
  - Measure debris velocity falloff, gravity arc, and bounce behavior.
- **Required `per_video[vid]` JSON Record Shape:**
```json
{"impacts":[{"impact_frame":1492,"type":"stump_crash","debris_types":["3d_wood_splinters","smoke_puff"],"crack_decal":true,"recoil_frames":14}]}
```

#### Job 44: 2D-in-3D Cartoon & Anime Expressive VFX Overlays
- **Output Paths:** `analysis/pillar_07/job_44_2d_in_3d_cartoon_anime/job_44_master_report.md` & `job_44_data.json`
- **Single Responsibility:** Catalog every stylized 2D graphic effect layered inside or over the 3D scene: glowing red rage eyes, crackling lightning, shockwaves, speed lines, spark trails, and sweat drops.
- **Upstream Dependencies:** `Job 06, Job 43`
- **Required Inputs (All 17 Videos):** Full-res 1-frame strips on VFX events
- **Granular Inspection Checks (Apply Individually to Video 01–17, Then Merge):**
  - Inventory every 2D-in-3D FX asset: glowing red rage eyes + lens flare, black/red crackling rage lightning, white/cyan impact rings, radial anime speed lines, fuse spark showers, ear steam, mushroom clouds.
  - Log exact start/end frame, animation frame rate (typically stepped 2s or 3s for anime crunch), blend mode (Additive/Screen/Normal), and 3D world-space vs screen-space anchoring.
- **Required `per_video[vid]` JSON Record Shape:**
```json
{"vfx_events":[{"vfx_type":"anime_rage_lightning_and_red_eyes","frames":[980,1035],"step_rate_fps":15,"space":"3d_billboard_plus_screen_overlay","colors":["#FF0022","#000000","#FFFFFF"]}]}
```

#### Job 45: Weather, Fluid & Environmental Particle Simulations
- **Output Paths:** `analysis/pillar_07/job_45_weather_fluid_environmental_particle_simulations/job_45_master_report.md` & `job_45_data.json`
- **Single Responsibility:** Reverse-engineer rainstorms, windshield wipers/droplets, snow, dust plumes, heat shimmer, smoke trails, rocket exhaust, and fire embers.
- **Upstream Dependencies:** `Job 19, Job 27`
- **Required Inputs (All 17 Videos):** Weather, explosion, and fluid shots
- **Granular Inspection Checks (Apply Individually to Video 01–17, Then Merge):**
  - Catalog particle shape, density, angle, velocity, and opacity (e.g., slanted cyan-white rain streaks, volumetric-looking low-poly smoke spheres, rising heat-shimmer wavy lines).
  - Verify interaction with camera/lighting (rain lit by streetlamps, windshield wiper clear-arc mask, billowing dust obscuring scene before reveal).
- **Required `per_video[vid]` JSON Record Shape:**
```json
{"particles":[{"type":"night_rainstorm","frames":[720,1180],"streak_angle_deg":14,"color_hex":"#B8D8FF","alpha":0.45,"ground_splashes":true}]}
```


---

### PILLAR 08: Character Acting, Expression & Behavioral Realism

#### Job 46: 2D Face-Swap Expression Library & Micro-Expression Timing
- **Output Paths:** `analysis/pillar_08/job_46_2d_face_swap_expression_library/job_46_master_report.md` & `job_46_data.json`
- **Single Responsibility:** Catalog every single 2D facial expression state used on character heads and exact swap timings (instant 1-frame snap vs 2-frame blink bridge).
- **Upstream Dependencies:** `Job 03, Job 12, Job 39`
- **Required Inputs (All 17 Videos):** Close-up and medium character 1-frame strips
- **Granular Inspection Checks (Apply Individually to Video 01–17, Then Merge):**
  - Build a complete inventory of facial states: `neutral`, `blank_deadpan`, `smug_grin`, `worried_frown`, `wide_eye_shock`, `annoyed_squint`, `sweating_panic`, `closed_eyes_happy`, `rage_red_glow`, `purple_steam_fury`.
  - Log exact frame of every face swap, blink duration (typically 2-4 frames), and eyebrow/pupil size changes.
  - Measure how many frames before or after a spoken punchline the face snaps (anticipation vs delayed comedic reaction).
- **Required `per_video[vid]` JSON Record Shape:**
```json
{"face_swaps":[{"char_id":"CHAR_01","frame":214,"from_state":"neutral","to_state":"deadpan_squint","bridge_blink":false,"offset_from_word_f":2}]}
```

#### Job 47: Gaze Direction, Eye-Dart Saccades & Synchronized Group Attention Shifts
- **Output Paths:** `analysis/pillar_08/job_47_gaze_direction_eye_dart_saccades/job_47_master_report.md` & `job_47_data.json`
- **Single Responsibility:** Track pupil targeting, rapid side-to-side eye darts, camera-breaking fourth-wall stares, and synchronized crowd head-turns.
- **Upstream Dependencies:** `Job 11, Job 46`
- **Required Inputs (All 17 Videos):** Character interaction and crowd reaction frames
- **Granular Inspection Checks (Apply Individually to Video 01–17, Then Merge):**
  - Log pupil target coordinates (`left`, `right`, `up`, `down`, `prop_id`, `direct_to_camera`).
  - Measure eye-dart micro-beats (eyes darting right-left-right over 6-10 frames before the head even moves).
  - Document synchronized group reactions (entire room/crowd snapping heads in unison or cascading 1-2 frames apart).
- **Required `per_video[vid]` JSON Record Shape:**
```json
{"gaze_events":[{"char_id":"CHAR_01","frame":442,"pupil_shift":"center_to_right","eye_lead_before_head_f":4,"fourth_wall_break":false}]}
```

#### Job 48: Dialogue Staging, Quoted-Line Lip-Sync Timing & Reaction Holds
- **Output Paths:** `analysis/pillar_08/job_48_dialogue_staging_quoted_line_lip/job_48_master_report.md` & `job_48_data.json`
- **Single Responsibility:** Differentiate pantomime acting under 3rd-person VO from active mouth animation during quoted character lines.
- **Upstream Dependencies:** `Job 04, Job 46`
- **Required Inputs (All 17 Videos):** Separated `vocals.wav` + face close-up strips
- **Granular Inspection Checks (Apply Individually to Video 01–17, Then Merge):**
  - Verify exact mouth-flap frame alignment during `quoted_character_line` segments (simple 2-4 mouth shape cycle: closed, small_o, wide_open, frown_open).
  - Confirm mouths remain closed or fixed in an emotional expression during pure 3rd-person `narrator_vo`.
  - Measure listener reaction holds during and immediately after quoted lines.
- **Required `per_video[vid]` JSON Record Shape:**
```json
{"dialogue_acting":[{"char_id":"CHAR_02","frames":[510,565],"lip_sync_mode":"4_shape_syllable_snap","mouth_shapes_used":["closed","open_a","open_o"]}]}
```

#### Job 49: Pose Silhouettes, Line of Action & Theatrical Exaggeration
- **Output Paths:** `analysis/pillar_08/job_49_pose_silhouettes_line_of_action/job_49_master_report.md` & `job_49_data.json`
- **Single Responsibility:** Analyze how body silhouettes read instantaneously on a vertical phone screen via clear C/S-curve lines of action and negative space.
- **Upstream Dependencies:** `Job 12, Job 39`
- **Required Inputs (All 17 Videos):** Keyframe poses of every major emotional beat
- **Granular Inspection Checks (Apply Individually to Video 01–17, Then Merge):**
  - Evaluate silhouette clarity (arms kept outside torso profile so gestures read even as solid black silhouettes).
  - Identify recurring theatrical stock poses (hands-on-hips smug, head-in-hands despair, dramatic finger point, arms-up panic, rigid attention, slumped defeat).
- **Required `per_video[vid]` JSON Record Shape:**
```json
{"key_poses":[{"char_id":"CHAR_01","frame":310,"pose_name":"dramatic_point","line_of_action":"forward_c_curve","silhouette_readability":"high"}]}
```

#### Job 50: Torso Posture, Shoulder Tension & Center-of-Gravity Weight Shifts
- **Output Paths:** `analysis/pillar_08/job_50_torso_posture_shoulder_tension_center/job_50_master_report.md` & `job_50_data.json`
- **Single Responsibility:** Measure subtle torso lean, hunched shoulders, head tuck, and weight shifts that communicate confidence, exhaustion, fear, or shock.
- **Upstream Dependencies:** `Job 12, Job 49`
- **Required Inputs (All 17 Videos):** Character acting strips
- **Granular Inspection Checks (Apply Individually to Video 01–17, Then Merge):**
  - Log torso pitch/lean angles (forward lean = curiosity/aggression; backward lean = shock/revulsion; collapsed slump = defeat).
  - Log subtle breathing/idle tension (rapid trembling jitter in terror/rage vs motionless deadpan rigidity).
- **Required `per_video[vid]` JSON Record Shape:**
```json
{"posture_shifts":[{"char_id":"CHAR_01","frame":890,"torso_pitch_deg":14,"shiver_jitter_px":2.0,"meaning":"growing_dread"}]}
```

#### Job 51: Hand Kinesics, Tool Handling & Comic Slapstick Timing
- **Output Paths:** `analysis/pillar_08/job_51_hand_kinesics_tool_handling_comic/job_51_master_report.md` & `job_51_data.json`
- **Single Responsibility:** Audit expressive hand gestures, prop manipulation beats, and physical slapstick rhythm.
- **Upstream Dependencies:** `Job 08, Job 42, Job 49`
- **Required Inputs (All 17 Videos):** Prop interaction and physical comedy sequences
- **Granular Inspection Checks (Apply Individually to Video 01–17, Then Merge):**
  - Catalog hand gestures (waving dismissively, counting fingers, scratching head, slamming desk, tapping wristwatch, holding magnifying glass).
  - Measure slapstick setup → anticipation → hit → delayed comedic beat timing (e.g., head bonk, slipping, dropping prop).
- **Required `per_video[vid]` JSON Record Shape:**
```json
{"gestures":[{"char_id":"CHAR_01","frames":[410,438],"gesture":"desk_slam","prop_id":"PROP_DESK","anticipation_f":5,"impact_f":422}]}
```

#### Job 52: Behavioral Subtext, Pre-Reaction Micro-Beats & Inter-Character Power Dynamics
- **Output Paths:** `analysis/pillar_08/job_52_behavioral_subtext_pre_reaction_micro/job_52_master_report.md` & `job_52_data.json`
- **Single Responsibility:** Capture the subtle human-like acting beats (hesitation blinks, awkward silence beats, status height differences) that elevate simple rigs into memorable comedy.
- **Upstream Dependencies:** `Job 46, Job 47, Job 50`
- **Required Inputs (All 17 Videos):** Multi-character interaction shots
- **Granular Inspection Checks (Apply Individually to Video 01–17, Then Merge):**
  - Identify pre-reaction micro-beats (a 6-frame blank blink or slow blink *before* panicking—signature Rick's Clips comedy).
  - Map spatial power dynamics (tall/elevated authority towering over small/seated subordinate, crowded framing vs isolated framing).
- **Required `per_video[vid]` JSON Record Shape:**
```json
{"subtext_beats":[{"frame":760,"type":"delayed_blink_before_panic","delay_frames":9,"power_dynamic":"boss_elevated_over_worker"}]}
```


---

### PILLAR 09: Script Rhetoric, Visual Storytelling & Payoff Retention

#### Job 53: 0–3s In-Media-Res Hook Anatomy & First-Frame Visual Promise
- **Output Paths:** `analysis/pillar_09/job_53_0_3s_in_media_res/job_53_master_report.md` & `job_53_data.json`
- **Single Responsibility:** Dissect frames `0000–0090` to codify the exact visual + verbal hook that stops vertical-feed scrolling in under 1.5 seconds.
- **Upstream Dependencies:** `Job 02, Job 04, Job 28`
- **Required Inputs (All 17 Videos):** Frames `0000–0090` + opening script words + opening audio stem
- **Granular Inspection Checks (Apply Individually to Video 01–17, Then Merge):**
  - Audit Frame `0000` instant thumbnail readability (bright contrast, absurd concrete action already mid-motion, clear focal prop/character).
  - Analyze opening sentence syntax (zero 'Hey guys', zero slow intro—drops straight into an absurd concrete premise or contradiction).
  - Measure time in frames to first visual pattern interrupt or camera motion start.
- **Required `per_video[vid]` JSON Record Shape:**
```json
{"hook_audit":{"frame_0_action":"man_aiming_shotgun_into_mine_wall","first_word_frame":2,"hook_archetype":"absurd_concrete_action","first_interrupt_frame":48}}
```

#### Job 54: Dual Narrative Engines: 4-Act 'You See...' Mechanism Reveal & Speculative Twist Fable
- **Output Paths:** `analysis/pillar_09/job_54_dual_narrative_engines_4_act/job_54_master_report.md` & `job_54_data.json`
- **Single Responsibility:** Map the exact macro story architecture and classify whether each video runs Type A (Historical/Science Mechanism Reveal) or Type B (Speculative Seeded-Clue Twist Fable).
- **Upstream Dependencies:** `Job 02, Job 04`
- **Required Inputs (All 17 Videos):** Full verbatim script + shot ledger
- **Granular Inspection Checks (Apply Individually to Video 01–17, Then Merge):**
  - Segment video into exact acts with frame boundaries: Act 1 Hook & Absurd Setup, Act 2 Escalation/Mockery/Obstacle, Act 3 Pivot Phrase (`You see...` / `So how...` / Clue Reveal) & Mechanism Breakdown, Act 4 Climax & Ironic Button.
  - Classify narrative engine (`Type_A_Mechanism_Reveal` vs `Type_B_Seeded_Twist_Fable`) and log every early visual/verbal clue planted for the ending.
- **Required `per_video[vid]` JSON Record Shape:**
```json
{"narrative_engine":"Type_A_Mechanism_Reveal","pivot_phrase":"You see,","pivot_frame":912,"acts":[{"act":1,"frames":[0,340]},{"act":2,"frames":[341,911]},{"act":3,"frames":[912,1580]},{"act":4,"frames":[1581,1799]}]}
```

#### Job 55: Cutaway Physics Analogies, Cross-Sections & Floating 3D Mechanism Explainers
- **Output Paths:** `analysis/pillar_09/job_55_cutaway_physics_analogies_cross_sections/job_55_master_report.md` & `job_55_data.json`
- **Single Responsibility:** Reverse-engineer every mid-video educational breakout that visualizes invisible mechanics in 2–5 seconds.
- **Upstream Dependencies:** `Job 02, Job 08, Job 54`
- **Required Inputs (All 17 Videos):** Cutaway, cross-section, X-ray, and diagram frames
- **Granular Inspection Checks (Apply Individually to Video 01–17, Then Merge):**
  - Catalog breakout formats: underground soil strata cross-sections, hull/pipe mechanical cutaways, X-ray scanner reveals, separate-world analogies (mountain hairpin car, kitchen soup bowl), floating side-by-side 3D comparison diagrams, 3D physical bar charts.
  - Log entry/exit transition type (usually cross-dissolve or vertical dive) and exact simplification rules that keep physics intuitive on mobile.
- **Required `per_video[vid]` JSON Record Shape:**
```json
{"explainers":[{"type":"underground_cross_section","frames":[110,245],"entry_transition":"vertical_floor_dive","labels_used":false,"visual_clarity_score":5}]}
```

#### Job 56: Literalized Visual Metaphors, Surreal Sight Gags & Emissive/Color-Shift Emphasis
- **Output Paths:** `analysis/pillar_09/job_56_literalized_visual_metaphors_surreal_sight/job_56_master_report.md` & `job_56_data.json`
- **Single Responsibility:** Document intentional breaks from literal realism used to dramatize an abstract concept or emotion instantaneously.
- **Upstream Dependencies:** `Job 10, Job 19, Job 44`
- **Required Inputs (All 17 Videos):** Surreal/exaggerated visual beat frames
- **Granular Inspection Checks (Apply Individually to Video 01–17, Then Merge):**
  - Catalog literalized metaphors (purple rage face with ear steam, hospital bed placed on front lawn, mountain of cash next to supercar, glowing white-gold coaster track segments, glowing thermal rainbow rails).
  - Log exact narrative beat paired with the surreal gag and whether it triggers an instant SFX/music sting.
- **Required `per_video[vid]` JSON Record Shape:**
```json
{"metaphors":[{"frame":480,"visual":"face_turns_glossy_purple_ear_steam","script_phrase":"lost his mind","duration_frames":42}]}
```

#### Job 57: Time-Passage Visual Montages & Chronology Props
- **Output Paths:** `analysis/pillar_09/job_57_time_passage_visual_montages_chronology/job_57_master_report.md` & `job_57_data.json`
- **Single Responsibility:** Analyze how hours, days, seasons, or decades are compressed cleanly without boring exposition.
- **Upstream Dependencies:** `Job 08, Job 27, Job 54`
- **Required Inputs (All 17 Videos):** Montage sequences and chronology prop frames
- **Granular Inspection Checks (Apply Individually to Video 01–17, Then Merge):**
  - Catalog time-compression devices: desk flip-calendar + rising thermometer + caliper/coin gap, `'X DAYS SINCE...'` flip signs, wall tally marks, sky-halo dimming, rapid night-to-sunrise lighting sweeps.
  - Measure montage shot cadence and audio acceleration (ticking clock, rising pitch).
- **Required `per_video[vid]` JSON Record Shape:**
```json
{"time_montages":[{"frames":[1140,1265],"devices":["flip_calendar","rising_thermometer","caliper_gap"],"compressed_span":"6_months"}]}
```

#### Job 58: Visual Rhetoric, Visual-Verbal Counterpoint & Comic Undercutting
- **Output Paths:** `analysis/pillar_09/job_58_visual_rhetoric_visual_verbal_counterpoint/job_58_master_report.md` & `job_58_data.json`
- **Single Responsibility:** Measure the relationship between what the narrator says and what the screen shows—especially deadpan ironic contradictions.
- **Upstream Dependencies:** `Job 04, Job 10, Job 54`
- **Required Inputs (All 17 Videos):** Full script aligned side-by-side with frame contact sheets
- **Granular Inspection Checks (Apply Individually to Video 01–17, Then Merge):**
  - Classify every major beat as: `literal_illustration`, `visual_escalation` (screen is 10x crazier than calm VO), `ironic_contradiction` (VO says 'completely safe' while something explodes/breaks), or `silent_background_punchline`.
  - Measure the proportion of beats using irony/counterpoint vs pure literal illustration.
- **Required `per_video[vid]` JSON Record Shape:**
```json
{"counterpoint_beats":[{"frames":[620,695],"vo_text":"totally normal day","visual_reality":"room_empty_except_one_chair_and_hope_switch_off","mode":"ironic_contradiction"}]}
```

#### Job 59: Macro Pacing Arc, Shot-Length Rhythm & Pattern-Interrupt Cadence
- **Output Paths:** `analysis/pillar_09/job_59_macro_pacing_arc_shot_length/job_59_master_report.md` & `job_59_data.json`
- **Single Responsibility:** Quantify the exact rhythm of visual novelty across 0000..N-1 (cuts, camera shifts, expression snaps, VFX pops, lighting shifts).
- **Upstream Dependencies:** `Job 02, Job 31, Job 32`
- **Required Inputs (All 17 Videos):** Combined ledgers from Jobs 02, 27, 31, 32, 44, 46
- **Granular Inspection Checks (Apply Individually to Video 01–17, Then Merge):**
  - Calculate average, median, min, and max time between *any* visual pattern interrupt (cut OR internal camera shift OR major face/VFX change).
  - Plot pacing acceleration across Acts 1–4 (verify where cuts speed up during climax vs slow down on held deadpan dread beats).
- **Required `per_video[vid]` JSON Record Shape:**
```json
{"pacing_metrics":{"avg_shot_len_sec":3.4,"avg_visual_interrupt_sec":1.7,"max_static_hold_sec":2.6,"climax_cut_acceleration":true}}
```

#### Job 60: Audience Emotional Valence & Suspense-to-Comedy Whiplash Curve
- **Output Paths:** `analysis/pillar_09/job_60_audience_emotional_valence_suspense_to/job_60_master_report.md` & `job_60_data.json`
- **Single Responsibility:** Track the moment-by-moment emotional trajectory designed to maximize Shorts watch-through retention.
- **Upstream Dependencies:** `Job 04, Job 27, Job 54`
- **Required Inputs (All 17 Videos):** Full video + audio + script
- **Granular Inspection Checks (Apply Individually to Video 01–17, Then Merge):**
  - Score emotional state per act/beat (`curiosity`, `amusement`, `confusion`, `dread_tension`, `aha_revelation`, `shock_payoff`, `dark_irony`).
  - Pinpoint every suspense-to-comedy or comedy-to-horror whiplash pivot frame.
- **Required `per_video[vid]` JSON Record Shape:**
```json
{"valence_curve":[{"frames":[0,300],"emotion":"curiosity_amusement"},{"frames":[880,1220],"emotion":"eerie_dread"},{"frames":[1710,1799],"emotion":"dark_ironic_payoff"}]}
```

#### Job 61: Climax-to-Payoff Button Ending Architecture (Zero Loop-Back)
- **Output Paths:** `analysis/pillar_09/job_61_climax_to_payoff_button_ending/job_61_master_report.md` & `job_61_data.json`
- **Single Responsibility:** Reverse-engineer the final 3–6 seconds: climax delivery, ironic visual/verbal button, and hard cutoff (strictly verifying zero forced seamless loop-back).
- **Upstream Dependencies:** `Job 02, Job 04, Job 54`
- **Required Inputs (All 17 Videos):** Final 180 frames (`N-180..N-1`) + audio tail
- **Granular Inspection Checks (Apply Individually to Video 01–17, Then Merge):**
  - Classify payoff template: `deadpan_fg_plus_mushroom_cloud`, `silent_ironic_reveal`, `twist_spoken_punchline`, or `absurd_snap_escalation`.
  - Measure exact post-punchline tail frames before hard end-of-video cutoff (typically 8–24 frames).
  - Confirm zero loop-back sentence chaining back to Frame 0.
- **Required `per_video[vid]` JSON Record Shape:**
```json
{"ending_audit":{"template":"silent_ironic_reveal","punchline_frame":1762,"tail_hold_frames":37,"loop_back_present":false}}
```

#### Job 62: Mobile Readability, Cognitive Load & YouTube Shorts Safe-Zone/HUD Audit
- **Output Paths:** `analysis/pillar_09/job_62_mobile_readability_cognitive_load_youtube/job_62_master_report.md` & `job_62_data.json`
- **Single Responsibility:** Verify every frame against actual YouTube Shorts mobile UI overlays (right-side like/comment/share column, bottom channel/title/caption bar, top status bar).
- **Upstream Dependencies:** `Job 28, Job 53`
- **Required Inputs (All 17 Videos):** All key frames overlaid with 1080x1920 YouTube Shorts HUD safe-zone template
- **Granular Inspection Checks (Apply Individually to Video 01–17, Then Merge):**
  - Measure pixel clearance of faces, hero props, diegetic text, and captions against the Shorts right-column (`x > 900px, y > 960px`) and bottom-bar (`y > 1520px`).
  - Flag any crowded frames where >3 focal objects compete simultaneously.
- **Required `per_video[vid]` JSON Record Shape:**
```json
{"safe_zone_audit":{"focal_subject_y_band_px":[320,1220],"caption_y_center_px":1320,"hud_collision_frames":[]}}
```


---

### PILLAR 10: Composition, Transitions, UI, Captions & Post-Compositing

#### Job 63: Compositional Grid Geometry, Depth Layers & Figure-Ground Separation
- **Output Paths:** `analysis/pillar_10/job_63_compositional_grid_geometry_depth_layers/job_63_master_report.md` & `job_63_data.json`
- **Single Responsibility:** Audit vertical 9:16 compositional geometry: rule-of-thirds anchors, leading lines, foreground framing elements, and symmetrical elevation shots.
- **Upstream Dependencies:** `Job 28, Job 37, Job 62`
- **Required Inputs (All 17 Videos):** Key frames per shot
- **Granular Inspection Checks (Apply Individually to Video 01–17, Then Merge):**
  - Classify composition per shot (`center_dominant`, `rule_of_thirds_split`, `leading_lines_corridor`, `foreground_frame_within_frame`, `flat_symmetrical_elevation`).
  - Verify clear 3-plane depth staging (foreground occlusion prop → midground hero → background context).
- **Required `per_video[vid]` JSON Record Shape:**
```json
{"compositions":[{"shot_id":"S01","grid":"leading_lines_corridor","fg_layer":"desk_and_mug","mg_layer":"char_01_purple","bg_layer":"office_window_skyline"}]}
```

#### Job 64: Hard-Cut vs. Dissolve vs. Single-Take Landing Rules & Beat Alignment
- **Output Paths:** `analysis/pillar_10/job_64_hard_cut_vs_dissolve_vs/job_64_master_report.md` & `job_64_data.json`
- **Single Responsibility:** Decode the exact editorial rulebook governing WHERE every hard cut, cross-dissolve, or single-take camera pivot lands relative to spoken words and actions—and WHY each transition type was chosen.
- **Upstream Dependencies:** `Job 02, Job 04, Job 31, Job 32, Job 33`
- **Required Inputs (All 17 Videos):** Full `.mp4` + verbatim word ledger + cut/dissolve micro-strips
- **Granular Inspection Checks (Apply Individually to Video 01–17, Then Merge):**
  - For EVERY hard cut: log `cut_frame`, aligned spoken word/syllable, aligned physical action peak, and reason (`punchline_snap`, `reaction_whiplash`, `scale_shock`, `rapid_escalation`, `location_jump`).
  - For EVERY cross-dissolve: log `start_frame`, `50pct_peak_frame`, `end_frame`, duration in frames, aligned word, and reason (`time_passage`, `daydream_imagination`, `physics_analogy_entry`, `soft_location_bridge`, `dread_melt`).
  - For EVERY single-take pivot: document why Rick intentionally stayed cutless instead of cutting.
- **Required `per_video[vid]` JSON Record Shape:**
```json
{"transitions":[{"id":"T01","class":"hard_cut","start_frame":84,"mid_frame":84,"end_frame":85,"aligned_word":"actually","aligned_action":"head_turn_peak","reason":"reaction_whiplash"}]}
```

#### Job 65: Visual Blending of Cross-Dissolves, Double-Exposures & Match-Cut Portals
- **Output Paths:** `analysis/pillar_10/job_65_visual_blending_of_cross_dissolves/job_65_master_report.md` & `job_65_data.json`
- **Single Responsibility:** Reverse-engineer the exact visual blending mechanics of every non-hard-cut transition (opacity curves, double-exposure ghost framing, and world-in-object match-cut portals).
- **Upstream Dependencies:** `Job 02, Job 64`
- **Required Inputs (All 17 Videos):** 1-frame micro-strips across every dissolve, double-exposure, and portal match cut
- **Granular Inspection Checks (Apply Individually to Video 01–17, Then Merge):**
  - Measure dissolve frame length (typically 8–24 frames) and opacity curve (linear crossfade vs S-curve hold at 50/50 double exposure).
  - Audit geometric alignment during double exposures and match-cut portals (e.g., yacht daydream shrinking directly inside a glowing bedroom fishbowl, blueprint ghosting over roller coaster).
  - Check whether audio crossfades or stays sharp underneath the visual dissolve.
- **Required `per_video[vid]` JSON Record Shape:**
```json
{"visual_blends":[{"id":"B01","type":"match_cut_portal","frames":[540,564],"duration_f":24,"geo_anchor":"fishbowl_circle_center","opacity_curve":"easeInOut"}]}
```

#### Job 66: Word-by-Word Caption Typography, Stroke Styling & Pop Animation Curve
- **Output Paths:** `analysis/pillar_10/job_66_word_by_word_caption_typography/job_66_master_report.md` & `job_66_data.json`
- **Single Responsibility:** Measure exact on-screen caption styling, chunk size (1–3 words), font weight, stroke thickness, drop shadow, highlight color, and pop-in scale curve.
- **Upstream Dependencies:** `Job 04, Job 62`
- **Required Inputs (All 17 Videos):** Native full-res frames containing captions (1-frame strips on caption swaps)
- **Granular Inspection Checks (Apply Individually to Video 01–17, Then Merge):**
  - Measure font style (heavy rounded/geometric sans-serif, lowercase or sentence-case vs ALL CAPS), font height in pixels, fill color (`#FFFFFF`), outline stroke thickness (`4–8px` black), and drop shadow offset.
  - Count words shown simultaneously (e.g., 1 word at a time vs 2–3 word phrase) and exact pop-in scale animation (e.g., `0.85 → 1.06 → 1.00` over 3 frames, or crisp instant pop).
  - Verify exact screen `(x, y)` center coordinates and consistency across the entire video.
- **Required `per_video[vid]` JSON Record Shape:**
```json
{"captions":{"font_class":"heavy_geometric_sans","casing":"lowercase_or_mixed","words_per_chunk":[1,2],"fill_hex":"#FFFFFF","stroke_px":6,"y_center_px":1340,"pop_frames":3}}
```

#### Job 67: Diegetic UI, Printed Media & Information Graphics
- **Output Paths:** `analysis/pillar_10/job_67_diegetic_ui_printed_media_information/job_67_master_report.md` & `job_67_data.json`
- **Single Responsibility:** Catalog every in-world screen, printed graphic, and informational insert: smartphones, spinning newspapers, paint swatches, stopwatches, CCTV grids, scoreboards, and dashcam HUDs.
- **Upstream Dependencies:** `Job 08, Job 10, Job 35`
- **Required Inputs (All 17 Videos):** Full-res frames of UI, screens, newspapers, and charts
- **Granular Inspection Checks (Apply Individually to Video 01–17, Then Merge):**
  - Audit typography, color contrast, and animation of diegetic UI (e.g., phone deposit notification `+$4,850`, `Inbox (0)`, spinning 1920s front-page newspaper, `CAM 24` CCTV overlay, `REC` red dot).
  - Verify how information stays readable in <1.5 seconds on a mobile phone (giant numbers, minimal clutter, high-contrast cards).
- **Required `per_video[vid]` JSON Record Shape:**
```json
{"diegetic_ui":[{"frame_span":[210,275],"device":"smartphone_screen","key_text":"+$4,850","animation":"notification_slide_pop"}]}
```

#### Job 68: Compositing Polish, Glow/Bloom Passes, Vignettes & Camera Shake Integration
- **Output Paths:** `analysis/pillar_10/job_68_compositing_polish_glow_bloom_passes/job_68_master_report.md` & `job_68_data.json`
- **Single Responsibility:** Measure post-processing finishing passes applied over the raw 3D render: emissive bloom, edge vignette, chromatic aberration (if any), color grading, and procedural impact camera shake.
- **Upstream Dependencies:** `Job 25, Job 43, Job 44`
- **Required Inputs (All 17 Videos):** Full-res frames comparing bright emissives, dark edges, and impact sequences
- **Granular Inspection Checks (Apply Individually to Video 01–17, Then Merge):**
  - Measure bloom threshold, tint, and radius around neon lights, lanterns, fluorescent panels, and rage eyes.
  - Check edge vignette intensity (subtle darkening in horror/night scenes vs clean bright corners in comedy daylight).
  - Measure impact camera shake amplitude (pixels), decay duration (frames), and frequency.
- **Required `per_video[vid]` JSON Record Shape:**
```json
{"post_fx":{"bloom_active":true,"bloom_radius_px":24,"vignette_mood_dependent":true,"impact_shake_amp_px":14,"shake_decay_frames":10}}
```

#### Job 69: Asset Reuse, Modular Kits & Studio Production Efficiency Audit
- **Output Paths:** `analysis/pillar_10/job_69_asset_reuse_modular_kits_studio/job_69_master_report.md` & `job_69_data.json`
- **Single Responsibility:** Identify exactly how Rick's Clips ships high-quality animations quickly via modular character bases, reusable room kits, prop duplication, and shortcut framing.
- **Upstream Dependencies:** `Job 03, Job 11, Job 12, Job 13`
- **Required Inputs (All 17 Videos):** Cross-shot asset inventory
- **Granular Inspection Checks (Apply Individually to Video 01–17, Then Merge):**
  - Flag every reused base mesh, mirrored/recolored character, tiled wall/floor module, and off-screen cheating technique (e.g., close-up avoiding modeling an entire background).
  - Quantify the ratio of reusable kit assets vs episode-unique hero assets so our Stage 3 Asset Contract maximizes speed.
- **Required `per_video[vid]` JSON Record Shape:**
```json
{"reuse_audit":{"kit_reusable_pct":74,"unique_hero_props_count":4,"reused_modules":["base_humanoid_rig","office_tile_wall","standard_chair"]}}
```


---

### PILLAR 11: Voice, Foley, Sound Design & Dynamic Music Mix

#### Job 70: Voiceover Delivery Cadence, Pitch Acting (Narrator vs. Character Quotes) & Breath Editing
- **Output Paths:** `analysis/pillar_11/job_70_voiceover_delivery_cadence_pitch_acting/job_70_master_report.md` & `job_70_data.json`
- **Single Responsibility:** Analyze vocal performance style, inflection arcs, narrator-vs-quoted-character vocal shifts, and aggressive breath/silence trimming.
- **Upstream Dependencies:** `Job 04`
- **Required Inputs (All 17 Videos):** Separated `vocals.wav` + pitch contour + waveform
- **Granular Inspection Checks (Apply Individually to Video 01–17, Then Merge):**
  - Measure speaking speed (WPM), pitch range (Hz), emphasis spikes on key nouns/numbers, and conversational storytelling tone.
  - Compare narrator timbre vs quoted character dialogue (pitch shift, comedic exaggeration, EQ telephone/intercom filters if any).
  - Verify zero dead air between sentences except deliberate comedic/suspense beat pauses.
- **Required `per_video[vid]` JSON Record Shape:**
```json
{"vo_delivery":{"mean_wpm":176,"narrator_f0_hz_mean":138,"breath_trim_threshold_ms":90,"quoted_line_pitch_shift":true}}
```

#### Job 71: Vocal DSP Chain (EQ Presence, Broadcast Compression & Clarity)
- **Output Paths:** `analysis/pillar_11/job_71_vocal_dsp_chain_eq_presence/job_71_master_report.md` & `job_71_data.json`
- **Single Responsibility:** Reverse-engineer the vocal processing chain that keeps narration punchy and intelligible on tiny phone speakers over dense music and SFX.
- **Upstream Dependencies:** `Job 70`
- **Required Inputs (All 17 Videos):** Separated `vocals.wav` + spectral density plot + dynamic range stats
- **Granular Inspection Checks (Apply Individually to Video 01–17, Then Merge):**
  - Measure frequency balance: high-pass rumble cut (~80-100Hz), chest warmth (~150-250Hz), mud scoop (~300-500Hz), presence boost (~2.5-5kHz), air shelf (~10kHz).
  - Estimate compression dynamic range (crest factor / LRA in LU) and de-esser / limiting behavior.
- **Required `per_video[vid]` JSON Record Shape:**
```json
{"vocal_dsp":{"hpf_hz":85,"presence_boost_khz":3.5,"lra_lu":3.2,"peak_ceiling_dbfs":-1.0}}
```

#### Job 72: Diegetic Foley & Physical Material Sound Layering
- **Output Paths:** `analysis/pillar_11/job_72_diegetic_foley_physical_material_sound/job_72_master_report.md` & `job_72_data.json`
- **Single Responsibility:** Log every realistic physical material sound tied to on-screen motion: footsteps, paper rustles, chair squeaks, metallic clicks, doors, rain on glass, pen scratches.
- **Upstream Dependencies:** `Job 05, Job 42`
- **Required Inputs (All 17 Videos):** Separated `sfx/other` stem + full `mix.wav` + synced video
- **Granular Inspection Checks (Apply Individually to Video 01–17, Then Merge):**
  - Catalog every Foley event with exact `start_frame`, physical source (`prop_id`/`char_id`), surface material (tile, wood, gravel, metal), and relative loudness.
  - Note layering density (e.g., quiet background footsteps + crisp foreground mug clink).
- **Required `per_video[vid]` JSON Record Shape:**
```json
{"foley_events":[{"frame":118,"source":"PROP_MUG","sound":"ceramic_set_down_on_desk","db_rel_vo":-14}]}
```

#### Job 73: Hard SFX, Comic Punctuation, Whooshes, Risers & Sub-Bass Impacts
- **Output Paths:** `analysis/pillar_11/job_73_hard_sfx_comic_punctuation_whooshes/job_73_master_report.md` & `job_73_data.json`
- **Single Responsibility:** Catalog all non-diegetic or hyper-real sound design punctuation: whip-pan whooshes, cartoon pop/bonks, horror stingers, tension risers, and sub-bass booms.
- **Upstream Dependencies:** `Job 05, Job 43, Job 44`
- **Required Inputs (All 17 Videos):** Separated `sfx` / `drums` stems + Mel-spectrogram
- **Granular Inspection Checks (Apply Individually to Video 01–17, Then Merge):**
  - Log every punctuation SFX with exact `start_frame`, category (`whoosh`, `pop_caption_or_ui`, `comic_bonk`, `tension_riser`, `sub_boom`, `lightning_crackle`, `record_scratch`), duration, and paired visual beat.
  - Measure riser build durations (frames) leading into climactic reveals or explosions.
- **Required `per_video[vid]` JSON Record Shape:**
```json
{"hard_sfx":[{"frame":980,"category":"lightning_crackle_plus_sub_boom","duration_f":28,"paired_vfx":"anime_rage_lightning"}]}
```

#### Job 74: Environmental Ambience & Weather Acoustic Beds
- **Output Paths:** `analysis/pillar_11/job_74_environmental_ambience_weather_acoustic_beds/job_74_master_report.md` & `job_74_data.json`
- **Single Responsibility:** Identify continuous room-tone and environmental acoustic beds that ground each 3D location in physical space.
- **Upstream Dependencies:** `Job 05, Job 07, Job 45`
- **Required Inputs (All 17 Videos):** Quiet gaps in `mix.wav` + separated background stem
- **Granular Inspection Checks (Apply Individually to Video 01–17, Then Merge):**
  - Catalog acoustic bed per location (`fluorescent_office_hum`, `heavy_rain_and_thunder`, `windy_desert_canyon`, `jail_cell_reverb`, `space_station_drone`, `ocean_waves`).
  - Verify hard-cut vs crossfade transitions of ambience across scene cuts.
- **Required `per_video[vid]` JSON Record Shape:**
```json
{"ambience_beds":[{"loc_id":"LOC_01","frames":[0,620],"type":"office_hvac_and_distant_typing","db_rel_vo":-26}]}
```

#### Job 75: Dynamic Multi-Cue Music Scoring & Genre-to-Beat Shifts
- **Output Paths:** `analysis/pillar_11/job_75_dynamic_multi_cue_music_scoring/job_75_master_report.md` & `job_75_data.json`
- **Single Responsibility:** Audit how music switches genres and moods mid-video to match era, comedy, suspense, and horror pivots.
- **Upstream Dependencies:** `Job 05, Job 27, Job 54`
- **Required Inputs (All 17 Videos):** Separated `music.wav` + full `mix.wav`
- **Granular Inspection Checks (Apply Individually to Video 01–17, Then Merge):**
  - Log every distinct music cue (`CUE_01..`), exact `start_frame` and `end_frame`, genre/instrumentation (e.g., bouncy marimba/xylophone, ragtime piano, Western banjo, East Asian plucked strings, tense pizzicato strings, eerie low horror drone).
  - Document exact cue-switch mechanics (hard stop on comedic freeze, stinger hit into new genre, smooth crossfade).
- **Required `per_video[vid]` JSON Record Shape:**
```json
{"music_cues":[{"cue_id":"M01","frames":[0,840],"genre":"quirky_corporate_marimba","exit_style":"hard_stop_on_breaker_click"},{"cue_id":"M02","frames":[852,1760],"genre":"eerie_dark_horror_drone"}]}
```

#### Job 76: Musical Tempo (BPM), Beat Grid & Arrangement Escalation
- **Output Paths:** `analysis/pillar_11/job_76_musical_tempo_bpm_beat_grid/job_76_master_report.md` & `job_76_data.json`
- **Single Responsibility:** Extract BPM, rhythmic pulse, and instrumental layering builds within each music cue.
- **Upstream Dependencies:** `Job 75`
- **Required Inputs (All 17 Videos):** Separated `music.wav` + librosa beat-tracker output
- **Granular Inspection Checks (Apply Individually to Video 01–17, Then Merge):**
  - Measure BPM per cue and verify whether tempo accelerates or drops across acts.
  - Log arrangement escalation (sparse bass/plucks in Act 1 → full percussion/strings in Act 3 climax → sudden drop before payoff).
- **Required `per_video[vid]` JSON Record Shape:**
```json
{"tempo_map":[{"cue_id":"M01","bpm":118,"arrangement_layers":["marimba","pizzicato_bass"],"escalation_frame":420}]}
```

#### Job 77: Macro Loudness Contour (LUFS), Pre-Payoff Dips & Vocal-Triggered Ducking
- **Output Paths:** `analysis/pillar_11/job_77_macro_loudness_contour_lufs_pre/job_77_master_report.md` & `job_77_data.json`
- **Single Responsibility:** Quantify integrated loudness (LUFS), true peak (dBTP), music ducking depth under VO, and deliberate pre-payoff quiet dips.
- **Upstream Dependencies:** `Job 05, Job 71, Job 75`
- **Required Inputs (All 17 Videos):** Full `mix.wav` + `vocals.wav` + `music.wav` via `pyloudnorm`
- **Granular Inspection Checks (Apply Individually to Video 01–17, Then Merge):**
  - Measure integrated LUFS (typically `-14` to `-11 LUFS` for punchy YouTube Shorts), short-term LUFS curve, and true peak ceiling.
  - Measure sidechain/automation ducking of music under VO (typically `-16` to `-22 dB` relative to VO).
  - Identify pre-climax quiet dips used to maximize perceived loudness of the final payoff hit.
- **Required `per_video[vid]` JSON Record Shape:**
```json
{"loudness":{"integrated_lufs":-12.4,"true_peak_dbtp":-0.8,"music_under_vo_db":-18.5,"pre_payoff_dip_frames":[1738,1758]}}
```

#### Job 78: Stereo Panning, Motion-Tracked SFX & Acoustic Depth Layering
- **Output Paths:** `analysis/pillar_11/job_78_stereo_panning_motion_tracked_sfx/job_78_master_report.md` & `job_78_data.json`
- **Single Responsibility:** Measure stereo image width, L/R panning of off-screen or moving sound sources, and foreground-dry vs background-wet reverb depth.
- **Upstream Dependencies:** `Job 72, Job 73, Job 74`
- **Required Inputs (All 17 Videos):** Stereo `mix.wav` L/R correlation and pan telemetry
- **Granular Inspection Checks (Apply Individually to Video 01–17, Then Merge):**
  - Verify VO and sub-bass impacts remain strictly mono-centered (`pan = 0.0`).
  - Log directional L/R panning of passing vehicles, off-screen bangs, and crowd reactions.
  - Measure dry/wet reverb contrast between close foreground Foley and distant cavernous/hallway echoes.
- **Required `per_video[vid]` JSON Record Shape:**
```json
{"stereo_mix":{"vo_centered":true,"music_width":"medium_wide","pan_events":[{"frame":310,"sound":"passing_car","pan_start":-0.8,"pan_end":0.8}]}}
```


---

### PILLAR 12: Cross-Modal Sync, QA Reconciliation & Production Blueprint

#### Job 79: Frame-Accurate Audio-Visual Sync, Beat-Locks & J/L Cut Offsets
- **Output Paths:** `analysis/pillar_12/job_79_frame_accurate_audio_visual_sync/job_79_master_report.md` & `job_79_data.json`
- **Single Responsibility:** Measure exact frame offsets between audio cues (spoken words, music drops, SFX) and visual transitions (cuts, dissolves, camera shifts, captions).
- **Upstream Dependencies:** `Job 02, Job 04, Job 64, Job 73, Job 75`
- **Required Inputs (All 17 Videos):** Combined frame ledgers + waveform transient overlays
- **Granular Inspection Checks (Apply Individually to Video 01–17, Then Merge):**
  - Measure exact frame delta (`visual_frame - audio_transient_frame`) across all cuts, caption pops, and SFX hits.
  - Log every J-cut (next scene's audio/ambience enters `4–12` frames early) and L-cut (previous audio trails across cut).
  - Verify whether music beats lock directly to cuts or remain secondary to spoken script cadence.
- **Required `per_video[vid]` JSON Record Shape:**
```json
{"sync_offsets":{"median_sfx_visual_delta_f":0,"j_cuts":[{"cut_frame":840,"audio_lead_frames":8,"audio_type":"horror_drone_swell"}],"caption_word_delta_f":0}}
```

#### Job 80: Impact Cinematography & Acoustic Coupling
- **Output Paths:** `analysis/pillar_12/job_80_impact_cinematography_acoustic_coupling/job_80_master_report.md` & `job_80_data.json`
- **Single Responsibility:** Reverse-engineer the exact multi-sensory stack fired on major punchlines, crashes, and shock reveals (camera jolt + hit-stop + VFX + debris + Foley + sub-boom).
- **Upstream Dependencies:** `Job 41, Job 43, Job 44, Job 68, Job 73`
- **Required Inputs (All 17 Videos):** 1-frame strips + multi-stem audio zooms on every major impact event
- **Granular Inspection Checks (Apply Individually to Video 01–17, Then Merge):**
  - Deconstruct every high-impact moment frame-by-frame (`T-3f` to `T+12f`) across all coupled channels: camera shake, hit-stop freeze, flash/bloom spike, 2D VFX overlay, 3D debris, music cut, Foley crack, and sub-bass boom.
  - Extract reusable 'Impact Recipe' templates for Stage 2/4 directing helpers.
- **Required `per_video[vid]` JSON Record Shape:**
```json
{"impact_recipes":[{"name":"comic_rage_snap","t0_frame":980,"hit_stop_f":2,"shake_px":12,"vfx":"red_eyes_lightning","sfx":"crackle_sub_boom","music_action":"instant_mute_15f"}]}
```

#### Job 81: Cross-Job QA, Schema Validation & Frame-Integrity Reconciliation
- **Output Paths:** `analysis/pillar_12/job_81_cross_job_qa_schema_validation/job_81_master_report.md` & `job_81_data.json`
- **Single Responsibility:** Audit Jobs 01–80 across all 17 videos to guarantee zero frame gaps, zero contradictory entity IDs, zero missing schemas, and 100% factual alignment.
- **Upstream Dependencies:** `Jobs 01–80`
- **Required Inputs (All 17 Videos):** All `job_01..80` reports and JSON ledgers across all 17 videos
- **Granular Inspection Checks (Apply Individually to Video 01–17, Then Merge):**
  - Verify every frame `0000..N-1` in all 17 videos is accounted for across Shot, Script, Audio, Lighting, and Camera ledgers.
  - Reconcile any timestamp or ID mismatches across pillars before allowing corpus synthesis.
  - Certify zero hallucinated or skipped videos (`17/17` verified per job).
- **Required `per_video[vid]` JSON Record Shape:**
```json
{"qa_status":"PASS","videos_verified":17,"jobs_reconciled":80,"frame_gap_errors":0,"schema_errors":0}
```

#### Job 82: 17-Video Rick's Clips Master Style Fingerprint & Consistency Matrix
- **Output Paths:** `analysis/pillar_12/job_82_17_video_rick_s_clips/job_82_master_report.md` & `job_82_data.json`
- **Single Responsibility:** Separate immutable Channel DNA (constant across 85–100% of all 17 videos) from Story-Variable parameters (era, lighting mood, props, music genre).
- **Upstream Dependencies:** `Jobs 01–81`
- **Required Inputs (All 17 Videos):** Merged consensus sections of Jobs 01–81 across all 17 videos
- **Granular Inspection Checks (Apply Individually to Video 01–17, Then Merge):**
  - Classify every measured parameter into `IMMUTABLE_CHANNEL_DNA` (must be locked in `channel_dna.json`) vs `CONDITIONAL_DIRECTION_RULE` (must be locked in `direction_rules.json`) vs `EPISODE_STORY_VARIABLE`.
  - Compute exact cross-video mean, median, min, max, and 10th–90th percentile confidence bands across all 17 videos.
- **Required `per_video[vid]` JSON Record Shape:**
```json
{"fingerprint":{"sample_size_videos":17,"immutable_constants_count":48,"conditional_rules_count":36,"consistency_score_pct":96.4}}
```

#### Job 83: Unified Frame-Indexed Master Timeline Ledger (0000..N-1)
- **Output Paths:** `analysis/pillar_12/job_83_unified_frame_indexed_master_timeline/job_83_master_report.md` & `job_83_data.json`
- **Single Responsibility:** Assemble a unified multi-modal master timeline schema joining visual, camera, lighting, acting, transition, caption, and audio events on a single frame clock for every video.
- **Upstream Dependencies:** `Jobs 01–82`
- **Required Inputs (All 17 Videos):** Validated JSON ledgers from Jobs 01–82
- **Granular Inspection Checks (Apply Individually to Video 01–17, Then Merge):**
  - Produce a compact unified timeline structure per video aligning Shot ID, Lighting Mood, Camera Move, Active Entities, Face States, Transitions, Spoken Word, Caption, Music Cue, and SFX on shared frame indexes.
  - Use this unified schema as the exact structural blueprint for Stage 3/4 `manifest.json` and `episode_manifest.json`.
- **Required `per_video[vid]` JSON Record Shape:**
```json
{"unified_timeline_schema_version":"1.0","videos_compiled":17,"aligned_tracks":["shot","lighting","camera","acting","transitions","captions","audio"]}
```

#### Job 84: Engine-Agnostic Production Blueprint & Stage-2 Handoff Certification
- **Output Paths:** `analysis/pillar_12/job_84_engine_agnostic_production_blueprint_stage/job_84_master_report.md` & `job_84_data.json`
- **Single Responsibility:** Synthesize all 83 upstream forensic audits into an engine-agnostic technical build specification ready for File 02's 5-Layer Translation System and 12 Pillar Skills Compiler.
- **Upstream Dependencies:** `Jobs 01–83`
- **Required Inputs (All 17 Videos):** Jobs 01–83 merged reports + `pipeline_state.json`
- **Granular Inspection Checks (Apply Individually to Video 01–17, Then Merge):**
  - Translate all visual, shader, lighting, camera, animation, VFX, transition, caption, and audio findings into engine-agnostic technical requirements (mapping cleanly to Blender EEVEE Full, Blender EEVEE 4GB, Godot 4 Vulkan, and Three.js R3F).
  - Certify `84/84` jobs across `17/17` videos are saved, verified, and committed in GitHub.
  - Emit the formal **STAGE 1 COMPLETE — READY FOR FILE 02** handoff lock.
- **Required `per_video[vid]` JSON Record Shape:**
```json
{"stage_1_complete":true,"jobs_completed":84,"videos_per_job":17,"ready_for_file_02":true}
```


---

## 6. Stage 1 Completion Gate (End of Job 84)

When `Job 84` finishes across all 17 videos and passes `scripts/validate_job_output.py --job 84 --verify-all`:
1. Confirm `pipeline_state.json` records `completed_count: 84`, `videos_audited: 17` for every job `01..84`, and `merged_report_saved: true` for every job `01..84`.
2. Commit the final Stage 1 checkpoint:
   ```bash
   git add pipeline_state.json analysis/pillar_12/job_84_*
   git commit -m "chore(analysis): complete all 84 atomic jobs across 17 videos — Stage 1 Certified"
   git tag stage-1-analysis-complete
   ```
3. **HARD STOP.** Output:
   > `STAGE 1 FORENSIC ANALYSIS COMPLETE (84/84 Jobs x 17 Videos Verified & Committed). Ready for File 02: 02_TRANSLATION_LAYER_AND_12_PILLAR_SKILLS_COMPILER.md.`
