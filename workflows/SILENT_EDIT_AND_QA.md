# Silent Edit and QA

## Assembly
- Ingest only approved visual clips and stills.
- Preserve source frame rate and intended shot timing.
- Keep title/map/diagram overlays editable and separate.
- Use restrained transitions; do not add decorative movement without a visual purpose.
- Export with no audio stream.

## Example silent FFmpeg encode
```bash
ffmpeg -framerate 30 -i frames/frame_%04d.png -an -c:v libx264 -crf 18 -pix_fmt yuv420p -movflags +faststart output/silent.mp4
```

## Validation
```bash
ffprobe -v error -show_entries format=duration:stream=codec_type,codec_name,width,height,r_frame_rate -of json output/silent.mp4
```
Check that the streams list contains video only. Also decode the complete file and inspect the opening, middle, cuts, and ending.
