# Audio QA

1. `python scripts/validate_project.py` for manifests, bindings and the license gate.
2. Each selected take: `python scripts/audio_qa.py <take> --profile take`.
3. Mix master or final video: `python scripts/audio_qa.py <file> --profile delivery --match-video`.
4. Final video structure: `python scripts/validate_project.py --video <file> --stage final`; picture-stage intermediates with `--stage picture`.
5. Decode the whole file and inspect joins, cuts and the ending.
6. Write the QA record: numbers measured, FAIL and WARN items, what was not checked.
7. Hand the full playback to the owner for listening. Dialect, pronunciation, emotion and mix taste are theirs to approve; the record says whether they did.
