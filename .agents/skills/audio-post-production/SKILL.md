---
name: audio-post-production
description: Trim, clean, sync and mix selected voice takes with music, ambience and effects into a delivery master, with every processing step recorded.
---

# Audio Post-production

## Use when
Takes are selected (both reviews done) and the episode needs a voice master, a mix master and a delivery file.

## Order of work
1. **Voice master.** Take only `selected_take` files. Trim head and tail to 0.2 to 0.5 s, add 10 to 30 ms fades to avoid clicks, and join scenes in order. Leave breaths in. Do not time-stretch or pitch-shift the voice. Use light clean-up only when a defect needs it, and re-listen after any clean-up. Export WAV 48 kHz 24-bit to `audio/masters/` (or the best the take allows, recorded as a limitation).
2. **Sync.** The generated voice sets the timing. Retime the picture to the voice (hold or trim shots, move cuts to sentence boundaries), not the reverse. Cuts land on natural pauses. Record the final scene start and end times in the manifest.
3. **Ambience and effects.** Each needs a recorded source and license (`asset-provenance`). Keep them under the voice and subtle.
4. **Music.** Source and license recorded first. Lower it under speech with sidechain ducking, and keep it from masking consonants. It enters and exits on phrase boundaries.
5. **Mix and loudness.** Two-pass `loudnorm` to about -16 LUFS integrated, true peak at or below -1 dBTP (aim for -1.5 for margin). Measure first, then apply with the measured values.
6. **Delivery.** Mux into the final MP4 as one AAC stream at 48 kHz (`video-editing`), and export the silent review copy.

## Recipes
```bash
# measure (pass 1)
ffmpeg -i mix.wav -af loudnorm=I=-16:TP=-1.5:LRA=11:print_format=json -f null -
# apply with the measured values (pass 2)
ffmpeg -i mix.wav -af loudnorm=I=-16:TP=-1.5:LRA=11:measured_I=<I>:measured_TP=<TP>:measured_LRA=<LRA>:measured_thresh=<T>:linear=true -ar 48000 -c:a pcm_s24le mix_norm.wav
# duck music under voice
ffmpeg -i music.wav -i voice.wav -filter_complex "[0:a][1:a]sidechaincompress=threshold=0.05:ratio=8:attack=20:release=300[m];[m][1:a]amix=inputs=2:normalize=0" ducked.wav
```

## Record
Every processing step (tool, settings, input checksums) goes in the manifest `masters` entry and the QA record. Keep the unprocessed voice master so the mix can be rebuilt.

## Limits
Claude does the technical processing and measuring. Whether the mix sounds right is a listening decision for the owner.
