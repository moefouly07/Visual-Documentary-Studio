# Egyptian Voice Identity

The narrator is one stable, generated voice. The machine-readable version is [`audio/profiles/egyptian-narrator.json`](../audio/profiles/egyptian-narrator.json).

## Language
- Natural Cairene Egyptian, not Modern Standard Arabic turned into Egyptian.
- Write text the way it is spoken. Add diacritics only where pronunciation is ambiguous.
- Names, places and foreign terms go in [`audio/pronunciation.json`](../audio/pronunciation.json). A name or term without an approved spoken form cannot appear in a selected take.
- Numbers and dates are read as spoken Egyptian; the episode manifest records the chosen form.

## Style
Human, engaging, confident documentary narration without theatrical exaggeration. Default pace is roughly 120 to 150 words per minute, with short pauses at commas and longer ones between sentences and paragraphs. These are flexible defaults, not limits: a reflective scene can be slower and an informational one faster. Breaths stay natural.

## Variants (same voice)
| Variant | Use |
|---|---|
| Neutral | Facts and transitions |
| Documentary | Default narration |
| Emotional | Memories and reflection |
| Suspense | Reveals and tension |
| Conversational | Asides and light moments |

Emotion levels: calm, wonder, sadness, tension, suspense. Change the variant, never the voice, between scenes.

## Review
The owner decides dialect naturalness and emotional fit by listening. Claude reports technical findings only.
