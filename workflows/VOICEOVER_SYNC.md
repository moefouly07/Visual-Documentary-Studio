# Voiceover Sync

The generated voice sets the timing; the picture follows it.

1. Start from the selected takes (both reviews done). Join them in scene order into the voice master (`audio-post-production`).
2. Probe each take's duration. Update each scene's `start_s` and `end_s` in the manifest from the joined master.
3. Retime the picture to each scene: lengthen or trim shot holds, and move cuts to sentence boundaries or natural pauses. Do not stretch the voice.
4. If a scene's voice is much longer or shorter than its shot, adjust the shot card (duration, extra beat, or cut) and say so; do not rush the voice.
5. Render the silent review copy and check each cut against the voice master.
6. Mux the final video (`video-editing`) and run `python scripts/audio_qa.py <file> --profile delivery --match-video`.
