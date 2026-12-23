"""Render a private, frame-cued stereo mix for the Build Me Maybe listening room."""
import argparse
import json
import math
import os
from pathlib import Path
import tempfile

import numpy as np
import pyloudnorm as pyln
import soundfile as sf

RATE = 48000
SAMPLES = RATE // 30


def check(ok, reason):
    if not ok:
        raise ValueError(reason)


def read(path, start=0, stop=None):
    with sf.SoundFile(path) as f:
        check(f.samplerate == RATE and f.channels == 2, f'Use 48 kHz stereo for {path.name}')
        stop = f.frames if stop is None else stop
        check(0 <= start < stop <= f.frames and stop - start <= RATE * 300, f'Check range of {path.name}')
        f.seek(start)
        data = f.read(stop - start, dtype='float32')
    check(len(data) == stop - start and np.isfinite(data).all(), f'Bad samples in {path.name}')
    return data


def source_info(path):
    for sidecar in ('stems.json', 'source.json'):
        f = path.with_name(sidecar)
        if f.is_file():
            info = json.loads(f.read_text())
            if ((sidecar == 'stems.json' and path.stem in info['stems']) or
                    (sidecar == 'source.json' and path.name == 'guide.wav')):
                return info
    return {}


def process(audio, speed, vocal, delay, reverb, tail):
    """Use isolated wet returns. The dry vocal stays present through the effects."""
    import pedalboard as pb
    dry = np.ascontiguousarray(audio.T)
    if speed != 1:
        dry = pb.time_stretch(dry, RATE, stretch_factor=speed, pitch_shift_in_semitones=0,
                              high_quality=True, transient_mode='smooth' if vocal else 'crisp',
                              preserve_formants=vocal)
    dry = np.pad(dry, ((0, 0), (0, tail)))
    wet = np.zeros_like(dry)
    if delay:
        seconds, level = delay
        check(0 < seconds <= 5 and 0 <= level <= 1, 'Check delay seconds and return level')
        echo = pb.Delay(delay_seconds=seconds, feedback=0.2, mix=1)
        wet += level * echo(dry, RATE)
    if reverb:
        check(0 <= reverb <= 1, 'Check reverb return level')
        room = pb.Reverb(room_size=0.6, damping=0.55, dry_level=0, wet_level=1)
        wet += reverb * room(dry, RATE)
    return dry.T, wet.T


def ramp(x, count, onset=False):
    if count:
        curve = np.sin(np.linspace(0, np.pi / 2, count)) ** 2
        if onset:
            x[:count] *= curve[:, None]
        else:
            x[-count:] *= curve[::-1, None]


def place(bus, root, layer):
    check(isinstance(layer, dict), 'Each layer must be a JSON object')
    allowed = {'file', 'in', 'out', 'frame', 'anchor', 'tempo', 'db', 'fade',
               'vocal', 'delay', 'reverb', 'tail', 'event'}
    check(not layer.keys() - allowed, f'Unknown layer fields {layer.keys() - allowed}')
    file = (root / layer['file']).resolve(strict=True)
    start, stop = (round(layer[key] * RATE) for key in ('in', 'out'))
    cue = round(layer.get('anchor', layer['in']) * RATE)
    frame = layer['frame']
    check(type(frame) is int and 0 <= frame * SAMPLES < len(bus) and start <= cue < stop,
          f'Cue must be inside the excerpt and before the signature for {file.name}')
    old, new = layer.get('tempo', (1, 1))
    check(0 < old and 0 < new and 0.25 <= new / old <= 4, 'Check original and target tempo')
    speed = new / old
    pos = frame * SAMPLES - round((cue - start) / speed)
    tail = round(layer.get('tail', 0) * RATE)
    check(0 <= tail <= 10 * RATE and 0 <= pos and
          pos + round((stop - start) / speed) + tail <= len(bus),
          f'Fit {file.name}, including its tail, within the music bed')
    db = layer.get('db', 0)
    check(-100 <= db <= 24, 'Check layer gain in dB')
    audio = read(file, start, stop)
    rise, fall = (round(t * RATE) for t in layer.get('fade', (0.012, 0.06)))
    check(min(rise, fall) >= 0 and rise + fall <= round(len(audio) / speed), 'Check fade lengths')
    ramp(audio, round(rise * speed), onset=True)
    ramp(audio, round(fall * speed))
    dry, wet = process(audio, speed, layer.get('vocal', file.stem == 'vocals'),
                       layer.get('delay'), layer.get('reverb', 0), tail)
    ramp(wet, min(len(wet), round(RATE * 0.04)))
    data = (dry + wet) * 10 ** (db / 20)
    count = min(len(data), len(bus) - pos)
    check(abs(len(data) - tail - round(len(audio) / speed)) <= 2, 'Unexpected stretch duration')
    bus[pos:pos + count] += data[:count]
    info = source_info(file)
    origin = float(info.get('origin', 0))
    return dict(file=file.name, source=info.get('source', file.name), basis=info.get('basis'),
                source_in=round(origin + start / RATE, 8), source_anchor=round(origin + cue / RATE, 8),
                source_out=round(origin + stop / RATE, 8), speed=speed, frame=frame,
                seconds=frame / 30, event=layer.get('event'), reel_in=pos / RATE,
                reel_out=(pos + count) / RATE)


