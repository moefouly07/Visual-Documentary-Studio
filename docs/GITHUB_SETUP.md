# GitHub Publishing Checklist

This project may be published publicly only after confirming that all references, generated previews, dependencies, and third-party materials are cleared for redistribution. The user's source video and its sampled contact sheet are private working references and must remain outside the public repository.

Before publishing or updating a public repository:

1. Keep `references/tubba-reference-contact-sheet.jpg` excluded (the repository `.gitignore` contains this exact path).
2. Do not add the original source video or any audio file (voice takes, music, masters).
3. Review `THIRD_PARTY_NOTICES.md` and `tests/tubba-style-shot/PROVENANCE.md`.
4. Run `python scripts/validate_project.py` and, for any rendered MP4, `python scripts/validate_project.py --video <file>`.
5. Inspect `git status --short` and `git ls-files` to confirm that no private reference or unlicensed assets are staged.
6. Keep credentials, local caches, render intermediates, and raw frame sequences out of version control.

For a local clone, install Git and Python 3.12+. Install FFmpeg/ffprobe to verify rendered videos.
