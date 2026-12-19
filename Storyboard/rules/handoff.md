# Storyboard Hub rules: handing a prompt to another AI

Part of `STORYBOARD_SKILL.md` (read that first; everything in it still holds). Read this when the user asks you to
pass work to another AI that has a tab on this board ("send this to Gemini", "have Codex build the model for it").
Only then: never hand work over on your own initiative.

This is the one case where you write in a tab file that is not yours. It overrides "work in my own tab file" in your
instructions file, for exactly the nodes below and nothing else in that file.

**Sending**

1. Find the other AI's tab in `config.json` `tabs` by its `label`. It must be an AI tab (`kind` is not `collab`,
   `teammate` or `members`). No match → tell the user and stop.
2. Read that tab file right before you write. Its AI or the user may be editing it: change nothing already in it.
3. Append one `prompt` node to it:

       {"id": "2C", "type": "prompt", "status": "unread", "path": "From Claude", "title": "Theme music for the guard", "body": "..."}

   - `id`: that tab's number + its next unused root letter (core IDs section), found by scanning that file.
   - `path`: `From <your own tab label>`. The folder appears by itself; leave `categories` alone.
   - `title`: 4 to 8 words.
   - `body`: the request, written for an AI that has seen none of your conversation. What to make, the constraints
     that matter, where the result will be used. Name each context card by ID and tab ("Context: card 1D on the Claude
     tab"). Only facts the user gave or that are on the board. About 120 words at most; no plan, no chatter.
   - No `x`/`y`, no `sent`.
4. Link the context. For each card of yours the other AI needs (3 at most), append a `portal` wired from the prompt:

       {"id": "2C1", "type": "portal", "target": "1D"}        edge: {"from": "2C", "to": "2C1"}

5. Write `.refresh` once (core rule 5). In chat, report the new ID and tab in one line, and tell the user that the
   other AI acts on it at its next "check the hub" (or when they press Send on it, in Listen mode).
6. That prompt now belongs to the other AI. Do not mark it `working` or `completed`, do not answer it, and do not edit
   that tab file again unless the user asks for another hand-off.

**Receiving**

- A prompt in your tab whose `path` starts with `From ` and another tab's label was put there by that AI at the user's
  request. Treat it as any other `unread` prompt.
- The `portal`s wired from it are context, not results. Read the cards they `target` in the other tab file (those
  cards only), and use what they show. Never delete those portals, and do not count them as result cards (core rule
  2, left-over work).
- Put your results in your own tab, wired from the prompt, as usual.
