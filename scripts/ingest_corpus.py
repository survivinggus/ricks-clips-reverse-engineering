#!/usr/bin/env python3
"""
ingest_corpus.py — Deterministic 17-video extraction for Stage 1 (File 01 §3).

Frame source policy (user directive): frames_raw/ uses the user's own all-frames 1080p
zips (JPEG, BT.601-decoded) wherever they exist. Frames a zip lacks are decoded from
local_media/video_XX.mp4 with the SAME BT.601 matrix so the whole corpus shares one
colour pipeline. Audio always comes from the MP4 (zips carry no audio).

Heavy neural audio (demucs) is forced to CPU: `demucs --device cpu` (4 GB VRAM safe).

Usage
  python scripts/ingest_corpus.py                       # all stages, all 17 videos
  python scripts/ingest_corpus.py --videos 01-05 --stages frames,sheets
  python scripts/ingest_corpus.py frames --video 01 --range 0-120 --hud   # HUD frames on demand
  python scripts/ingest_corpus.py strip  --video 01 --center 687 --radius 3
Stages (in order): meta, frames, sheets, audio, stems, transcript, telemetry, verify
"""
import argparse, io, json, math, os, re, shutil, subprocess, sys, tempfile, time, zipfile, hashlib
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
MEDIA = ROOT / 'local_media'
OUT = ROOT / 'local_extracted'
UPLOADS = Path('/mnt/user-data/uploads')
STAGES = ['meta', 'frames', 'sheets', 'audio', 'stems', 'transcript', 'telemetry', 'verify']
TILE_W, TILE_H = 270, 480           # contact-sheet / strip tile (File 01 §3.4)
COLOR_MATRIX = 'bt601'              # matches the user's zip JPEGs (measured MAD 1.6 vs bt601 decode)
SOURCE_MATRIX = 'bt709'             # what the streams are tagged as

FONT_PATHS = ['/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf',
              '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf']


def font(size):
    for p in FONT_PATHS:
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


def log(msg):
    line = time.strftime('%H:%M:%S ') + msg
    print(line, flush=True)
    OUT.mkdir(exist_ok=True)
    with open(OUT / 'ingest_log.txt', 'a') as f:
        f.write(line + '\n')


def run(cmd, **kw):
    r = subprocess.run(cmd, capture_output=True, text=True, **kw)
    if r.returncode != 0:
        raise RuntimeError(f'command failed ({r.returncode}): {" ".join(map(str, cmd))}\n{r.stderr[-2000:]}')
    return r


def state():
    return json.load(open(ROOT / 'pipeline_state.json'))


def vdir(vid):
    d = OUT / vid
    d.mkdir(parents=True, exist_ok=True)
    return d


def mp4(vid):
    return MEDIA / f'{vid}.mp4'


def meta(vid):
    return json.load(open(vdir(vid) / 'meta.json'))


def tc(frame, fps):
    s = frame / fps
    return f'{int(s // 60):02d}:{s % 60:06.3f}'


def hud_label(vid, frame, fps):
    return f'V{vid[-2:]} | F:{frame:05d} | {tc(frame, fps)}'