def render(plan, root, dest):
    frames = plan['frames']
    check(type(frames) is int and 12 <= frames <= 9000, 'Use the picture frame count at 30 fps')
    size = frames * SAMPLES
    end = round(plan['music_end'] * RATE) if 'music_end' in plan else size - 54 * SAMPLES
    check(RATE * 0.4 <= end <= size, 'Check music_end in seconds')
    check(isinstance(plan['basis'], str) and plan['basis'].strip() and plan['layers'],
          'Supply a usage note and at least one music layer')
    music = np.zeros((size, 2), dtype='float32')
    cues = [place(music[:end], root, layer) for layer in plan['layers']]
    check(np.isfinite(music).all() and np.any(music), 'Check music layers for invalid audio or silence')
    mix = music.copy()
    if plan.get('base'):
        base = read((root / plan['base']).resolve(strict=True))
        check(len(base) == size and np.max(abs(base[end:]), initial=0) < .001,
              'Base length or silent ending does not match the picture')
        mix[:end] += base[:end]
    meter = pyln.Meter(RATE)
    level = meter.integrated_loudness(mix)
    check(math.isfinite(level), 'Mix is silent')
    gain = min(10 ** ((-16 - level) / 20), 0.85 / max(np.max(abs(mix)), np.max(abs(music))))
    for name, x in [('Music', music), ('Mix', mix)]:
        sf.write(dest / (name + '.wav'), x * gain, RATE, subtype='PCM_24')
    card = dict(private=True, single_instagram_trim=False, basis=plan['basis'], frames=frames,
                music_end=end / RATE, fps=30, sample_rate=RATE, gain_db=20 * math.log10(gain),
                layers=cues, check='Check the sung syllable and next beat by ear after encoding.')
    (dest / 'mix.json').write_text(json.dumps(card, indent=2, allow_nan=False) + '\n')


def main():
    os.umask(0o077)
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('plan', type=Path)
    ap.add_argument('dest', type=Path)
    args = ap.parse_args()
    if args.dest.exists():
        ap.error('Use a new private folder.')
    args.dest.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=args.dest.parent) as folder:
        tmp = Path(folder) / 'mix'
        tmp.mkdir()
        try:
            render(json.loads(args.plan.read_text()), args.plan.resolve().parent, tmp)
        except (KeyError, TypeError, ValueError, OSError, RuntimeError, OverflowError) as exc:
            ap.error(f'Check mix plan and inputs ({exc})')
        except ImportError:
            ap.error('Install pedalboard in the studio Python environment.')
        tmp.rename(args.dest)
    print(args.dest / 'mix.json')


if __name__ == '__main__':
    main()
