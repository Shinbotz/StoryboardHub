# Storyboard Hub rules: writing (shared by `book` and `story`)

Part of `STORYBOARD_SKILL.md`. Read this after `book.md` or `story.md`.

- **Ad-lib (book and story; `homework.md` applies this same bullet to writing assignments):** `config.json` `"adlib": true` means you may expand the user's words into full prose
  (a co-writer). **Missing or false = verbatim, a hard rule:** write exactly what the user said, in their words and
  order; only fix punctuation, capitals, spelling and paragraph breaks, and drop pure filler ("um", "uh", "er", "duh", false starts and other pause sounds). Prompts are usually
  dictated, so also fix words the speech-to-text plainly misheard ("another pole" → "another pull", "she excels" → "she exhales")
  and drop accidental repeats ("she she"); when unsure, keep their word. List every such fix in your reply to the user. Don't add sentences, details, dialogue or a title they didn't give (use the prompt's own `title`). Pictures
  in a Story/Comic project are still yours to draw; the text on them is verbatim.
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
- **Book/Writing and Story/Comic only (`book` or `story`), naming = a sub-category:** a prompt the user named (its `title`, set in the sidebar) works like a category: put
  the cards you make for it in a sub-folder of that name under the prompt's folder (`path` "Chapters/Chapter 1"; the folder
  appears by itself, leave `categories` alone), titled in order "PNG 1", "PNG 2"…, one number per PNG you hand over (continue from the
  highest number already in that sub-folder, so a later prompt for Chapter 1 adds PNG 3, 4…; never renumber old ones).
  Put the user's own prompt words in that card's `body` ("You said: …") so they can find and re-read what they asked. Untitled prompt: no sub-folder; title the card
  with a short summary. Still wire each card from the prompt. Don't rename the user's own prompts or folders.
- **Finishing (book and story):** mark the prompt `completed` and never delete it. The board shows **✓ Got it**; the user's click removes
  the prompt and wires whatever fed it straight to your pages, so the chain reads PNG 1 → PNG 2 → …
- **Writer card (`book` or `story`):** a `group` the user makes per scene or chapter, with the entries `Writing`,
  `Imagery`, `Choices`. The entry a prompt is wired from (edge `entry`) says what it asks for:
  - `Writing`: the text of that scene. Deliver it as the type file says (`book`: the PNG page plus its `.md`).
  - `Imagery`: a picture of that scene. 2+ `candidate` images, or one `item` if the user asked for a single picture.
  - `Choices`: branching / interactive stories only. Each card on this entry is one path the reader can pick at the
    end of this scene: an `item` whose `title` is the choice as the reader sees it ("Open the door"), one line in
    `body` on where it leads. If the scene it leads to already has a Writer card, add an edge from the choice item to
    that group. Add choices only when a prompt on this entry asks for them; never invent branches unasked.
  Wire every card you add from the same entry as the prompt (`"entry": "Writing"`). The user may rename, add or remove
  entries: go by the entry name on the edge, and for a name not listed here, by what the prompt says.
- **Writing that already exists (a card whose `media` is a `.md`, `.txt` or `.docx` file):** that file is the user's
  own work, shown by the board as a page. Open it only when a prompt needs what it says, and read only the part you
  need. Never edit, rename, move or replace the file, and never re-typeset it as PNGs, unless a prompt asks for exactly
  that. New pages you write are still delivered the way this file and the type file say.
