# AI UGC prompt library — 1,000 Muse video prompts

These are AI UGC prompts with fictional people. Label posts as AI-generated; use your real product facts; do not present AI people as real customers.

## What's inside

- `prompts.jsonl` — 1,000 prompts, one JSON object per line.
- `by-category/NN-<category>.md` — the same prompts, 50 per product category, easy to read and copy.
- Generator: `scripts/make_prompts.py` (deterministic, Python 3 stdlib). Re-run it to rebuild everything; it validates the set and prints a summary.

Structure: 20 product categories x 10 hook types x 5 shot types.

- Hooks: pov, first-impression, quick-rating, unboxing, day-in-the-life, asmr, three-things-i-noticed, how-i-use-it, reaction, time-limited.
- Shots: selfie-closeup, propped-medium, hands-demo, walk-and-talk, mirror.
- Products and settings are fictional and unbranded; each category has 5 products and 6 settings.

## Fields

| field | meaning |
|---|---|
| `id` | P0001-P1000 |
| `category`, `category_no` | product category (1-20) |
| `hook`, `shot` | hook type and camera setup |
| `persona_category` | which persona category from the companion library fits best |
| `persona_gender` | `man`, `woman` or `any` (pronouns in the prompt follow it) |
| `title` | short human title |
| `product`, `setting` | fictional product and the place |
| `duration_s` | suggested Muse duration (5, 6, 8 or 10 s) |
| `speech`, `line` | whether the person talks, and the exact spoken line (empty if silent) |
| `first_frame_prompt` | prompt for the first-frame still (9:16), made with the persona image as reference |
| `video_prompt` | Muse image-to-video prompt: actions, camera, consistency, sound, speech |
| `notes` | one practical tip |

## How to use with a persona

1. Pick a prompt, then a persona from the companion library in the matching `persona_category` (10 men + 10 women each). Use a `man` prompt with a man persona, a `woman` prompt with a woman persona; `any` works with both. To switch, swap He/his and She/her in the video prompt.
2. Make the first frame: give your image model the persona image as reference plus `first_frame_prompt`. Swap the fictional product for your real product photo if you have one. Check: no logos, no text, fully clothed, phone in mirror shots is a plain dark phone.
3. Make the video: give Muse the still plus `video_prompt`, set the duration to `duration_s`.
4. Edit lightly (captions, cuts) and replace any product detail in the line with your real product facts.

Tips from real Muse runs: keep to about 3 actions per 5 seconds (Muse drops the last action if time runs out); keep the "Keep the face, hair, outfit and setting..." sentence; describe the sounds you want; one quoted line per clip lip-syncs best.

## Compliance notes

- These are AI UGC prompts with fictional people. Label posts as AI-generated; use your real product facts; do not present AI people as real customers.
- No real brands, logos, celebrities or real people. Keep products unbranded or use your own brand legally.
- Lines are present-tense, first-hand observations about look, feel, sound, taste and use. They contain no health, medical or efficacy claims, no "I've used it for months", no before/after, no income promises and no comparisons with competitors. Keep it that way when you edit.
- Quick-rating clips rate look and feel in the moment; do not present them as verified reviews.
- All people are adults, fully clothed, with calm and natural expressions. Nothing sexualised.
- Check your platform's rules for AI-generated and branded content before posting.
