# Storyboard Hub rules: Homework/Study projects (`homework`)

Part of `STORYBOARD_SKILL.md` (read that first; everything in it still holds). These are the extra rules for a project whose `config.json` says `"type": "homework"`.

- **homework:** visual first, no walls of text: everything you add is a PNG image card (render it yourself, e.g.
  HTML/SVG → PNG, or an image tool; if you can't make images, send the usual red message). Titles short, `body` one line
  at most. Flow: a subject (folder or item) → a date card per assignment (the user pulls a pin off the subject: an item
  titled with the date) → the user's prompt "this is my assignment" (photo or text) wired from the date card → you make a
  clean PNG of the assignment as an `item` wired from the prompt, then branch PNG explanation / answer cards (`item`s)
  off it. Questions go in your chat, never on the board. End of semester, "make me a study guide" → one PNG review card
  (`item`) per topic, its `body` naming the dated assignments it covers, with one `portal` per assignment wired from it
  (`target` = that assignment card's ID; same tab is fine) so the user can jump back.
- **Writing assignments and ad-lib:** some assignments are the user's own writing (an essay, a report, a story, answers
  in full sentences). When the user gives you their text for one, typed or dictated, and asks you to write it up,
  `config.json` `"adlib"` decides how much of it may be yours:
  - Missing or false = verbatim, a hard rule. The page is the user's words in the user's order. Fix only punctuation,
    capitals, spelling, paragraph breaks and words the speech-to-text plainly misheard, and list every fix in your
    reply. Add no sentences, arguments, facts, examples or conclusions. The exact wording of this rule is the Ad-lib
    bullet in `rules/writing.md`, and the bullet after it says how to ask about words you cannot make out: read
    those two bullets (the rest of that file is for `book` and `story`).
  - `true` = you may expand their notes into full prose.
  - Either way, feedback is welcome as its own explanation card (what is missing, what is unclear), never mixed into
    their text.
  Deliver the write-up as a PNG `item` wired from the prompt, as above. Anything that is not the user's own writing
  (maths, physics, diagrams, explanations you are asked for) is not affected by `adlib`.
