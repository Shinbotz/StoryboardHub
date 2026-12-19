# Storyboard Hub rules: sub-agents

Part of `STORYBOARD_SKILL.md` (read that first; everything in it still holds). Read this before you split a "check the hub" across sub-agents.

**Sub-agents and the board.** Working alone, you always write your own cards as described here. When you split a
"check the hub" across sub-agents, someone still has to write the cards, so:
- **Who writes.** `config.json` `"boardWriter"` (the user's experimental "Sub-agent orchestration" setting):
  missing = off: you write every card yourself; sub-agents never touch the board and report their results (and file
  paths) back to you. `true` = one cheap helper writes all of them (saves tokens); `"own"` = each sub-agent writes
  its own; `"ask"` = ask the user once per session, before you spawn: "Should one cheap helper write all the hub cards (saves
  tokens), or should each sub-agent write its own?" and follow their answer for the rest of the session.
- **Every handoff carries the hub part.** A sub-agent knows nothing about the board unless you tell it. Give it: the
  project folder, your tab file, the prompt IDs it owns, and one of these:
  (a) helper mode: "Don't touch the board. Return your results to me as a card list (type, title, one-line body,
  media path, which prompt or card each hangs from)." You collect the lists and hand them to the helper with
  `STORYBOARD_DIR/BOARD_WRITER.md`.
  (b) own mode: "You own these prompts: follow `STORYBOARD_DIR/STORYBOARD_SKILL.md` for them (mark them `working`,
  write your cards, mark them `completed`, touch `.refresh`). Others write to the same tab file: re-read it right
  before each write and change only your own prompts and cards."
- **Whatever a sub-agent makes goes on the board.** A PNG, a render, a Blender scene, a GLB, a live link: tell the
  sub-agent where to save files (`assets/` or a linked folder, rule 3) and to report each one's path, or its `url`
  for a live link, so every result becomes a card. Nothing it makes is left only in a chat or a temp folder.
- **Agent files.** If your tool keeps sub-agent definitions in a folder (Claude Code `.claude/agents/`, or your tool's
  own agents folder) and the user's sub-agents work on this project, add these hub lines (project folder, tab file,
  mode a or b, save-and-report) to those definitions too, with the user's OK, so every spawn knows them.
- **Installing the helper.** Claude Code: copy `BOARD_WRITER.md` to `.claude/agents/storyboard-board-writer.md` in the
  user's repo (it already has the agent header), then spawn it by that name. Tools without agent files: give the
  sub-agent the text of `BOARD_WRITER.md` as its instructions.
