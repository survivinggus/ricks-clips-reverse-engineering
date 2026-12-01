#!/usr/bin/env python3
"""
validate_job_output.py — Stage 1 gatekeeper (File 01 §1 Iron Laws, §2.4 rules 3–5, §4).

  python scripts/validate_job_output.py --ingestion [--update-state]   # 17-video ingestion gate
  python scripts/validate_job_output.py --job NN [--update-state]      # one job: report + JSON + deps
  python scripts/validate_job_output.py --job 84 --verify-all          # every job 01..84 + Stage-1 gate

Checks for --job NN
  1. Dependency gate: every upstream job in pipeline_state.json is COMPLETED with videos_audited == 17.
  2. Files exist at the exact spec output dir: job_NN_master_report.md + job_NN_data.json.
  3. Report structure: title line, PART 1 / PART 2 / PART 3 headings, coverage table listing all 17
     videos as VERIFIED, one '### Video XX' section per video (01..17), each with the 4 required
     sub-parts, and the 5 required Part-3 sub-sections.
  4. Anti-shortcut: no 'same as video', 'see above', 'similar to video', 'as above', 'ditto', 'TODO', 'TBD'.
  5. Frame citations: every fNNNNN / frame range cited inside a video's section is within 0..N-1 of
     that video's meta.json (no hallucinated frame indexes).
  6. JSON: valid, has per_video with exactly video_01..video_17 (each non-empty) and non-empty
     merged_consensus; frame-like integer fields inside per_video[vid] are within 0..N-1.
  7. Ledger coverage (when present): any per_video list of segments with start_frame/end_frame named
     shots / timeline_segments / lighting_arc must cover 0..N-1 contiguously with no gaps/overlaps.
Exit code 0 = PASS, 1 = FAIL.
"""
import argparse, json, re, sys, math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
VIDEOS = [f'video_{i:02d}' for i in range(1, 18)]
FORBIDDEN = [r'same as video', r'see above', r'similar to video', r'as above', r'\bditto\b', r'\bTODO\b', r'\bTBD\b',
             r'identical to video \d+', r'refer to video \d+']
PART2_SUBS = ['Executive Diagnostic Findings', 'Frame-Indexed Data Ledger', 'Forensic Notes', 'Quantitative Distribution Metrics']
PART3_SUBS = ['Cross-Video Quantitative Synthesis', 'Immutable Channel DNA', 'Conditional Direction Rules',
              'Outliers, Edge Cases', 'Job Completion Gate']
COVERAGE_KEYS = {'shots', 'timeline_segments', 'lighting_arc'}
FRAME_KEYS = re.compile(r'(^|_)(frame|frames|start_frame|end_frame|cut_frame|impact_frame|t0_frame|event_frame|pivot_frame|'
                        r'punchline_frame|shift_start_frame|shift_lock_frame|transit_start_frame|boundary_cross_frame|arrival_frame|'
                        r'first_word_frame|first_interrupt_frame|mid_frame|escalation_frame)$')


def load_state():
    return json.load(open(ROOT / 'pipeline_state.json'))


def meta(vid):
    p = ROOT / 'local_extracted' / vid / 'meta.json'
    return json.load(open(p)) if p.exists() else None


class Result:
    def __init__(self, name):
        self.name, self.errors, self.notes = name, [], []

    def fail(self, msg):
        self.errors.append(msg)

    def ok(self):
        return not self.errors

    def show(self):
        print(f'[{"PASS" if self.ok() else "FAIL"}] {self.name}')
        for n in self.notes:
            print(f'   - {n}')
        for e in self.errors[:60]:
            print(f'   ✗ {e}')
        if len(self.errors) > 60:
            print(f'   ✗ ... {len(self.errors) - 60} more')

# ------------------------------------------------------------------ ingestion gate


