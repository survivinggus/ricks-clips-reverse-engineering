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

---

## Corpus & Environment Notes (read on every resume)
- **Master spec:** `docs/01_MASTER_84_JOB_FORENSIC_ANALYSIS_SPEC.md` (sha256 `ef9662aa5c40fbc5958c474f5feb383361673c7fd82f42a12ca5dc3519ac8c3b`). It is the only authority for job scope, output paths, JSON shapes and report structure.
- **Video map:** `pipeline_state.json → video_sources` maps `video_01..video_17` to each source title and file. Order = the order of the user's original 17 contact sheets.
- **Frame index convention:** 0-based `0000..N-1`. File `fNNNNN` = frame index `NNNNN`. `N` and `FPS` are always read from `local_extracted/video_XX/meta.json`; never hardcode them.
- **Frame source (user directive):** `frames_raw/` = the user's own `*_all_frames_1080p.zip` frames (1080×1920 JPEG, renamed to 0-based `fNNNNN.jpg`) for 15 videos. Frames a zip lacks (all of video_10 and video_17, and video_14 frames 0000–0947) are decoded from `local_media/video_XX.mp4` as lossless `fNNNNN.png`. Zip alignment is verified at offset 0 against the MP4.
- **Colour pipeline (important for Jobs 15, 16, 20, 21, 25 and any hex measurement):** the zips were decoded with the **BT.601** matrix, while every stream is tagged **BT.709** limited range (measured: zip ≈ BT.601 decode, MAD 1.6; vs BT.709 decode MAD ~5, saturated colours shifted up to ~10–15 levels). The MP4-decoded frames use the same BT.601 matrix, so the whole corpus shares one consistent pipeline. When a job reports absolute hex/HSL values, state this and, where exact source colour matters, also give the BT.709-corrected value (re-decode the frame from the MP4 with `in_color_matrix=bt709`).
- **HUD frames (disk-limited):** HUD-stamped copies of all 31,399 frames do not fit on disk, so `frames_hud/` is materialised on demand, deterministically, for any range a job inspects:
  `python scripts/ingest_corpus.py frames --video 01 --range 0-120 --hud`
  Contact sheets and micro-strips are already HUD-labelled. On-demand micro-strip: `python scripts/ingest_corpus.py strip --video 01 --center 687 --radius 3`.
- **Integrity:** `frame_hashes.json` holds one ffmpeg framemd5 per decoded frame (exact N, CFR check, duplicate-frame detection).
- **Ingestion outputs per video (`local_extracted/video_XX/`):** `meta.json`, `frame_hashes.json`, `frames_raw/`, `contact_sheets/` (5×5, 270×480 tiles, every frame, labelled), `micro_strips/` + `cut_candidates.json`, `audio_stems/` (mix, vocals, drums, bass, other, music = drums+bass+other; 48 kHz/24-bit; demucs htdemucs on CPU), `telemetry_plots/` (transcript.json: faster-whisper medium.en word-level with frames; lufs.json; beats.json; envelope.json; waveform.png; spectrogram.png), `ingest_report.json`.
- **Source audio** is AAC 44.1 kHz stereo; mix.wav is resampled (soxr) to 48 kHz/24-bit as the spec requires.
- **Validation:** `python scripts/validate_job_output.py --ingestion` (corpus) / `--job NN` / `--job 84 --verify-all`.
