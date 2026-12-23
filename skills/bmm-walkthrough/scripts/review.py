"""Build private contact sheets and inspect marked frames of a local walkthrough."""
import argparse
import json
import math
import os
from pathlib import Path
import re
import subprocess
import tempfile

import cv2 as cv
import numpy as np

from media import timeline


def event(spec, count, number):
    match = re.fullmatch(r'(\d+)(?:-(\d+))?:(\S[^\n]*)', spec)
    if not match:
        raise ValueError('Use --mark 15:click or --mark 30-48:zoom')
    start, end, label = match.groups()
    first, last = int(start), int(end or start)
    if not 0 <= first <= last < count:
        raise ValueError(f'Mark {spec} must be ordered within frames 0 through {count-1}')
    points = {first-1, first, (first+last)//2, last, last+1}
    return dict(label=label, start=first, end=last, sheet=f'event-{number:02d}.png',
                frames=sorted(f for f in points if 0 <= f < count))


def save(path, image):
    if not cv.imwrite(str(path), image, [cv.IMWRITE_PNG_COMPRESSION, 2]):
        raise OSError(f'Could not write {path.name}')


def sheet(directory, name, frames, times, columns):
    """Label below each tile, preserving the entire picture and its aspect ratio."""
    columns = min(columns, len(frames))
    w, h, footer = 360, 640, 36
    canvas = np.full((math.ceil(len(frames)/columns)*(h+footer), columns*w, 3), 26, np.uint8)
    for i, frame in enumerate(frames):
        picture = cv.imread(str(directory/'frames'/f'{frame:06d}.png'))
        height, width = picture.shape[:2]
        scale = min(w/width, h/height)
        size = (max(1, round(width*scale)), max(1, round(height*scale)))
        thumb = cv.resize(picture, size, interpolation=cv.INTER_AREA if scale < 1 else cv.INTER_LINEAR)
        row, col = divmod(i, columns)
        y, x = row*(h+footer), col*w
        top, left = y+(h-size[1])//2, x+(w-size[0])//2
        canvas[top:top+size[1], left:left+size[0]] = thumb
        cv.putText(canvas, f'f{frame}   {times[frame]:.3f}s', (x+10, y+h+24),
                   cv.FONT_HERSHEY_SIMPLEX, .55, (210, 235, 255), 1, cv.LINE_AA)
    save(directory/name, canvas)


def extract(source, directory, wanted, count):
    """Save exact decoded frames. Flag a large one-frame brightness change that reverses."""
    capture = cv.VideoCapture(str(source), cv.CAP_FFMPEG)
    if not capture.isOpened():
        raise ValueError('OpenCV could not open the local video')
    before = previous = None
    flashes = []
    try:
        for n in range(count):
            ok, frame = capture.read()
            if not ok:
                raise ValueError(f'Decode stopped before frame {n}')
            if n in wanted:
                save(directory/'frames'/f'{n:06d}.png', frame)
            small = cv.cvtColor(cv.resize(frame, (64, 64), interpolation=cv.INTER_AREA), cv.COLOR_BGR2GRAY)
            if before is not None:
                # Large excursion with a near return. Intentional flashes can trigger this too.
                if cv.absdiff(previous, small).mean() > 40 and cv.absdiff(before, small).mean() < 8:
                    flashes.append(n-1)
            before, previous = previous, small
        if capture.read()[0]:
            raise ValueError('Decoder and probe disagree about frame count')
    finally:
        capture.release()
    return flashes


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', type=Path, help='Local video, preferably the actual compressed export')
    parser.add_argument('output', type=Path, help='A new folder in the private project')
    parser.add_argument('--mark', action='append', default=[], metavar='FRAME[-END]:LABEL',
                        help='Zero-based frame or inclusive range, repeat for each event')
    args = parser.parse_args()
    os.umask(0o077)
    cv.setNumThreads(2)
    output = args.output.absolute()
    if output.exists() or output.is_symlink():
        parser.error('Choose a new private folder. Existing outputs are never replaced.')
    source = args.source.resolve()
    try:
        _, stamps = timeline(source)
        times = [round(t - stamps[0][0], 6) for t, _ in stamps]
        count = len(times)
        marks = [event(spec, count, i) for i, spec in enumerate(args.mark, 1)]
        overview = sorted({round(i*(count-1)/11) for i in range(12)})
        wanted = set(overview).union(*(m['frames'] for m in marks))
        output.parent.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryDirectory(dir=output.parent) as tmp:
            work = Path(tmp)/'proof'
            (work/'frames').mkdir(parents=True)
            flashes = extract(source, work, wanted, count)
            sheet(work, 'overview.png', overview, times, 4)
            for mark in marks:
                sheet(work, mark['sheet'], mark['frames'], times, 3)
            report = dict(frame_count=count, overview=overview, events=marks,
                          samples=[dict(frame=n, seconds=times[n], file=f'frames/{n:06d}.png')
                                   for n in sorted(wanted)],
                          possible_flashes=flashes, status='manual review required')
            (work/'review.json').write_text(json.dumps(report, indent=2, ensure_ascii=False)+'\n')
            work.rename(output)
    except (ValueError, KeyError, OSError, subprocess.CalledProcessError, cv.error) as error:
        parser.error(f'Could not inspect video. {error}')
    print(f'{count} frames decoded, {len(wanted)} sampled, {len(marks)} event sheets in {output}')
    if flashes:
        print('Inspect possible single-frame flashes', flashes)
    print('Manual review required. Check motion, privacy, readability and sound separately.')


if __name__ == '__main__':
    main()
