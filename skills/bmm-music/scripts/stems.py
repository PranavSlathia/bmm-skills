"""Separate a local 48 kHz stereo guide into four time-aligned private stems."""
import argparse
import hashlib
import json
import math
import os
from pathlib import Path
import tempfile

import numpy as np
from scipy.signal import resample_poly
import soundfile as sf

LAB = Path(os.environ.get('BMM_LAB', Path.home()/'Library/Application Support/Build Me Maybe/Production'))
MODEL = LAB/'models/hdemucs_high_trained.pt'
DIGEST = 'a004b2790d73ffeaa535db458a1a79b539dfdbafbccc31f275d07e632ebd7816'
CHANNELS = ['drums', 'bass', 'other', 'vocals']
RATE = 48000
MODEL_RATE = 44100


def load_model(path):
    if not path.is_file():
        raise SystemExit('Missing Hybrid Demucs weights. See the studio music setup for ' + str(path))
    with path.open('rb') as f:
        if hashlib.file_digest(f, 'sha256').hexdigest() != DIGEST:
            raise SystemExit('Wrong Hybrid Demucs checkpoint. Verify the studio model download.')
        try:
            import torch
            from torchaudio.models import hdemucs_high
        except (ImportError, OSError) as error:
            raise SystemExit('Install matching studio torch and torchaudio builds.') from error
        torch.set_num_threads(min(3, os.cpu_count() or 1))
        f.seek(0)
        model = hdemucs_high(sources=CHANNELS)
        model.load_state_dict(torch.load(f, map_location='cpu', weights_only=True))
    return model.eval()


def separate(x, model):
    """Overlap 8-second windows at half-hop and trim the final padding after resampling."""
    import torch
    audio = torch.from_numpy(resample_poly(x, 147, 160, axis=0).T.copy())
    mean, scale = audio.mean(), audio.mean(0).std()
    if scale < 1e-7:
        scale = audio.std()
    if scale < 1e-7:
        raise SystemExit('No varying audio in this range.')
    hop = MODEL_RATE * 4
    length = audio.shape[-1]
    padded = max(2, math.ceil(length / hop)) * hop
    z = torch.nn.functional.pad((audio - mean) / scale, (0, padded - length))
    result = torch.zeros(len(CHANNELS), 2, padded)
    window = torch.hann_window(2 * hop)
    with torch.inference_mode():
        for start in range(0, padded - hop, hop):
            segment = slice(start, start + 2 * hop)
            weights = window.clone()
            if start == 0:
                weights[:hop] = 1
            if segment.stop == padded:
                weights[hop:] = 1
            result[:, :, segment] += model(z[None, :, segment])[0] * weights
    result *= scale
    result += mean / len(CHANNELS)
    for name, stem in zip(CHANNELS, result):
        yield name, resample_poly(stem[:, :length].numpy().T, 160, 147, axis=0)[:len(x)]


def main():
    os.umask(0o077)
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('guide', type=Path)
    ap.add_argument('dest', type=Path)
    ap.add_argument('--start', type=float, default=0, help='Seconds into the local file')
    ap.add_argument('--end', type=float, help='Exclusive end in the local file')
    ap.add_argument('--model', type=Path, default=MODEL)
    ap.add_argument('--basis', help='Source and usage note if there is no guide sidecar')
    a = ap.parse_args()
    if a.dest.exists():
        ap.error('Use a fresh private folder.')
    guide = a.guide.resolve(strict=True)
    meta = guide.with_name('source.json')
    info = json.loads(meta.read_text()) if guide.name == 'guide.wav' and meta.is_file() else {}
    basis = a.basis or info.get('basis', '')
    if not basis.strip():
        ap.error('Use --basis to record the source and usage restrictions.')
    origin = float(info.get('origin', 0))
    with sf.SoundFile(guide) as f:
        if f.samplerate != RATE or f.channels != 2:
            ap.error('Prepare a stereo 48 kHz guide with clip.py first.')
        end = a.end if a.end is not None else f.frames / RATE
        if not (0 <= a.start < end <= f.frames / RATE and math.isfinite(origin) and origin >= 0):
            ap.error('Check the file-relative range and origin.')
        first, last = round(a.start * RATE), round(end * RATE)
        if not RATE // 10 <= last - first <= RATE * 300:
            ap.error('Choose a 0.1–300 second excerpt.')
        f.seek(first)
        audio = f.read(last - first, dtype='float32')
    if not np.isfinite(audio).all() or len(audio) != last - first:
        ap.error('Invalid or truncated input audio.')
    model = load_model(a.model)
    card = dict(source=info.get('source', guide.name), basis=basis, origin=origin + first / RATE,
                end=origin + last / RATE, frames=len(audio), sample_rate=RATE,
                model='HDEMUCS_HIGH_MUSDB_PLUS', stems=CHANNELS, private=True)
    a.dest.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=a.dest.parent) as folder:
        tmp = Path(folder)/'stems'
        tmp.mkdir()
        for name, stem in separate(audio, model):
            if stem.shape != audio.shape or not np.isfinite(stem).all():
                ap.error('Separation did not preserve the requested audio range.')
            sf.write(tmp/(name + '.wav'), stem, RATE, subtype='FLOAT')
        (tmp/'stems.json').write_text(json.dumps(card, indent=2) + '\n')
        tmp.rename(a.dest)
    print(a.dest/'stems.json')


if __name__ == '__main__':
    main()
