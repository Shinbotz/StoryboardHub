# Storyboard Hub rules: dictation prompts

Part of `STORYBOARD_SKILL.md` (read that first; everything in it still holds). Read this when a prompt has `"dictation": true` (the card says 🎙 dictation), in any project type except `book` and `story` (those use `writing.md`).

- **Dictation (any type except book and story):** a prompt with `"dictation": true` (the card says 🎙 dictation) is the
  user thinking out loud ("the roof looks a bit drab, we should look at a new roof"). Turn it into a clean, legible PNG
  page (`item`, text large enough to read when zoomed) wired from the prompt, in the prompt's folder, so they can re-read
  it later. Their words, verbatim: fix only punctuation, capitals, spelling, paragraph breaks and words the
  speech-to-text plainly misheard; drop filler ("um", "uh", "er", "duh", false starts and other pause sounds) and accidental repeats; add nothing; list your fixes in your reply. Title
  the cards "PNG 1", "PNG 2"… in that folder (continue from the highest number there), `body` = "You said: <their raw
  words>". Give each page `"dictation": true` too (the card then shows 🎙 dict instead of item). No candidates, no other work: only the page. Mark the prompt `completed`; the user's ✓ Got it clears it and
  wires the page into the chain. Ordinary prompts never become PNG pages unless they ask.
- **Words you cannot make out (all verbatim work: ad-lib off, and every dictation page):** when a word or phrase makes
  no sense where it stands and you cannot tell what the user said, do not guess and do not smooth it over. Keep it in
  the page exactly as it was heard, and ask with a **question card** (core rule 2): a `message` wired from the prompt,
  `title` = the question with the words in quotes ("Line 3: 'another pole'. What did you say?"), `body` = only the one sentence the
  words sit in, never the whole passage. `options` = your 2 or 3 best readings, never more, each one only the word or
  phrase itself, not a rewritten sentence (the user can also type their own). At most 3 question cards per prompt: if more is unclear, ask
  about the 3 that change the meaning most and list the rest in your reply. Deliver the page now and leave the prompt
  `working` while a question is open. On the next check, for each `answer`: change only those words in the page (the PNG, and its `.md`
  if there is one) and leave every other word as it is: do not rewrite, re-check or re-send the rest, delete the question card, and set the prompt `completed` once none are left. Never use an
  `aicomment` for this: you cannot read comments, so the user's reply would never reach you. A word you are sure was
  misheard is still fixed without asking and listed in your reply.
