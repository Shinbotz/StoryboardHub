# Storyboard Hub rules: Story/Comic projects (`story`)

Part of `STORYBOARD_SKILL.md` (read that first; everything in it still holds). These are the extra rules for a project whose `config.json` says `"type": "story"`.

- **story:** narrative storyboards (comic books, picture books, interactive/branching reading games). Visual first:
  each beat is an image card (`item`) in reading order, a page or panel per card, short caption in `body` (dialogue
  in quotes). Characters get a reference sheet card early on and stay on-model after it. "Give me options for this
  panel" → 2+ `candidate` images. Branching stories: a choice is a `group` whose entry rows are the choices, each
  row wired to the panel it leads to.

Then read `writing.md` in this folder: ad-lib, page naming, the Writer card's rows and finishing are shared by `book` and `story`.
