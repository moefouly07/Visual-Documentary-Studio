# Edit and QA

## Assembly
- Ingest only approved visual clips, stills and audio.
- Preserve source frame rate and intended shot timing; sync to the approved audio timing.
- Keep title, map and diagram overlays editable and separate.
- Use restrained transitions; do not add decorative movement without a visual purpose.
- Export the final master for the declared mode.

## Example encodes
```bash
# picture-stage intermediate (no audio yet)
ffmpeg -framerate 30 -i frames/frame_%04d.png -an -c:v libx264 -crf 18 -pix_fmt yuv420p -movflags +faststart output/picture.mp4
# final master with an approved audio master
ffmpeg -framerate 30 -i frames/frame_%04d.png -i audio/masters/episode.wav -map 0:v -map 1:a -c:v libx264 -crf 18 -pix_fmt yuv420p -c:a aac -ar 48000 -b:a 192k -shortest -movflags +faststart output/final.mp4
```

## Validation
```bash
python scripts/validate_project.py --video output/picture.mp4 --stage picture
python scripts/validate_project.py --video output/final.mp4 --stage final
```
Also decode the complete file and inspect the opening, middle, cuts and ending. Listening review of the final master is done by a person.