def validate_ingestion(update_state=False):
    r = Result('INGESTION 17/17')
    st = load_state()
    rows = {}
    for vid in VIDEOS:
        rp = ROOT / 'local_extracted' / vid / 'ingest_report.json'
        if not (ROOT / 'local_media' / f'{vid}.mp4').exists():
            r.fail(f'{vid}: local_media/{vid}.mp4 missing')
        if not rp.exists():
            r.fail(f'{vid}: ingest_report.json missing')
            continue
        rep = json.load(open(rp))
        m = meta(vid)
        N = m['total_frames']
        fr = ROOT / 'local_extracted' / vid / 'frames_raw'
        got = sorted(int(p.stem[1:]) for p in fr.iterdir()) if fr.exists() else []
        if got != list(range(N)):
            r.fail(f'{vid}: frames_raw not contiguous 0..{N - 1} ({len(got)} files)')
        hashes = json.load(open(ROOT / 'local_extracted' / vid / 'frame_hashes.json'))
        if len(hashes['md5']) != N:
            r.fail(f'{vid}: frame_hashes count {len(hashes["md5"])} != N {N}')
        if rep['status'] != 'VERIFIED':
            r.fail(f'{vid}: ingest status {rep["status"]} {rep["checks"]}')
        if rep['dropped_frames'] != 0:
            r.fail(f'{vid}: dropped_frames={rep["dropped_frames"]}')
        rows[vid] = {'title': m['title'], 'width': m['width'], 'height': m['height'], 'fps': m['fps'],
                     'frame_rate_mode': m['frame_rate_mode'], 'total_frames': N, 'frame_index_range': m['frame_index_range'],
                     'duration_sec': round(m['duration_sec'], 3), 'codec': m['codec'], 'audio_sr_source': m['audio_sr'],
                     'contact_sheets': m.get('contact_sheets'), 'cut_candidates': m.get('cut_candidates'),
                     'transcript_words': rep['checks'].get('transcript_words'), 'dropped_frames': rep['dropped_frames'],
                     'frame_sources': [f"{s['origin']}[{s['frames'][0]}-{s['frames'][1]}]" for s in m['frames_policy']['sources']],
                     'status': rep['status']}
    r.notes.append(f'{sum(1 for v in rows.values() if v["status"] == "VERIFIED")}/17 videos VERIFIED, '
                   f'{sum(v["total_frames"] for v in rows.values())} frames total')
    if update_state and r.ok():
        st['ingestion_complete'] = True
        st['ingestion'] = rows
        json.dump(st, open(ROOT / 'pipeline_state.json', 'w'), indent=2, ensure_ascii=False)
        r.notes.append('pipeline_state.json: ingestion_complete = true')
    r.show()
    return r.ok(), rows

# ------------------------------------------------------------------ job gate


def walk_frames(obj, path=''):
    """yield (path, int) for frame-like integer fields."""
    if isinstance(obj, dict):
        for k, v in obj.items():
            p = f'{path}.{k}'
            if FRAME_KEYS.search(k):
                vals = v if isinstance(v, list) else [v]
                for x in vals:
                    if isinstance(x, list):
                        for y in x:
                            if isinstance(y, int):
                                yield p, y
                    elif isinstance(x, int) and not isinstance(x, bool):
                        yield p, x
            yield from walk_frames(v, p)
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            yield from walk_frames(v, f'{path}[{i}]')


def coverage_lists(obj, path=''):
    if isinstance(obj, dict):
        for k, v in obj.items():
            if k in COVERAGE_KEYS and isinstance(v, list) and v and isinstance(v[0], dict):
                yield f'{path}.{k}', v
            yield from coverage_lists(v, f'{path}.{k}')
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            yield from coverage_lists(v, f'{path}[{i}]')


def seg_bounds(s):
    if 'start_frame' in s and 'end_frame' in s:
        return s['start_frame'], s['end_frame']
    if 'frames' in s and isinstance(s['frames'], list) and len(s['frames']) == 2:
        return s['frames'][0], s['frames'][1]
    return None


