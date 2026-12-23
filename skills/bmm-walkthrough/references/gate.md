# Run the local review check

**For new work use [the private evidence workflow](../evidence-v1/references/blind.md).** The instructions below document earlier cases. Keep those records for diagnosis. Never create a second packet, send follow-up questions or use an earlier case to clear missing evidence.

Use Python 3.11+, FFmpeg and FFprobe. Set `GATE` to this skill's absolute `scripts/gate.py` path. Run in a fresh private working directory, outside any monitored project folders. Input files must be trusted local movies. Use a cleared source and check visible information first. Removing metadata cannot anonymise visible pixels.

### 1. Define the intended behaviour privately

Save `intent.json` before the first viewing. Use distinct local aliases for the maker and the reviewer. Choose short neutral questions about what the viewer can actually see, including any required confirmation, eligibility or human action. The keys stay private until after the first reading.

```json
{
  "maker": "editor",
  "build": "Example 1.2 preview",
  "promise": "A person must confirm the proposed change.",
  "evidence": "In the test profile the underlying record remained unchanged before confirmation.",
  "questions": {
    "q1": {"ask": "Did the person confirm the proposed change?", "expected": "yes"},
    "q2": {"ask": "Did the suggestion take effect automatically?", "expected": "no"}
  }
}
```

```sh
python3 "$GATE" prepare master.mp4 intent.json case packet
```

This creates separate new folders for the private evidence and a muted, stream-copied movie. Inspect the packet before use. Provide only the neutral movie and the [first-pass question](blind.md) in a fresh context. Keep the case inaccessible to the reviewer.

### 2. Keep the first reading

Store the reviewer's own words in `response.json` using the fields in [blind review](blind.md). Choose `--mode samples` for stills, even if every visible state appears. Use `playback` only for actual normal-speed viewing. The unbriefed flag is an attestation. A script cannot verify a person's identity, prior knowledge or honesty.

```sh
python3 "$GATE" record case packet/view.mp4 response.json --reviewer viewer-1 --unbriefed --mode playback > questions.json
```

Use the actual extension printed by prepare. The first reading cannot be overwritten by rerunning this command. Only now ask the questions printed in `questions.json`. Preserve its `reading_id` in `answers.json`. Give the basis and one of `yes`, `no` or `unclear` for each key. Use the reviewer’s actual answers. Separately compare the first free reading with verified behaviour. Record `retelling` as `consistent`, `mismatch` or `unclear` with the reason in `basis`. Later answers cannot overrule a wrong first impression.

```json
{"reading_id":"copy the reading_id here","retelling":"consistent","basis":"The viewer identified the confirmation without prompting.","answers":{"q1":"yes","q2":"no"}}
```

```sh
python3 "$GATE" assess case answers.json
```

### 3. Bring the technical result separately

Use the destination's existing checks. Have the project's technical validator supply a JSON receipt with `status` (`pass` or `fail`), `method` (checks actually run) and `artifact_sha256` (lowercase SHA-256 of the exact export). Keep the test log. A contact sheet is insufficient. If a checker fails, keep the failure visible. Never manufacture a passing receipt.

```sh
python3 "$GATE" check case master.mp4 --technical technical.json
```

| Exit | Decision | Next step |
| --- | --- | --- |
| 0 | Ready for final review | Confirm the unaided reading agrees, then complete destination checks. |
| 1 | Reject | Fix the technical failure or the earliest misleading action and retest. |
| 2 | Hold | Resolve missing, unclear, sampled, invalid or stale evidence. |

The check compares recorded answers with the predeclared key. It does not interpret free text. A contradiction in the free response always blocks handoff. The review is tied to decoded picture and presentation timing. The technical receipt is tied to the whole file. Keep all evidence private. To run the standalone regression suite use `python3 -B tests/test_gate.py -v` from this skill's directory.
