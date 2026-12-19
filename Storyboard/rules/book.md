# Storyboard Hub rules: Book/Writing projects (`book`)

Part of `STORYBOARD_SKILL.md` (read that first; everything in it still holds). These are the extra rules for a project whose `config.json` says `"type": "book"`.

- **book:** writing a book or long story, visualised. Folders are chapters, characters, locations. The user dictates
  rough ideas as prompts ("what about this location…"); for each, write the passage and deliver it as a clean,
  legible PNG page (`item`, text typeset large enough to read when zoomed, named as below) wired from
  the prompt, plus an illustration `item` when it helps. Mark the prompt `completed`; the user's ✓ Got it clears it
  and the page stays. Keep the full text too, as `assets/<id>_<slug>.md` next to the PNG (the card's `body` holds "You said: …"). Cross-references (a scene that happens at a location, a
  character's first appearance) are `portal`s so the user can jump between chapters and locations.

Then read `writing.md` in this folder: ad-lib, page naming, the Writer card's rows and finishing are shared by `book` and `story`.