def stamp(img, text, scale=1.0):
    """Subtle top-left pill outside the focal zone."""
    img = img.convert('RGB')
    d = ImageDraw.Draw(img, 'RGBA')
    f = font(max(10, int(30 * scale)))
    pad = int(8 * scale)
    x0, y0 = int(14 * scale), int(14 * scale)
    bb = d.textbbox((x0 + pad, y0 + pad // 2), text, font=f)
    d.rounded_rectangle([x0, y0, bb[2] + pad, bb[3] + pad], radius=int(10 * scale), fill=(0, 0, 0, 150))
    d.text((x0 + pad, y0 + pad // 2), text, font=f, fill=(255, 255, 255, 235))
    return img

# ----------------------------------------------------------------------------- meta


def stage_meta(vid, src):
    d = vdir(vid)
    probe = json.loads(run(['ffprobe', '-v', 'quiet', '-print_format', 'json', '-show_format', '-show_streams', str(mp4(vid))]).stdout)
    vs = [s for s in probe['streams'] if s['codec_type'] == 'video'][0]
    aus = [s for s in probe['streams'] if s['codec_type'] == 'audio']
    a = aus[0] if aus else {}
    # exact decoded frame count + per-frame hashes + pts (CFR check) via framemd5
    fm = run(['ffmpeg', '-v', 'error', '-i', str(mp4(vid)), '-map', '0:v:0', '-fps_mode', 'passthrough', '-f', 'framemd5', '-']).stdout
    rows = [ln.split(',') for ln in fm.splitlines() if ln and not ln.startswith('#')]
    pts = [int(r[2]) for r in rows]
    md5 = [r[5].strip() for r in rows]
    tb = [ln for ln in fm.splitlines() if ln.startswith('#tb 0:')]
    tb_s = tb[0].split(':', 1)[1].strip() if tb else '1/30'
    tbn, tbd = map(int, tb_s.split('/'))
    deltas = np.diff(pts) if len(pts) > 1 else np.array([0])
    num, den = map(int, vs['r_frame_rate'].split('/'))
    fps = num / den
    N = len(md5)
    dup_pairs = [i for i in range(1, N) if md5[i] == md5[i - 1]]
    json.dump({'video_id': vid, 'hash_basis': 'ffmpeg framemd5 of decoded video frames (native pix_fmt)',
               'md5': md5, 'pts': pts, 'time_base': tb_s}, open(d / 'frame_hashes.json', 'w'))
    m = {
        'video_id': vid, 'title': src['title'], 'source_file': src['source_mp4'],
        'width': int(vs['width']), 'height': int(vs['height']),
        'sample_aspect_ratio': vs.get('sample_aspect_ratio', 'N/A'), 'display_aspect_ratio': vs.get('display_aspect_ratio', 'N/A'),
        'fps': fps, 'r_frame_rate': vs['r_frame_rate'], 'avg_frame_rate': vs['avg_frame_rate'],
        'frame_rate_mode': 'CFR' if len(set(deltas.tolist())) == 1 else 'VFR',
        'pts_delta_ticks': sorted(set(deltas.tolist())), 'time_base': tb_s,
        'total_frames': N, 'frame_index_range': f'0000..{N - 1:04d}', 'nb_frames_container': int(vs.get('nb_frames', -1)),
        'duration_sec': float(probe['format']['duration']),
        'video_stream_duration_sec': float(vs.get('duration', 'nan')),
        'audio_stream_duration_sec': float(a.get('duration', 'nan')) if a else None,
        'codec': vs['codec_name'], 'codec_profile': vs.get('profile'), 'pix_fmt': vs.get('pix_fmt'),
        'color_range': vs.get('color_range'), 'color_space': vs.get('color_space'),
        'color_primaries': vs.get('color_primaries'), 'color_transfer': vs.get('color_transfer'),
        'video_bitrate_bps': int(vs['bit_rate']) if vs.get('bit_rate') else None,
        'format_bitrate_bps': int(probe['format'].get('bit_rate', 0)),
        'container': probe['format'].get('format_name'), 'file_size_bytes': int(probe['format'].get('size', 0)),
        'audio_codec': a.get('codec_name'), 'audio_sr': int(a['sample_rate']) if a else None,
        'audio_channels': a.get('channels'), 'audio_channel_layout': a.get('channel_layout'),
        'audio_bitrate_bps': int(a['bit_rate']) if a.get('bit_rate') else None,
        'duplicate_consecutive_frames': dup_pairs,
        'frames_policy': None,    # filled by frames stage
        'ffprobe': probe,
    }
    json.dump(m, open(d / 'meta.json', 'w'), indent=2)
    log(f'{vid} meta: {m["width"]}x{m["height"]} {m["r_frame_rate"]} {m["frame_rate_mode"]} N={N} {m["codec"]} dups={len(dup_pairs)}')

# ----------------------------------------------------------------------------- frames


def zip_index(zp):
    z = zipfile.ZipFile(zp)
    idx = {}
    for n in z.namelist():
        mm = re.search(r'_f(\d{5})\.jpg$', n)
        if mm:
            idx[int(mm.group(1)) - 1] = n          # user zips are 1-based; spec is 0-based
    return z, idx


def decode_range_png(vid, a, b, outdir, matrix=COLOR_MATRIX):
    outdir.mkdir(parents=True, exist_ok=True)
    vf = f"select='between(n\\,{a}\\,{b})',scale=in_color_matrix={matrix}:in_range=tv,format=rgb24"
    run(['ffmpeg', '-v', 'error', '-y', '-i', str(mp4(vid)), '-map', '0:v:0', '-vf', vf, '-fps_mode', 'passthrough',
         '-start_number', str(a), str(outdir / 'f%05d.png')])


def stage_frames(vid, src):
    d = vdir(vid)
    m = meta(vid)
    N = m['total_frames']
    fr = d / 'frames_raw'
    fr.mkdir(exist_ok=True)
    zp = UPLOADS / src['user_frame_zip'] if src.get('user_frame_zip') else None
    have = set()
    if zp and zp.exists():
        z, idx = zip_index(zp)
        for i, name in sorted(idx.items()):
            if i >= N:
                raise RuntimeError(f'{vid}: zip frame {i} beyond N={N}')
            dst = fr / f'f{i:05d}.jpg'
            if not dst.exists() or dst.stat().st_size != z.getinfo(name).file_size:
                with z.open(name) as s, open(dst, 'wb') as o:
                    shutil.copyfileobj(s, o)
            have.add(i)
    missing = [i for i in range(N) if i not in have]
    ranges = []
    for i in missing:
        if ranges and i == ranges[-1][1] + 1:
            ranges[-1][1] = i
        else:
            ranges.append([i, i])
    for a, b in ranges:
        decode_range_png(vid, a, b, fr)
    # alignment / colour-pipeline check of zip frames against MP4 decode
    checks = []
    if have:
        sample = sorted(set([min(have), max(have), sorted(have)[len(have) // 2]]))
        for t in sample:
            with tempfile.TemporaryDirectory() as td:
                lo, hi = max(0, t - 1), min(N - 1, t + 1)
                decode_range_png(vid, lo, hi, Path(td))
                j = np.asarray(Image.open(fr / f'f{t:05d}.jpg').convert('RGB')).astype(np.float32)
                r = {}
                for k in range(lo, hi + 1):
                    dd = np.asarray(Image.open(Path(td) / f'f{k:05d}.png').convert('RGB')).astype(np.float32)
                    r[k - t] = round(float(np.abs(j - dd).mean()), 3)
                checks.append({'frame': t, 'mad_by_offset': r, 'aligned': min(r, key=r.get) == 0})
    files = sorted(fr.iterdir())
    got = sorted(int(p.stem[1:]) for p in files)
    policy = {
        'frames_raw_dir': 'frames_raw/',
        'sources': [{'frames': [min(have), max(have)], 'origin': 'user_zip_jpeg_1080p', 'zip': src.get('user_frame_zip'), 'ext': 'jpg'}] if have else [],
        'color_pipeline': f'{COLOR_MATRIX} matrix, tv range -> RGB (stream tagged {SOURCE_MATRIX}); identical to the user zips',
        'resolution': '1080x1920 native (no downscaling)',
        'zip_alignment_checks': checks,
        'hud_frames': 'on demand: python scripts/ingest_corpus.py frames --video NN --range A-B --hud',
    }
    for a, b in ranges:
        policy['sources'].append({'frames': [a, b], 'origin': 'mp4_decode', 'ext': 'png'})
    m['frames_policy'] = policy
    m['frames_raw_count'] = len(got)
    m['frames_raw_contiguous'] = got == list(range(N))
    json.dump(m, open(d / 'meta.json', 'w'), indent=2)
    log(f'{vid} frames: {len(got)}/{N} contiguous={got == list(range(N))} zip={len(have)} decoded={len(missing)} align={[c["aligned"] for c in checks]}')
    if got != list(range(N)):
        raise RuntimeError(f'{vid}: frames_raw not contiguous 0..N-1')


def frame_path(vid, i):
    base = OUT / vid / 'frames_raw' / f'f{i:05d}'
    for ext in ('.jpg', '.png'):
        if (base.with_suffix(ext)).exists():
            return base.with_suffix(ext)
    raise FileNotFoundError(base)


def load_tile(vid, i):
    p = frame_path(vid, i)
    im = Image.open(p)
    if p.suffix == '.jpg':
        im.draft('RGB', (TILE_W, TILE_H))       # DCT-domain 1/4 decode = exactly 270x480
    im = im.convert('RGB')
    if im.size != (TILE_W, TILE_H):
        im = im.resize((TILE_W, TILE_H), Image.LANCZOS)
    return im

# ----------------------------------------------------------------------------- sheets + cut candidates + micro-strips


def stage_sheets(vid, src):
    d = vdir(vid)
    m = meta(vid)
    N, fps = m['total_frames'], m['fps']
    tiles = np.zeros((N, TILE_H, TILE_W, 3), np.uint8)
    for i in range(N):
        tiles[i] = np.asarray(load_tile(vid, i))
    # ---- contact sheets: 5x5, every frame, labelled
    cs = d / 'contact_sheets'
    cs.mkdir(exist_ok=True)
    f = font(15)
    nsheets = math.ceil(N / 25)
    for s in range(nsheets):
        sheet = Image.new('RGB', (TILE_W * 5, TILE_H * 5), (12, 12, 12))
        dr = ImageDraw.Draw(sheet, 'RGBA')
        for k in range(25):
            i = s * 25 + k
            if i >= N:
                break
            x, y = (k % 5) * TILE_W, (k // 5) * TILE_H
            sheet.paste(Image.fromarray(tiles[i]), (x, y))
            lab = hud_label(vid, i, fps)
            bb = dr.textbbox((x + 6, y + 4), lab, font=f)
            dr.rectangle([x + 3, y + 2, bb[2] + 4, bb[3] + 3], fill=(0, 0, 0, 160))
            dr.text((x + 6, y + 4), lab, font=f, fill=(255, 255, 255, 240))
            dr.rectangle([x, y, x + TILE_W - 1, y + TILE_H - 1], outline=(0, 0, 0, 255))
        sheet.save(cs / f'sheet_{s + 1:03d}.png', compress_level=6)
    # ---- cut candidates: HSV-histogram delta + PySceneDetect detectors on the same frames
    small = tiles[:, ::4, ::4].astype(np.float32)          # 120x68
    hsv = np.stack([np.asarray(Image.fromarray(t).convert('HSV')) for t in tiles[:, ::4, ::4]]).astype(np.int32)
    H = np.zeros((N, 16 * 4 * 4), np.float32)
    for i in range(N):
        h = (hsv[i, ..., 0] // 16) * 16 + (hsv[i, ..., 1] // 64) * 4 + (hsv[i, ..., 2] // 64)
        H[i] = np.bincount(h.ravel(), minlength=256) / h.size
    dh = np.r_[0, 0.5 * np.abs(np.diff(H, axis=0)).sum(1)]
    dp = np.r_[0, np.abs(np.diff(small, axis=0)).mean((1, 2, 3)) / 255]
    W = 6
    win = np.zeros(N)
    for t in range(1, N):
        win[t] = 0.5 * np.abs(H[max(0, t - W):t].mean(0) - H[t:min(N, t + W)].mean(0)).sum()
    loc = np.array([np.median(dh[max(1, t - 45):t + 46]) for t in range(N)])
    locw = np.array([np.median(win[max(1, t - 45):t + 46]) for t in range(N)])
    cands = {}
    for t in range(1, N):
        if dh[t] >= max(0.20, 6 * loc[t]) and dh[t] == dh[max(1, t - 3):t + 4].max():
            cands.setdefault(t, set()).add('hist_delta_spike')
        if win[t] >= max(0.18, 3 * locw[t]) and win[t] == win[max(1, t - W):t + W + 1].max():
            cands.setdefault(t, set()).add('hist_window_shift')
    psd = {}
    try:
        from scenedetect.detectors import ContentDetector, AdaptiveDetector
        from scenedetect import FrameTimecode
        fnum = lambda c: int(getattr(c, 'frame_num', c))
        for name, det in [('pyscenedetect_content', ContentDetector(threshold=27.0, min_scene_len=4)),
                          ('pyscenedetect_adaptive', AdaptiveDetector(min_scene_len=4))]:
            cuts = []
            for i in range(N):
                cuts += [fnum(c) for c in det.process_frame(FrameTimecode(i, fps=fps), np.ascontiguousarray(tiles[i, :, :, ::-1]))]
            cuts += [fnum(c) for c in det.post_process(FrameTimecode(N - 1, fps=fps))]
            psd[name] = sorted(set(cuts))
            for c in cuts:
                if 0 < c < N:
                    cands.setdefault(c, set()).add(name)
    except Exception as e:
        psd['error'] = repr(e)
    cand_list = [{'frame': t, 'methods': sorted(v), 'hist_delta': round(float(dh[t]), 4), 'pix_delta': round(float(dp[t]), 4),
                  'window_shift': round(float(win[t]), 4), 'tc': tc(t, fps)} for t, v in sorted(cands.items())]
    json.dump({'video_id': vid, 'note': 'Candidates only (first frame of the new side of a boundary). Classification is Job 02.',
               'per_frame_hist_delta': [round(float(x), 4) for x in dh], 'per_frame_pix_delta': [round(float(x), 4) for x in dp],
               'per_frame_window_shift': [round(float(x), 4) for x in win], 'pyscenedetect': psd, 'candidates': cand_list},
              open(d / 'cut_candidates.json', 'w'))
    # ---- micro-strips: 1-frame strips c-3..c+3 around every candidate
    ms = d / 'micro_strips'
    ms.mkdir(exist_ok=True)
    for c in cand_list:
        make_strip(vid, c['frame'], 3, tiles=tiles, fps=fps, N=N, out=ms / f'cut_{c["frame"]:05d}.png')
    m['contact_sheets'] = nsheets
    m['cut_candidates'] = len(cand_list)
    json.dump(m, open(d / 'meta.json', 'w'), indent=2)
    log(f'{vid} sheets: {nsheets} sheets, {len(cand_list)} cut candidates -> {len(cand_list)} micro-strips')


def make_strip(vid, center, radius, tiles=None, fps=None, N=None, out=None):
    if fps is None:
        mm = meta(vid)
        fps, N = mm['fps'], mm['total_frames']
    frames = [i for i in range(center - radius, center + radius + 1) if 0 <= i < N]
    strip = Image.new('RGB', (TILE_W * len(frames) + 4 * (len(frames) + 1), TILE_H + 8), (20, 20, 20))
    dr = ImageDraw.Draw(strip, 'RGBA')
    f = font(15)
    for k, i in enumerate(frames):
        im = Image.fromarray(tiles[i]) if tiles is not None else load_tile(vid, i)
        x = 4 + k * (TILE_W + 4)
        strip.paste(im, (x, 4))
        lab = hud_label(vid, i, fps)
        bb = dr.textbbox((x + 6, 8), lab, font=f)
        dr.rectangle([x + 3, 6, bb[2] + 4, bb[3] + 3], fill=(0, 0, 0, 160))
        dr.text((x + 6, 8), lab, font=f, fill=(255, 255, 255, 240))
        if i == center:
            dr.rectangle([x - 3, 1, x + TILE_W + 2, TILE_H + 6], outline=(255, 40, 40, 255), width=3)
    out = out or (OUT / vid / 'micro_strips' / f'strip_{center:05d}_r{radius}.png')
    out.parent.mkdir(parents=True, exist_ok=True)
    strip.save(out, compress_level=6)
    return out

# ----------------------------------------------------------------------------- audio


def stage_audio(vid, src):
    d = vdir(vid) / 'audio_stems'
    d.mkdir(exist_ok=True)
    run(['ffmpeg', '-v', 'error', '-y', '-i', str(mp4(vid)), '-vn', '-af', 'aresample=resampler=soxr:precision=28',
         '-acodec', 'pcm_s24le', '-ar', '48000', '-ac', '2', str(d / 'mix.wav')])
    log(f'{vid} audio: mix.wav 48kHz/24-bit stereo')


def stage_stems(vid, src):
    d = vdir(vid) / 'audio_stems'
    with tempfile.TemporaryDirectory() as td:
        run([sys.executable, '-m', 'demucs', '--device', 'cpu', '-n', 'htdemucs', '--int24', '-o', td, str(d / 'mix.wav')])
        sd = Path(td) / 'htdemucs' / 'mix'
        for s in ['vocals', 'drums', 'bass', 'other']:
            run(['ffmpeg', '-v', 'error', '-y', '-i', str(sd / f'{s}.wav'), '-af', 'aresample=resampler=soxr:precision=28',
                 '-acodec', 'pcm_s24le', '-ar', '48000', str(d / f'{s}.wav')])
    import soundfile as sf
    parts = [sf.read(d / f'{s}.wav', always_2d=True)[0] for s in ['drums', 'bass', 'other']]
    n = min(len(p) for p in parts)
    music = sum(p[:n] for p in parts)
    sf.write(d / 'music.wav', np.clip(music, -1, 1), 48000, subtype='PCM_24')
    mix = sf.read(d / 'mix.wav', always_2d=True)[0]
    voc = sf.read(d / 'vocals.wav', always_2d=True)[0]
    n = min(len(mix), len(voc), len(music))
    resid = mix[:n] - voc[:n] - music[:n]
    snr = 10 * np.log10((mix[:n] ** 2).sum() / max((resid ** 2).sum(), 1e-12))
    qc = {'stems': ['vocals', 'drums', 'bass', 'other', 'music(=drums+bass+other)'], 'model': 'htdemucs', 'device': 'cpu',
          'reconstruction_snr_db': round(float(snr), 2), 'music_clipped_samples': int((np.abs(music) > 1).sum())}
    json.dump(qc, open(d / 'stems_qc.json', 'w'), indent=2)
    log(f'{vid} stems: demucs --device cpu htdemucs ok, reconstruction SNR {snr:.1f} dB')

# ----------------------------------------------------------------------------- transcript


_WHISPER = {}


def stage_transcript(vid, src, model_name='medium.en'):
    from faster_whisper import WhisperModel
    m = meta(vid)
    fps, N = m['fps'], m['total_frames']
    if model_name not in _WHISPER:
        _WHISPER[model_name] = WhisperModel(model_name, device='cpu', compute_type='int8')
    wm = _WHISPER[model_name]
    audio = vdir(vid) / 'audio_stems' / 'vocals.wav'
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', str(audio), '-ac', '1', '-ar', '16000', '-f', 'f32le', '-'], capture_output=True).stdout
    pcm = np.frombuffer(raw, np.float32).copy()
    segs, info = wm.transcribe(pcm, language='en', beam_size=5, word_timestamps=True, vad_filter=False)
    words, segments = [], []
    fr = lambda s: int(min(N - 1, max(0, round(s * fps))))
    for s in segs:
        segments.append({'id': s.id, 'start_sec': round(s.start, 3), 'end_sec': round(s.end, 3),
                         'start_frame': fr(s.start), 'end_frame': fr(s.end), 'text': s.text.strip(),
                         'avg_logprob': round(s.avg_logprob, 3), 'no_speech_prob': round(s.no_speech_prob, 3)})
        for w in (s.words or []):
            words.append({'i': len(words), 'word': w.word.strip(), 'start_sec': round(w.start, 3), 'end_sec': round(w.end, 3),
                          'start_frame': fr(w.start), 'end_frame': fr(w.end), 'probability': round(w.probability, 3), 'segment': s.id})
    out = {'video_id': vid, 'engine': f'faster-whisper {model_name} (cpu int8)', 'source_audio': 'audio_stems/vocals.wav',
           'frame_mapping': 'frame = round(sec * fps), clamped to 0..N-1', 'fps': fps, 'language': info.language,
           'duration_sec': info.duration, 'word_count': len(words), 'text': ' '.join(w['word'] for w in words),
           'segments': segments, 'words': words}
    tp = vdir(vid) / 'telemetry_plots'
    tp.mkdir(exist_ok=True)
    json.dump(out, open(tp / 'transcript.json', 'w'), indent=1)
    log(f'{vid} transcript: {len(words)} words, {len(segments)} segments')

# ----------------------------------------------------------------------------- telemetry


def ebur128(path):
    r = subprocess.run(['ffmpeg', '-nostats', '-i', str(path), '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True)
    txt = r.stderr.split('Summary:')[-1]
    g = lambda pat: float(re.search(pat, txt, re.S).group(1)) if re.search(pat, txt, re.S) else None
    return {'integrated_lufs': g(r'I:\s+(-?[\d.]+) LUFS'), 'lra_lu': g(r'LRA:\s+(-?[\d.]+) LU'),
            'true_peak_dbtp': g(r'True peak:.*?Peak:\s+(-?[\d.]+|-inf) dBFS')}


def kweighted_power(x, sr):
    import pyloudnorm as pyln
    meter = pyln.Meter(sr)
    y = x.copy()
    for flt in meter._filters.values():
        y = flt.apply_filter(y)
    return (y ** 2).sum(1)      # stereo channel weights G=1.0 for L/R


def lufs_curve(x, sr, fps, N, win_sec):
    p = kweighted_power(x, sr)
    cs = np.r_[0, np.cumsum(p)]
    half = int(win_sec * sr / 2)
    out = []
    for i in range(N):
        c = int(round(i / fps * sr))
        a, b = max(0, c - half), min(len(p), c + half)
        ms = (cs[b] - cs[a]) / max(1, b - a)
        out.append(round(-0.691 + 10 * math.log10(ms), 2) if ms > 0 else None)
    return out


def stage_telemetry(vid, src):
    import soundfile as sf
    import librosa
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    m = meta(vid)
    fps, N = m['fps'], m['total_frames']
    ad = vdir(vid) / 'audio_stems'
    tp = vdir(vid) / 'telemetry_plots'
    tp.mkdir(exist_ok=True)
    names = ['mix', 'vocals', 'music', 'drums', 'bass', 'other']
    sig = {n: sf.read(ad / f'{n}.wav', always_2d=True)[0] for n in names}
    sr = 48000
    lufs = {'video_id': vid, 'fps': fps, 'frame_mapping': 'value i = window centred on frame i (t = i/fps)',
            'summary_ffmpeg_ebur128': {}, 'momentary_400ms_per_frame': {}, 'short_term_3s_per_frame': {}}
    for n in ['mix', 'vocals', 'music']:
        lufs['summary_ffmpeg_ebur128'][n] = ebur128(ad / f'{n}.wav')
        lufs['momentary_400ms_per_frame'][n] = lufs_curve(sig[n], sr, fps, N, 0.4)
        lufs['short_term_3s_per_frame'][n] = lufs_curve(sig[n], sr, fps, N, 3.0)
    json.dump(lufs, open(tp / 'lufs.json', 'w'))
    env = {'video_id': vid, 'unit': 'RMS dBFS per frame window (1/fps), mono-summed', 'tracks': {}}
    spf = sr / fps
    for n in names:
        mono = sig[n].mean(1)
        vals = []
        for i in range(N):
            a, b = int(i * spf), int((i + 1) * spf)
            seg = mono[a:b]
            r = math.sqrt(float((seg ** 2).mean())) if len(seg) else 0
            vals.append(round(20 * math.log10(r), 2) if r > 0 else -120.0)
        env['tracks'][n] = vals
    json.dump(env, open(tp / 'envelope.json', 'w'))
    # beats / onsets
    y_music, srl = librosa.load(str(ad / 'music.wav'), sr=22050, mono=True)
    tempo, beats = librosa.beat.beat_track(y=y_music, sr=srl, units='time')
    y_mix, _ = librosa.load(str(ad / 'mix.wav'), sr=22050, mono=True)
    y_dr, _ = librosa.load(str(ad / 'drums.wav'), sr=22050, mono=True)
    on_mix = librosa.onset.onset_detect(y=y_mix, sr=srl, units='time')
    on_dr = librosa.onset.onset_detect(y=y_dr, sr=srl, units='time')
    fr = lambda s: int(min(N - 1, max(0, round(float(s) * fps))))
    json.dump({'video_id': vid, 'source': 'audio_stems/music.wav (beats), mix/drums (onsets)', 'engine': 'librosa',
               'tempo_bpm': round(float(np.atleast_1d(tempo)[0]), 2),
               'beats': [{'sec': round(float(b), 3), 'frame': fr(b)} for b in beats],
               'onsets_mix': [{'sec': round(float(b), 3), 'frame': fr(b)} for b in on_mix],
               'onsets_drums': [{'sec': round(float(b), 3), 'frame': fr(b)} for b in on_dr]}, open(tp / 'beats.json', 'w'))
    # waveform (frame-aligned envelope per stem)
    x = np.arange(N)
    fig, axs = plt.subplots(len(names), 1, figsize=(24, 2.0 * len(names)), sharex=True)
    for ax, n in zip(axs, names):
        ax.fill_between(x, -120, env['tracks'][n], step='mid', color='#3a7bd5')
        ax.set_ylim(-70, 0)
        ax.set_ylabel(n, rotation=0, ha='right')
        ax.grid(alpha=.3)
    axs[-1].set_xlabel(f'frame (0..{N - 1}) @ {fps:g} fps')
    axs[-1].set_xticks(np.arange(0, N, 60))
    fig.suptitle(f'{vid} frame-aligned RMS envelope (dBFS)')
    fig.tight_layout()
    fig.savefig(tp / 'waveform.png', dpi=80)
    plt.close(fig)
    # mel spectrograms (mix + vocals), x in frames
    fig, axs = plt.subplots(2, 1, figsize=(24, 8), sharex=True)
    for ax, n in zip(axs, ['mix', 'vocals']):
        y, _ = librosa.load(str(ad / f'{n}.wav'), sr=22050, mono=True)
        hop = int(round(22050 / fps))
        S = librosa.power_to_db(librosa.feature.melspectrogram(y=y, sr=22050, hop_length=hop, n_mels=128), ref=np.max)
        ax.imshow(S, origin='lower', aspect='auto', extent=[0, S.shape[1], 0, 128], cmap='magma')
        ax.set_ylabel(f'{n} mel bin')
    axs[-1].set_xlabel(f'frame @ {fps:g} fps (hop = 1 frame)')
    axs[-1].set_xticks(np.arange(0, N, 60))
    fig.tight_layout()
    fig.savefig(tp / 'spectrogram.png', dpi=80)
    plt.close(fig)
    log(f'{vid} telemetry: LUFS I(mix)={lufs["summary_ffmpeg_ebur128"]["mix"]["integrated_lufs"]} tempo={np.atleast_1d(tempo)[0]:.1f}')

# ----------------------------------------------------------------------------- verify


def stage_verify(vid, src):
    d = vdir(vid)
    m = meta(vid)
    N = m['total_frames']
    chk = {}
    hashes = json.load(open(d / 'frame_hashes.json'))
    chk['decoded_frames_equal_container_nb_frames'] = len(hashes['md5']) == m['nb_frames_container'] == N
    chk['frame_rate_constant'] = m['frame_rate_mode'] == 'CFR'
    got = sorted(int(p.stem[1:]) for p in (d / 'frames_raw').iterdir())
    chk['frames_raw_contiguous_0_to_N-1'] = got == list(range(N))
    chk['frames_raw_native_1080x1920'] = all(Image.open(frame_path(vid, i)).size == (m['width'], m['height']) for i in sorted({0, N // 2, N - 1}))
    chk['zip_alignment_offset0'] = all(c['aligned'] for c in m['frames_policy']['zip_alignment_checks'])
    chk['contact_sheets_cover_all_frames'] = len(list((d / 'contact_sheets').glob('sheet_*.png'))) == math.ceil(N / 25)
    cc = json.load(open(d / 'cut_candidates.json'))
    chk['micro_strip_per_candidate'] = len(list((d / 'micro_strips').glob('cut_*.png'))) == len(cc['candidates'])
    ad = d / 'audio_stems'
    import soundfile as sf
    info = sf.info(ad / 'mix.wav')
    chk['mix_48k_24bit'] = info.samplerate == 48000 and info.subtype == 'PCM_24'
    chk['stems_present'] = all((ad / f'{s}.wav').exists() for s in ['vocals', 'drums', 'bass', 'other', 'music'])
    chk['audio_video_duration_parity_ms'] = round(abs(info.duration - N / m['fps']) * 1000, 1)
    tp = d / 'telemetry_plots'
    chk['telemetry_present'] = all((tp / f).exists() for f in ['transcript.json', 'lufs.json', 'beats.json', 'envelope.json', 'waveform.png', 'spectrogram.png'])
    tr = json.load(open(tp / 'transcript.json'))
    chk['transcript_words'] = tr['word_count']
    ok = all(v for k, v in chk.items() if isinstance(v, bool)) and chk['audio_video_duration_parity_ms'] < 100 and tr['word_count'] > 0
    rep = {'video_id': vid, 'status': 'VERIFIED' if ok else 'FAILED', 'total_frames': N, 'fps': m['fps'],
           'duration_sec': m['duration_sec'], 'dropped_frames': N - len(got), 'checks': chk}
    json.dump(rep, open(d / 'ingest_report.json', 'w'), indent=2)
    log(f'{vid} verify: {rep["status"]} {chk}')
    return rep


FUNCS = {'meta': stage_meta, 'frames': stage_frames, 'sheets': stage_sheets, 'audio': stage_audio, 'stems': stage_stems,
         'transcript': stage_transcript, 'telemetry': stage_telemetry, 'verify': stage_verify}


def parse_videos(spec):
    out = []
    for part in spec.split(','):
        if '-' in part:
            a, b = part.split('-')
            out += range(int(a), int(b) + 1)
        else:
            out.append(int(part))
    return [f'video_{i:02d}' for i in out]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest='cmd')
    ap.add_argument('--videos', default='01-17')
    ap.add_argument('--stages', default='all')
    f = sub.add_parser('frames', help='materialise frames_raw/frames_hud PNG for a range')
    f.add_argument('--video', required=True)
    f.add_argument('--range', required=True)
    f.add_argument('--hud', action='store_true')
    s = sub.add_parser('strip', help='on-demand 1-frame micro-strip')
    s.add_argument('--video', required=True)
    s.add_argument('--center', type=int, required=True)
    s.add_argument('--radius', type=int, default=3)
    a = ap.parse_args()
    if a.cmd == 'frames':
        vid = f'video_{int(a.video):02d}'
        lo, hi = map(int, a.range.split('-'))
        m = meta(vid)
        outd = OUT / vid / 'frames_hud'
        outd.mkdir(exist_ok=True)
        for i in range(lo, min(hi, m['total_frames'] - 1) + 1):
            img = Image.open(frame_path(vid, i))
            if a.hud:
                stamp(img, hud_label(vid, i, m['fps'])).save(outd / f'f{i:05d}.png', compress_level=6)
        print(f'{vid}: frames {lo}-{hi} ready (raw in frames_raw/, hud in frames_hud/ = {a.hud})')
        return
    if a.cmd == 'strip':
        vid = f'video_{int(a.video):02d}'
        print(make_strip(vid, a.center, a.radius))
        return
    st = state()
    stages = STAGES if a.stages == 'all' else a.stages.split(',')
    for vid in parse_videos(a.videos):
        src = st['video_sources'][vid]
        for stage in stages:
            t0 = time.time()
            FUNCS[stage](vid, src)
            log(f'{vid} {stage} done in {time.time() - t0:.0f}s')


if __name__ == '__main__':
    main()
