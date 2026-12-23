"""Shared timing data for diagnostic sheets and picture identity."""
import json
import math
from pathlib import Path
import subprocess


def timeline(source: Path):
    source = source.resolve(strict=True)
    if not source.is_file() or source.suffix.lower() not in {'.mp4', '.m4v', '.mov', '.webm', '.mkv'}:
        raise ValueError('Use a local MP4, MOV, M4V, MKV or WebM movie')
    result = subprocess.run([
        'ffprobe', '-v', 'error', '-protocol_whitelist', 'file', '-select_streams', 'v:0',
        '-show_entries', 'frame=best_effort_timestamp_time,duration_time,pkt_duration_time:'
        'stream=width,height,sample_aspect_ratio,duration', '-of', 'json', source],
        capture_output=True, text=True, check=True)
    meta = json.loads(result.stdout)
    times = [(float(f['best_effort_timestamp_time']), float(f.get('duration_time', f.get('pkt_duration_time', 0))))
             for f in meta.get('frames', [])]
    if (not times or not all(math.isfinite(t) and math.isfinite(d) for t, d in times)
            or any(a[0] >= b[0] for a, b in zip(times, times[1:]))):
        raise ValueError('Need one decodable video with increasing frame timestamps')
    return meta['streams'][0], times
