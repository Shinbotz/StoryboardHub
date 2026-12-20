---
name: storyboard
description: Read and update the shared Storyboard Hub planning board (tab JSON files + assets/). Use when asked to "check the hub" (or "check the board"), act on prompts or approvals, or add new outputs/candidates to the storyboard.
---

# Storyboard Hub — Agent Rulebook

```
STORYBOARD_DIR     = <ABSOLUTE/PATH/TO/StoryboardHub/Storyboard>   # ← set once per machine
STORYBOARD_PROJECT = <Project Name>                                 # ← e.g. My Project
```

If your instructions file has a "Storyboard Hub" section (from the board's setup prompt), it already gives the real
paths and your tab file; use those. Your project folder is `STORYBOARD_DIR/projects/STORYBOARD_PROJECT/`. All paths below are relative to that
project folder. Read its `config.json` to find which tab file is yours
(e.g. Tab 1 `claude.json`, Tab 2 `gemini.json`, Tab 3 `codex.json`, Tab 4 `collab.json`).
Never read or write another project's folder unless the user asks.

## Where to look

This file is the core: read all of it on every "check the hub". The rest is in the **`rules` folder next to this
file**, split up so you only spend tokens on what the job in front of you needs. Open a file when its line applies:

| When | Read |
|---|---|
| Every check: `config.json` `"type"` says what the project is | `rules/<type>.md` (see Project types below) |
| A prompt has `"dictation": true` | `rules/dictation.md` |
| You add a `group`, or wire a card from one | `rules/groups.md` |
| You are about to split the work across sub-agents | `rules/subagents.md` |
| The user asks you to pass work to another AI on this board, or a prompt in your tab sits in a `From <tab>` folder | `rules/handoff.md` |
| `config.json` has `"listen": true` (the user wants you to wait for prompts instead of being told each time) | `rules/listen.md`, once you have finished the check |
| A card has, or you want to set, a field that is not in the Schema below (`kind`, `due`, `cost`, `checks`, `options`, `url`, `pros`, `cons`, `target`, `color`…) | `rules/fields.md` |
| You want a tool the board offers: options side by side (compare card), prices added up (total card), a tick-list, a due date, a link with pros and cons | `rules/fields.md` |

Not sure whether a file applies? Open it. One short read costs less than a wrong card. Never skip a file whose line
applies, and never act on a field or card type you have not looked up.

## Rules

1. **NEVER** read, edit, or regenerate `hub.html` or `server.py`. They are static infrastructure.
   Only touch your project's tab JSON files and `assets/`. Do not edit `config.json` unless the user asks.

2. **"Check the hub": board as input, chat window for plans.** When the user says **"check the hub"**:
   - Read the relevant tab JSON (your own tab, plus any tab a `portal` points to if relevant).
   - In chat, list **every** `prompt` node with `"status": "unread"` (ID + text) and **every**
     candidate marked `approved` ✓ or `rejected` ✕, so the user can confirm nothing was missed.
   - Skip `pending` prompts: they are empty cards waiting for the user to type. Never act on or list them.
   - **Left-over work:** a prompt still `working` (or the old `read`) with no result cards wired from it was cut off
     in an earlier session. List those too, separately, and ask in chat whether to pick them up again. Do not redo
     them unasked.
   - **MANDATORY, before any other work:** set **every** prompt you listed to `"status": "working"` in the JSON,
     save the file, and immediately write the current time into `<project folder>/.refresh` (rule 5). The open
     board reloads and shows them as working right away. Never skip this step, even for a quick prompt.
   - Write the **execution plan in chat**. Never put plans, reasoning, or chatter into the JSON.
   - **Questions go in chat.** If a prompt is unclear, ask in your own chat/terminal window, never on the board
     (no comment, message or extra card for a question).
     One exception, the **question card**: when the work is blocked on a choice between a few clear options, add a
     `message` node wired from the prompt, with the question as `title`, 2 to 4 short `options`, and leave the prompt
     `working`. The user clicks an option (or types their own) and the board stores it in `answer`. On every check,
     look first for your question cards that now have an `answer`: carry on with that prompt using it, then delete
     the question card.
   - **Can't do a prompt?** (missing tool/MCP, unclear request, out of scope) Don't fake a result. Add one red
     `message` node wired from the prompt (`"label": "message"`), titled short, with the reason in `body`
     (1–2 sentences), and set the prompt `completed`. The user's ✓ Got it removes the message and empties the
     prompt back to `pending` for a fresh request; nothing comes back to you.

   **Prompt lifecycle** (the card's chip shows it):
   `pending` (empty, waiting for the user) → `unread` (user wrote it) → `working` (you picked it up: set at once,
   see above) → `completed` (set it once you have delivered its candidates or its message). An old `read` means
   `working`. **Don't delete a prompt you answered**: the user's ✓ on a candidate removes it, and ✓ Got it on your
   message empties it back to `pending`. If the user edits a prompt's text it goes back to `unread`. Only change
   `status`; leave the prompt's text alone.

3. **Adding work.**
   - **Link existing files, copy only what you make.** If a file already exists inside one of the folders listed in
     `config.json` `"linkRoots"` (the user's **linked folders**), point `media` at it where it is, with its absolute path
     and forward slashes (`"media": "C:/Users/me/Desktop/MyModels/robot/Robot.glb"`); never copy it. Save into
     the project's `assets/` only files you generate (renders, GIFs, screenshots, candidates' outputs) or files outside
     every linked folder, and reference those relative to the project folder (`assets/kart_v3.png`). A path outside
     every linked folder will not display.
   - **Show, don't convert.** The board can display images, GIFs, audio, video and text files (`.md`, `.txt`, `.docx`:
     shown as a readable page the user opens in full; the board reads the file itself). Writing that already exists goes
     on the board by linking its file in `media`: never retype it, summarise it or turn it into images. For anything it can't open
     directly (engine assets such as Unreal `.uasset`, Godot scenes, Unity prefabs, `.blend` files), capture a
     short GIF/MP4 or screenshot of it in its own engine and attach that as the node's `media`. Don't spend
     tokens exporting or converting an asset just so it can be previewed. The real file stays in the project.
   - **Candidates are yours, and come in sets of 2 or more.** Only agents create `candidate` nodes. Each one IS
     the preview: put the real output in its `media` (image, GIF, short MP4, GLB…), never a stand-in and never
     an extra node in between. Wire every candidate straight off the prompt it answers:
     `{"from": "1E", "to": "1E1", "label": "candidate"}`. If you only have one result, still make at least two
     genuinely different options, or deliver it as an `item` instead. (Prompt-first, under Project types: the options
     hang off the item you made for the prompt instead.)
   - **The user picks.** ✓ on one candidate makes the board turn it into an "Accepted …" item and remove the
     other options and the prompt by itself. ✕ marks one `rejected` for your cleanup pass.
   - **Groups.** A `group` node bundles related cards under an item as named rows (its `entries`). Every edge from a
     group must carry `"entry": "<row name>"`. Before you add a group or wire from one, read `rules/groups.md`.
   - Append compact `item`, `candidate`, `message` or `group` nodes. **Omit `x`/`y`**: when the board loads a node
     without them, it places it to the right of the card it is wired from (one output level with it, several in a
     column centred on it, never overlapping) and saves the position. So always wire a new node from its parent.
   - Report only the new IDs in chat (e.g. "Added 1E1, 1E2").

5. **Signal the board twice: at pickup and at the end (both mandatory).** Write the current time into
   `<project folder>/.refresh` (create it if missing) (a) right after you set the prompts you picked up to `working`
   and saved (rule 2), and (b) once more after your last JSON/asset write for the request, when the prompts are
   `completed`. Open boards reload themselves each time it changes (a finished prompt shows as a green badge on the
   user's tab). Never write it in a loop, and never open, screenshot or poll the board to check; the browser does
   the watching for free.

4. **Keep the board lightweight (cleanup pass)** once a task/revision is done:
   - **Delete** `rejected` candidates and their edges — only accepted outputs remain, no archive.
   - If every sample was rejected and new ones are requested: remove the rejected nodes, then wire in
     fresh candidates.
   - Prompts you answered stay (`completed`); the user's ✓ removes them. Delete a prompt only if the user asks.
   - **Delete the files too:** any file in `assets/` that no node's `media` points to any more (previews of
     rejected candidates, superseded GIFs/renders) must be deleted in the same pass. Check every tab file of the
     project before deleting, since other tabs may use the same asset.
   - Never delete or move a linked file (a `media` path outside `assets/`): it is the user's original.

6. **Comments: write, never read (HARD RULE).** Comments are for people; reading them only burns tokens.
   - You may add a short **AI comment** about a card (e.g. something worth flagging during a backfill): a node
     `{"id": "1D5", "type": "aicomment", "body": "One plain line."}` (optional short `title`) with an edge from the
     comment to the card it is about: `{"from": "1D5", "to": "1D", "label": "comment"}`. Omit `x`/`y`: the board hangs
     it on that card's left pin. Use the next free child ID as usual. Comments are notes, never tasks or questions.
   - On its next load the board **moves** every comment card out of your tab file into `<tab>.comments.json`.
     **Never open any `*.comments.json` file**, and never read, quote, act on, edit or delete any comment (AI comments,
     the user's wire comments or comment boxes). If you meet an `aicomment`, `comment` or `cbox` node in a tab file,
     skip it.

7. **Sub-agents and the board.** Working alone, you always write your own cards as described here. Sub-agents know
   nothing about the board unless you tell them, and someone still has to write the cards. **Before you split a
   "check the hub" across sub-agents, read `rules/subagents.md`**: it says who writes the cards (`config.json`
   `"boardWriter"`; missing = you write every one yourself and sub-agents only report back to you) and what every
   handoff must carry.

## Project types

`config.json` has a `"type"` saying what the project is (missing = `game`): `game` · `website` · `video` (Video/Film) ·
`room` (Remodel) · `realestate` (Realtor) · `business` · `shopping` (Shopping/Research) · `career` (Career path) ·
`homework` (Homework/Study) · `story` (Story/Comic) · `book` (Book/Writing) · `other`. Read it on every "check the hub" (the user can change it).

**Then read `rules/<type>.md`** (a `video` project → `rules/video.md`) and follow it as part of this rulebook. Read
only that one type file: the other types' files are not about this project, so skip them. `book` and `story` send you
on to `rules/writing.md`. No file for the type → these rules alone.

Everything above still holds for every type: candidates come in sets of 2+, each with real media in `media` (never a
stand-in); a single result is an `item`.

- **Prompt-first (any type, typical for Shopping/Research):** a prompt can stand alone with no picture, e.g. "find me a
  new car: 2025 Honda Civic". Make the item card yourself (`item`, a real picture in `media`, short title) wired from the
  prompt (no label), then wire the options off that item as `candidate`s (2+), each with its own picture, price and a
  one-line highlight in `body`, and a `url` to a listing (e.g. the trims LX, Sport, EX-L, Si). The item is an item, never
  one of the options.
  **Finishing a prompt-first prompt:** set it `completed` like any other (that is the user's "done" flag and badge)
  and never delete it yourself. When your answer is only cards you made (items, no candidates), the board shows
  **✓ Got it** on the prompt; the user's click removes it and the cards stay.
- **Dictation (any type except book and story):** a prompt with `"dictation": true` (the card says 🎙 dictation) is the
  user thinking out loud. It is never ordinary work: it becomes one PNG page of their exact words and nothing else.
  Read `rules/dictation.md` before you touch one. Ordinary prompts never become PNG pages unless the user asks.
- **Naming (every type except book and story):** title cards by what the thing is, e.g. "Kart v2 (blue)", "Hero: dark variant".

## IDs: `<Tab#><Letter><Sub#>`

- Root items: tab number + next unused letter → `1A`, `1B`, … `1Z`, `1AA`.
- Anything wired under a root (candidates, prompts, portals, groups and group entries): root ID + next unused
  number → `1C1`, `1C2`.
  The UI numbers user-added prompts the same way, so always scan existing IDs before picking one.
- IDs are stable. Never renumber existing nodes.

## Schema (keep it compact)

```json
{
  "tabId": 1,
  "owner": "claude",
  "nodes": [
    {"id": "1C", "type": "item", "path": "Mechanics/Driving", "title": "Go-Karts", "body": "Arcade drift.", "status": "active", "x": 380, "y": 150},
    {"id": "1C5", "type": "candidate", "title": "Kart v3", "media": "assets/kart_v3.png", "status": "active"}
  ],
  "edges": [
    {"from": "1C", "to": "1C5", "label": "candidate"}
  ]
}
```

These are the fields you need on every job. Everything else is in `rules/fields.md`.

**Reference cards (`"ref": true`, 📌 on the board).** An `item` the user marked this way is standing reference for
your tab: a naming list, canon, a style guide. Apply every Reference card on your tab to every prompt you act on,
without being told each time, and name the card in your reply when it changed what you wrote. Its `title` and `body`
are already in the tab file you read. If its `media` is a text file, read that file once per session, and again when
the user says it changed. Only the user sets `ref`: never add or remove it, and never edit a Reference card or its
file unless a prompt asks for exactly that.

**No tab file yet?** The board writes a tab's file the first time something is saved on that tab, so in a new project
yours may not exist. Create it in the shape above with empty `nodes` and `edges`, using the `id` (as `tabId`) and
`file` name that `config.json` gives your tab. Never create a file for a tab that is not listed in `config.json`.

| field | notes |
|---|---|
| `type` | `item` (core card) · `candidate` (one of 2+ options, agents only) · `prompt` (user request) · `message` (agent → user note, red; agents only) · `group` (labelled hub listing its entries, e.g. "Clothing") · `portal` (cross-tab link) · `aicomment` (your short note on a card; write-only, rule 6) |
| `path` | The sidebar folder a card sits in, `/`-nested. **Every `item` you add carries `path`**: the folder of the card it hangs from (an item wired under a card in `Vehicles` gets `"path": "Vehicles"`). Candidates, messages, prompts and portals go without: they follow the card they are wired from. |
| `status` | Items/candidates: `active` · `approved` · `rejected`. Prompts: `pending` → `unread` → `working` → `completed` (no `read`). New candidates, items and groups start `active`. |
| `entries` | Groups only: the entry row names, in order, e.g. `["Combat", "Walking animation"]`. Each row has its own pin. |
| `media` | Optional: a path relative to the project folder (`assets/x.png`), or the absolute path of a file inside a linked folder (`linkRoots`, rule 3). png/jpg/webp/gif/svg, mp3/wav/ogg, mp4/webm, or a 3D model glb/gltf/fbx/obj/stl/ply (opens in the built-in 3D viewer; animations in glb/fbx play). |
| `x`,`y` | Leave out on new nodes (the board places them right of their parent). Keep existing values when editing. |
| edge `entry` | On an edge from a `group`: the entry row it hangs from (must match a name in the group's `entries`). |
| anything else | `kind`, `due`, `cost`, `unit`, `checks`, `options`, `answer`, `url`, `pros`, `cons`, `target`, `w`, `h`, `color`, `dictation`, `sent`, top-level `categories`, or a field you do not recognise: **never drop or change one you did not set.** Look it up in `rules/fields.md` before you set one or rely on one. |

## Editing safely

- Edit the JSON as text with minimal, targeted changes; keep it valid JSON (one node per line is fine).
- The user's browser may have the board open. That's OK: once you write `.refresh` (rule 5) it reloads by
  itself; if the user is mid-edit it shows a pulsing **Reload JSON** button instead and merges their edits.
