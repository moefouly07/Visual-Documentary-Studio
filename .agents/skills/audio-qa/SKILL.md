---
name: audio-qa
description: Check voice takes, mix masters and delivered videos for technical audio problems (clipping, loudness, silence, stream layout, sync) and report only what was actually measured or listened to.
---

# Audio QA

## Use when
A take is registered, a mix is finished, or a video with audio is about to be delivered. Required for `FULL_AUDIOVISUAL` and `VISUAL_WITH_VOICEOVER`.

## Checks
| Stage | Command | Pass means |
|---|---|---|
| Take | `python scripts/audio_qa.py <file> --profile take` | true peak at or below -1 dBTP; sample rate, codec and bit depth recorded; head and tail silence reasonable |
| Mix or video | `python scripts/audio_qa.py <file> --profile delivery --match-video` | about -16 LUFS (+/- 1), true peak at or below -1 dBTP, one audio stream at 48 kHz, audio and video durations within 0.1 s |
| Video structure | `python scripts/validate_project.py --video <file> --expect audio` | one AAC stream, expected resolution, fps and frame count |
| Manifest | `python scripts/validate_project.py` | takes bound to approved text, reviews match the current file, selected takes reviewed, license gate respected |

Also check by decoding the full file: no dropouts, no sudden level jumps at scene joins, no click at cuts, no music masking speech, and picture-stage intermediates have no audio stream.

## Report
Write what was measured, the numbers, FAIL and WARN items, and what was not checked. Separate three kinds of evidence: file analysis (done by Claude), full playback (say whether it happened), and listening judgment (the owner's). Never write "dialect verified", "pronunciation correct" or "sounds natural" unless the owner said so.

## Limits
Loudness and peak do not tell you whether the performance is good. A WARN is a question for a person, not a defect by itself (a long pause may be intended).
