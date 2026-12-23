// Studio adds a brief to the shared receipt. The brief never enters the viewer page.
import {readFileSync, readdirSync, realpathSync} from 'node:fs';
import {createHash} from 'node:crypto';
import {basename, dirname, resolve} from 'node:path';

export const studio = p => p.mode === 'story' || p.mode === 'reel';
const requireThat = (v, message) => { if (!v) throw Error(message); };

function fingerprint(file) {
  const path = realpathSync(file);
  const body = readFileSync(path, 'utf8');
  requireThat(body.trim() && !body.includes('\0'), 'Missing private brief.');
  const version = /^brief-v(\d+)\.md$/.exec(basename(path));
  requireThat(version, 'Use the current numbered brief-vNN.md from the private brief history.');
  const newer = readdirSync(dirname(path)).some(name => {
    const match = /^brief-v(\d+)\.md$/.exec(name);
    return match && Number(match[1]) > Number(version[1]);
  });
  requireThat(!newer, 'Stale brief. Reconcile the newest version before binding this cut.');
  return {path, sha256: createHash('sha256').update(body).digest('hex')};
}

export function bind(p, file) {
  requireThat(studio(p) && p.story && !p.story.brief, 'Bind an unbound Studio story or Reel plan.');
  p.story.brief = fingerprint(resolve(file));
  return p;
}

export function storyPlan(p, need) {
  const story = p.story;
  need(p, 'maker surface problem humanRole result');
  need(story, 'cut takeaway wrongReading opening payoff correction');
  requireThat(story.takeaway.trim() !== story.wrongReading.trim(), 'Describe a distinct plausible wrong reading.');
  if (p.mode === 'story') {
    requireThat(p.softwareDemo === false &&
      !['targetBuild','runningBuild','appRole','runtimeInspected','rehearsedEndToEnd',
        'buildSource','rehearsalEvidence','resetVerified','failureChecked','observedScreen'].some(k => k in p),
      'Software demonstrations require the full reel preflight.');
    need(p, 'otherRoles');
  }
  requireThat(Array.isArray(story.sources) && story.sources.length, 'Account for the source of the key beats.');
  for (const source of story.sources) {
    need(source, 'beat kind evidence');
    requireThat(['observed','remembered','reconstructed','illustrated'].includes(source.kind),
      'Unknown source kind.');
    if (['reconstructed','illustrated'].includes(source.kind)) need(source, 'visibleLabel');
  }
  const saved = story.brief;
  need(saved, 'path sha256');
  requireThat(fingerprint(saved.path).sha256 === saved.sha256, 'Brief changed. Reconcile the cut and rebind.');
}

export function beforePacket(p, need) {
  if (!studio(p)) return;
  requireThat(p.story?.roughMuted === true, 'Check the rough middle muted at phone size before locking picture.');
  if (p.story.roughMatched === false)
    throw Object.assign(Error('Repair the first misleading beat before locking picture.'), {verdict:'REVISE'});
  requireThat(p.story.roughMatched === true, 'Unresolved rough reading.');
  need(p.story, 'roughObservation');
}
