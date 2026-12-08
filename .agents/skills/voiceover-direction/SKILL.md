---
name: voiceover-direction
description: Turn approved narration text and shot cards into scene-by-scene performance direction (tone variant, pace, pauses, emphasis, names to check) for the Egyptian narrator, without changing the words.
---

# Voiceover Direction

## Use when
Narration text exists (approved or about to be) and the scenes need direction before voice takes are generated.

## Inputs
Approved scene text (`audio/scripts/`), `audio/profiles/egyptian-narrator.json`, `audio/pronunciation.json`, the shot cards, and the episode manifest in `audio/manifests/`.

## Workflow
1. Read the text as spoken Egyptian. Never change a word of approved text. If a line reads awkwardly aloud, suggest an alternative to the owner and wait; a new wording is a new text version and needs approval.
2. Split the text into scenes that match picture beats. One manifest scene per beat, with an id that is unique across episodes (for example `nostalgia-03`).
3. Choose one variant per scene from the profile: `neutral`, `documentary`, `emotional`, `suspense`, `conversational`. Change the variant, never the voice.
4. Write direction per scene: tone, pace relative to the profile defaults (they are defaults, not limits), where to pause and how long, which word carries the emphasis, and whether a question rises or stays level.
5. List every name, place, number and foreign term in the scene. Add each one to `audio/pronunciation.json` as `pending` if it is not there. Do not guess spoken forms; ask the owner.
6. Note diacritics the owner supplied in the text. Treat them as the owner's intent, and confirm the reading by listening.
7. Check the timing budget: roughly 120 to 150 words per minute, adjusted for the scene. Flag a scene whose text will not fit its shot, and propose retiming the picture rather than rushing the voice.

## Narrator persona
When the channel narrator is the owner's own perspective (see `audio/profiles/egyptian-narrator.json`, `persona`), a first-person claim about a specific event ("I was holding my coffee when...") goes into a script only if the owner confirms it happened. Draft such moments in second person ("you order a coffee and the screen asks...") or ask the owner for the real story. Opinions and clearly comic exaggeration need no confirmation.

## Output
A direction sheet per episode: scene id, text reference, variant, pace and pause notes, emphasis, names to confirm. Put short notes in the shot card; keep long ones in the workflow handoff.

## Limits
Claude does not judge whether the Egyptian sounds natural, correct or emotionally right. The owner decides that by listening. Claude does not direct a voice to imitate a real person.
