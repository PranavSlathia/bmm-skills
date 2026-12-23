"""Keep a walkthrough's technical result and independent reading separate. Local files only."""
import argparse
import hashlib
import json
import math
import os
from pathlib import Path
import subprocess
import sys

from media import timeline


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def digest(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def load(path):
    data = json.loads(path.read_text(encoding='utf-8'))
    require(isinstance(data, dict), f'Expected an object in {path.name}')
    return data


def save(path, data):
    with path.open('x', encoding='utf-8') as stream:
        json.dump(data, stream, ensure_ascii=False, indent=2)
        stream.write('\n')


def required_text(data, *keys):
    for key in keys:
        require(isinstance(data.get(key), str) and data[key].strip(), f'Missing text for {key}')


def picture(path):
    """Bind the review to each decoded frame, display geometry and its actual presentation time."""
    path = path.resolve(strict=True)
    geometry, times = timeline(path)
    input_args = ['-v', 'error', '-protocol_whitelist', 'file', '-i', path]
    checksums = subprocess.check_output([
        'ffmpeg', '-nostdin', '-xerror', *input_args, '-map', '0:v:0', '-fps_mode', 'passthrough',
        '-f', 'framehash', '-hash', 'sha256', '-'])
    pixels = [line.rsplit(b',', 1)[-1].strip() for line in checksums.splitlines() if not line.startswith(b'#')]
    require(len(pixels) == len(times), 'Incomplete decode')
    length = float(geometry.get('duration', times[-1][0] - times[0][0] + times[-1][1]))
    require(length > 0 and math.isfinite(length), 'Unknown duration')
    key = hashlib.sha256(json.dumps([geometry, times], sort_keys=True).encode())
    key.update(b''.join(pixels))
    return key.hexdigest(), length


def prepare(args):
    intent = load(args.intent)
    required_text(intent, 'maker', 'build', 'promise', 'evidence')
    questions = intent.get('questions')
    require(isinstance(questions, dict) and questions, 'Specify at least one observable claim')
    for key, item in questions.items():
        require(key.strip() and isinstance(item, dict), 'Invalid claim')
        required_text(item, 'ask')
        require(item.get('expected') in ('yes', 'no'), 'Expected yes or no')
    case, packet = args.case.resolve(), args.packet.resolve()
    require(case != packet and case not in packet.parents and packet not in case.parents,
            'Use separate private folders for answers and reviewer material')
    require(not case.exists() and not packet.exists(), 'Choose new directories')
    source = args.source.resolve(strict=True)
    identity, length = picture(source)
    packet.mkdir(parents=True)
    view = packet/('view'+source.suffix.lower())
    subprocess.run(['ffmpeg', '-v', 'error', '-nostdin', '-n', '-protocol_whitelist', 'file',
                    '-i', source, '-map', '0:v:0', '-c:v', 'copy', '-an', '-sn', '-dn',
                    '-map_metadata', '-1', '-map_metadata:s:v', '-1', '-map_chapters', '-1', view], check=True)
    require(picture(view)[0] == identity, 'Muted copy changed picture or timing. Check the source.')
    case.mkdir(parents=True)
    save(case/'intent.json', dict(intent=intent, picture=identity, seconds=length, view=digest(view)))
    print(view)


def record(args):
    state = args.case/'intent.json'
    prepared = load(state)
    reviewer = args.reviewer.strip().casefold()
    require(args.unbriefed and reviewer and reviewer != prepared['intent']['maker'].strip().casefold(),
            'An independent reviewer with no prior brief is required')
    require(digest(args.view) == prepared['view'], 'Wrong review copy')
    response = load(args.response)
    required_text(response, 'action', 'result', 'software', 'uncertainty', 'method')
    t = response.get('at_seconds')
    require('at_seconds' in response and (t is None or
            (type(t) in (int, float) and 0 <= t < prepared['seconds'])), 'Invalid evidence time')
    first = args.case/'first.json'
    save(first, dict(intent_id=digest(state), reviewer=reviewer, unbriefed=True, mode=args.mode, response=response))
    # Only now return neutral questions. Never include the answer key.
    print(json.dumps(dict(reading_id=digest(first), questions={
        k: v['ask'] for k, v in prepared['intent']['questions'].items()}), ensure_ascii=False))


def reading(case):
    state, first = case/'intent.json', case/'first.json'
    prepared, reply = load(state), load(first)
    require(reply['intent_id'] == digest(state), 'Product claim or picture changed')
    require(reply['unbriefed'] is True and reply['reviewer'].strip().casefold() != prepared['intent']['maker'].strip().casefold(),
            'Missing independent reading')
    return prepared, reply


def assess(args):
    prepared, _ = reading(args.case)
    report = load(args.answers)
    require(report['reading_id'] == digest(args.case/'first.json'), 'Answers are for a different reading')
    answers = report['answers']
    require(isinstance(answers, dict) and set(answers) == set(prepared['intent']['questions']),
            'Every claim needs an answer')
    require(all(v in ('yes', 'no', 'unclear') for v in answers.values()), 'Answer yes, no or unclear')
    required_text(report, 'basis')
    require(report.get('retelling') in ('consistent', 'mismatch', 'unclear'),
            'Compare the original retelling against the verified behaviour')
    save(args.case/'assessment.json', report)


def check(args):
    prepared = load(args.case/'intent.json')
    technical = 'missing'
    if args.technical:
        receipt = load(args.technical)
        required_text(receipt, 'method', 'artifact_sha256')
        technical = receipt['status'] if digest(args.source) == receipt['artifact_sha256'] else 'stale'
        require(technical in ('pass', 'fail', 'stale'), 'Unknown technical result')
    comprehension, differences, mode = 'missing', [], None
    if picture(args.source)[0] != prepared['picture']:
        comprehension = 'stale'
    elif (args.case/'first.json').exists() and (args.case/'assessment.json').exists():
        prepared, first = reading(args.case)
        report = load(args.case/'assessment.json')
        require(report['reading_id'] == digest(args.case/'first.json'), 'First reading changed')
        mode = first['mode']
        for key, claim in prepared['intent']['questions'].items():
            observed = report['answers'][key]
            if observed != claim['expected']:
                differences.append(dict(question=claim['ask'], expected=claim['expected'], observed=observed))
        if report.get('retelling') == 'mismatch' or any(item['observed'] in ('yes', 'no') for item in differences):
            comprehension = 'mismatch'
        elif report.get('retelling') != 'consistent' or differences or first['response']['at_seconds'] is None:
            comprehension = 'unclear'
        else:
            comprehension = 'consistent'
    if technical == 'fail' or comprehension == 'mismatch':
        outcome = 'reject'
    elif technical == 'pass' and comprehension == 'consistent' and mode == 'playback':
        outcome = 'ready_for_final_review'
    else:
        outcome = 'hold'
    print(json.dumps(dict(technical=technical, comprehension=comprehension, method=mode,
                          differences=differences, outcome=outcome), ensure_ascii=False, indent=2))
    return {'ready_for_final_review': 0, 'reject': 1, 'hold': 2}[outcome]


def main():
    os.umask(0o077)
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(required=True)
    for fn, files in [(prepare, ['source', 'intent', 'case', 'packet']),
                      (record, ['case', 'view', 'response']), (assess, ['case', 'answers']),
                      (check, ['case', 'source'])]:
        cmd = commands.add_parser(fn.__name__)
        cmd.set_defaults(run=fn)
        for name in files:
            cmd.add_argument(name, type=Path)
        if fn == record:
            cmd.add_argument('--reviewer', required=True, help='Distinct reviewer or session alias')
            cmd.add_argument('--unbriefed', action='store_true', help='Attest independent first exposure')
            cmd.add_argument('--mode', required=True, choices=['samples', 'playback'])
        if fn == check:
            cmd.add_argument('--technical', type=Path, help='Technical receipt for this exact file')
    args = parser.parse_args()
    try:
        return args.run(args)
    except (OSError, ValueError, KeyError, IndexError, TypeError, subprocess.CalledProcessError) as exc:
        parser.error(f'Hold review. {exc}')


if __name__ == '__main__':
    sys.exit(main())
