"""Offline regression fixtures. These scripted answers exercise branches, not audience feedback."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

GATE = Path(__file__).resolve().parents[1]/'scripts/gate.py'


class ReviewGate(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.source = self.root/'confidential-title.mp4'
        self.ff('-f', 'lavfi', '-i', 'testsrc2=size=320x180:rate=12:duration=1',
                '-f', 'lavfi', '-i', 'sine=frequency=770:duration=1',
                '-metadata', 'title=confidential-title', '-metadata', 'comment=private brief',
                '-c:v', 'libx264', '-c:a', 'aac', self.source)
        self.write('intent.json', dict(maker='editor', build='test 1', promise='A manual confirmation is required',
                  evidence='Local fixture', questions={'q1':dict(ask='Was a confirmation needed?', expected='yes')}))
        self.write('response.json', dict(action='I clicked once', result='The state changed',
                   software='The program updated the display', uncertainty='Timing', method='test fixture', at_seconds=.5))
        self.receipt()
        self.view = Path(self.run_gate('prepare', self.source, 'intent.json', 'case', 'neutral'))

    def ff(self, *args):
        subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', *args], cwd=self.root, check=True)

    def write(self, name, data):
        (self.root/name).write_text(json.dumps(data))

    def receipt(self, status='pass', path=None):
        self.write('tech.json', dict(status=status, method='synthetic check',
                   artifact_sha256=hashlib.sha256((path or self.source).read_bytes()).hexdigest()))

    def run_gate(self, *args, code=0):
        result = subprocess.run([sys.executable, '-B', GATE, *args], text=True, cwd=self.root, capture_output=True)
        self.assertEqual(result.returncode, code, result.stdout+result.stderr)
        return (result.stdout or result.stderr).strip()

    def first(self, mode='playback', reviewer='second', code=0):
        return self.run_gate('record', 'case', self.view, 'response.json', '--reviewer', reviewer,
                             '--unbriefed', '--mode', mode, code=code)

    def assess(self, answer='yes', mode='playback', retelling='consistent'):
        question = json.loads(self.first(mode))
        self.assertNotIn('expected', str(question))
        self.write('answers.json', dict(reading_id=question['reading_id'], answers={'q1':answer},
                   retelling=retelling, basis='Scripted response for testing'))
        self.run_gate('assess', 'case', 'answers.json')

    def verdict(self, code, source=None):
        return json.loads(self.run_gate('check', 'case', source or self.source,
                                       '--technical', 'tech.json', code=code))

    def test_packet_is_neutral_and_first_read_is_required(self):
        self.assertEqual([p.name for p in self.view.parent.iterdir()], ['view.mp4'])
        metadata = subprocess.check_output(['ffprobe', '-v', 'error', '-show_format', '-show_streams',
                                            '-of', 'json', self.view])
        self.assertEqual([s['codec_type'] for s in json.loads(metadata)['streams']], ['video'])
        self.assertNotIn(b'confidential-title', metadata)
        self.assertNotIn(b'private brief', metadata)
        self.assertEqual(self.verdict(2)['comprehension'], 'missing')
        self.first(reviewer=' EDITOR ', code=2)
        self.run_gate('record', 'case', self.view, 'response.json',
                      '--reviewer', 'another', '--mode', 'playback', code=2)
        self.assertFalse((self.root/'case/first.json').exists())
        self.first()
        self.assertEqual(self.verdict(2)['outcome'], 'hold')
        self.first(code=2)

    def test_wrong_behaviour_rejected_even_with_valid_technical_result(self):
        self.assess('no', 'samples')
        report = self.verdict(1)
        self.assertEqual((report['technical'], report['comprehension'], report['outcome']),
                         ('pass', 'mismatch', 'reject'))
        self.assertTrue(report['differences'])
        self.run_gate('assess', 'case', 'answers.json', code=2)

    def test_matching_followups_cannot_rescue_wrong_free_response(self):
        self.assess(retelling='mismatch')
        self.assertEqual(self.verdict(1)['comprehension'], 'mismatch')

    def test_samples_cannot_clear_playback(self):
        self.assess(mode='samples')
        self.assertEqual(self.verdict(2)['outcome'], 'hold')

    def test_unclear_is_not_approval(self):
        self.assess('unclear')
        self.assertEqual(self.verdict(2)['comprehension'], 'unclear')

    def test_technical_failure_is_independent(self):
        self.assess()
        self.receipt('fail')
        self.assertEqual(self.verdict(1)['comprehension'], 'consistent')
        self.assertEqual(json.loads(self.run_gate('check', 'case', self.source, code=2))['technical'], 'missing')
        self.receipt()
        self.assertEqual(self.verdict(0)['outcome'], 'ready_for_final_review')

    def test_different_timing_and_audio(self):
        self.assess()
        changed = self.root/'silent.mp4'
        self.ff('-i', self.source, '-map', '0:v:0', '-c', 'copy', changed)
        report = self.verdict(2, changed)
        self.assertEqual((report['technical'], report['comprehension']), ('stale', 'consistent'))
        self.receipt(path=changed)
        self.assertEqual(self.verdict(0, changed)['outcome'], 'ready_for_final_review')
        retimed = self.root/'slower.mp4'
        self.ff('-itsscale', '2', '-i', changed, '-c', 'copy', retimed)
        self.receipt(path=retimed)
        self.assertEqual(self.verdict(2, retimed)['comprehension'], 'stale')
        revised = self.root/'new-cut.mp4'
        self.ff('-i', changed, '-vf', 'hflip', '-c:v', 'libx264', revised)
        self.receipt(path=revised)
        self.assertEqual(self.verdict(2, revised)['comprehension'], 'stale')

    def test_mismatched_or_altered_evidence(self):
        self.run_gate('record', 'case', self.source, 'response.json', '--reviewer', 'second',
                      '--unbriefed', '--mode', 'playback', code=2)
        self.assess()
        first = self.root/'case/first.json'
        first.write_text(first.read_text()+' ')
        self.assertIn('First reading changed', self.run_gate('check', 'case', self.source, code=2))


if __name__ == '__main__':
    unittest.main()