def validate_job(nn, update_state=False):
    nn = f'{int(nn):02d}'
    st = load_state()
    job = st['stage_1_analysis']['jobs'][nn]
    r = Result(f'JOB {nn}: {job["title"]}')
    # 1. dependency gate
    for dep in job['dependencies']:
        dj = st['stage_1_analysis']['jobs'][dep]
        if dj['status'] != 'COMPLETED' or dj['videos_audited'] != 17:
            r.fail(f'dependency job {dep} not COMPLETED/17 (status={dj["status"]}, videos={dj["videos_audited"]})')
    if not st.get('ingestion_complete'):
        r.fail('ingestion_complete is false')
    # 2. files
    d = ROOT / job['output_dir']
    rp, jp = d / f'job_{nn}_master_report.md', d / f'job_{nn}_data.json'
    if not rp.exists():
        r.fail(f'missing {rp.relative_to(ROOT)}')
    if not jp.exists():
        r.fail(f'missing {jp.relative_to(ROOT)}')
    if not r.ok() and not (rp.exists() and jp.exists()):
        r.show()
        return False
    md = open(rp).read()
    metas = {v: meta(v) for v in VIDEOS}
    # 3. structure
    if not re.search(rf'^# JOB {nn}: .+\(Pillar {job["pillar"]} — 17-Video Master Report\)', md, re.M):
        r.fail(f'title line must be "# JOB {nn}: <title> (Pillar {job["pillar"]} — 17-Video Master Report)"')
    for h in ['## PART 1', '## PART 2', '## PART 3']:
        if h not in md:
            r.fail(f'missing heading {h}')
    p1 = md.split('## PART 2')[0]
    p2 = md.split('## PART 2')[1].split('## PART 3')[0] if '## PART 2' in md and '## PART 3' in md else ''
    p3 = md.split('## PART 3')[1] if '## PART 3' in md else ''
    for v in VIDEOS:
        row = [ln for ln in p1.splitlines() if v in ln and ln.strip().startswith('|')]
        if not row or 'VERIFIED' not in row[0]:
            r.fail(f'Part 1 coverage table: {v} row missing or not VERIFIED')
    sections = {}
    heads = list(re.finditer(r'^### Video (\d{2})\b.*$', p2, re.M))
    for i, h in enumerate(heads):
        sections[f'video_{h.group(1)}'] = p2[h.end(): heads[i + 1].start() if i + 1 < len(heads) else len(p2)]
    for v in VIDEOS:
        s = sections.get(v)
        if s is None:
            r.fail(f'Part 2: section "### Video {v[-2:]}" missing')
            continue
        for sub in PART2_SUBS:
            if sub.lower() not in s.lower():
                r.fail(f'Part 2 {v}: sub-part "{sub}" missing')
        if len(s.split()) < 150:
            r.fail(f'Part 2 {v}: only {len(s.split())} words — not a full-depth breakdown')
        N = metas[v]['total_frames'] if metas[v] else None
        if N:
            cites = [int(x) for x in re.findall(r'\bf(\d{5})\b', s)]
            cites += [int(x) for a in re.findall(r'\b(\d{4,5})\s*[–-]\s*(\d{4,5})\b', s) for x in a]
            bad = sorted({c for c in cites if c >= N})
            if bad:
                r.fail(f'Part 2 {v}: frame citations beyond N-1={N - 1}: {bad[:10]}')
            if not cites:
                r.fail(f'Part 2 {v}: no exact frame citations (fNNNNN or NNNN–NNNN)')
    for sub in PART3_SUBS:
        if sub.lower() not in p3.lower():
            r.fail(f'Part 3: sub-section "{sub}" missing')
    # 4. anti-shortcut
    for pat in FORBIDDEN:
        for mm in re.finditer(pat, md, re.I):
            r.fail(f'forbidden shortcut phrase "{mm.group(0)}" at char {mm.start()}')
    # 6. JSON
    try:
        data = json.load(open(jp))
    except Exception as e:
        r.fail(f'job_{nn}_data.json invalid JSON: {e}')
        r.show()
        return False
    pv = data.get('per_video', {})
    if sorted(pv) != VIDEOS:
        r.fail(f'per_video keys must be exactly video_01..video_17 (got {sorted(pv)})')
    for v in VIDEOS:
        if not pv.get(v):
            r.fail(f'per_video.{v} empty')
            continue
        N = metas[v]['total_frames'] if metas[v] else None
        if N:
            for p, x in walk_frames(pv[v]):
                if x < 0 or x >= N:
                    r.fail(f'per_video.{v}{p} = {x} outside 0..{N - 1}')
            # 7. coverage
            for p, segs in coverage_lists(pv[v]):
                b = [seg_bounds(s) for s in segs]
                if any(x is None for x in b):
                    continue
                b.sort()
                if b[0][0] != 0 or b[-1][1] != N - 1:
                    r.fail(f'per_video.{v}{p}: coverage {b[0][0]}..{b[-1][1]} != 0..{N - 1}')
                for (a1, e1), (a2, e2) in zip(b, b[1:]):
                    if a2 != e1 + 1:
                        r.fail(f'per_video.{v}{p}: gap/overlap between {e1} and {a2}')
    if not data.get('merged_consensus'):
        r.fail('merged_consensus missing or empty')
    if update_state and r.ok():
        job['status'] = 'COMPLETED'
        job['videos_audited'] = 17
        job['merged_report_saved'] = True
        sa = st['stage_1_analysis']
        sa['completed_count'] = sum(1 for j in sa['jobs'].values() if j['status'] == 'COMPLETED')
        nxt = [k for k in sorted(sa['jobs']) if sa['jobs'][k]['status'] != 'COMPLETED']
        sa['next_job'] = nxt[0] if nxt else None
        json.dump(st, open(ROOT / 'pipeline_state.json', 'w'), indent=2, ensure_ascii=False)
        r.notes.append(f'pipeline_state.json updated: job {nn} COMPLETED (17/17); next_job={sa["next_job"]}')
    r.show()
    return r.ok()


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--job')
    ap.add_argument('--ingestion', action='store_true')
    ap.add_argument('--verify-all', action='store_true')
    ap.add_argument('--update-state', action='store_true')
    a = ap.parse_args()
    ok = True
    if a.ingestion:
        ok &= validate_ingestion(a.update_state)[0]
    if a.job and not a.verify_all:
        ok &= validate_job(a.job, a.update_state)
    if a.verify_all:
        st = load_state()
        for nn in sorted(st['stage_1_analysis']['jobs']):
            ok &= validate_job(nn, False)
        sa = st['stage_1_analysis']
        gate = sa['completed_count'] == 84 and all(j['videos_audited'] == 17 and j['merged_report_saved'] for j in sa['jobs'].values())
        print(f'[{"PASS" if gate else "FAIL"}] STAGE 1 GATE: completed_count={sa["completed_count"]}/84')
        ok &= gate
    if not (a.ingestion or a.job or a.verify_all):
        ap.print_help()
        sys.exit(2)
    sys.exit(0 if ok else 1)


if __name__ == '__main__':
    main()
