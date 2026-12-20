# Storyboard Hub rules: the other fields a card can carry

Part of `STORYBOARD_SKILL.md` (read that first; everything in it still holds). Read this when a card has one of these fields, before you set one, or when you want one of the tools they give you: lay options side by side (`compare`), add up prices (`total`), a tick-list (`checks`), a date (`due`), a link with pros and cons.

## Tools the board gives you (exact form)

Each is ordinary JSON in your tab file. IDs and wiring follow the core rules; omit `x`/`y`.

| Goal | Write |
|---|---|
| Show 2+ options side by side | One `item` with `"kind": "compare"`, plus one edge **from each option to it**: `{"from": "1C5", "to": "1C9"}`. The card draws each option's title, picture, `pros`, `cons`, `cost`, `due`, `url`. Options must be `item` or `candidate`. |
| Add up amounts | One `item` with `"kind": "total"`, plus one edge from each priced card to it. Each priced card carries `"cost": <number>`. `rejected` cards are left out of the sum. |
| Tick-list | An `item` with `"kind": "checklist"` and `"checks": [{"t": "Buy paint", "done": false}]`. |
| Date on a card | `"due": "Fri 20 Dec"` (the user's own wording; only when they gave one). |
| Link to the real thing, with trade-offs | `"url": "https://…"`, `"pros": ["…"]`, `"cons": ["…"]` on an `item` or `candidate`. |
| Ask the user to choose between a few options | A question card: `message` with `title`, `options` (core rule 2). |
| Flag something without asking for work | An `aicomment` (core rule 6). |
| Point at a card on another tab | A `portal` with `"target": "<that card's ID>"`. |
| Bundle related cards under one item as named rows | A `group` (`rules/groups.md`). |

**The standing rule:** never drop or change a field you did not set. If a card has a field that is not listed here or in the core Schema, leave it exactly as it is.

- **Any type:** an item or candidate may carry `url` (http/https link to the real listing or page; the card shows an
  "Open listing ↗" button) and `pros` / `cons` (2-4 short strings each, shown as green + / red − lines).

| field | notes |
|---|---|
| `kind` | Items, optional: a short label the card shows instead of "item". The user's pin menu makes `mechanic`, `asset`, `playtest`, `shot`, `scene`, `page`, `section`, `option`, `listing`, `assignment`, `milestone`, `task`, `decision`, `character`, `place`, `checklist`, `compare`, `total`. On a `prompt`, `kind` is set by the board only (`first`, `last`, `script`: see `rules/video.md`); on a candidate you add it only where a rule says so. Never drop a card's `kind`; give your own cards the kind the user already uses for that sort of thing. `compare` is special: the card draws the items / candidates wired INTO it side by side (title, picture, pros, cons, amount, due, link), so to lay options out for the user add one and an edge from each option to it. `total` is the same idea for money: it adds up the `cost` of the items / candidates wired INTO it (rejected ones are left out). |
| `due` | Optional date as the user typed it (`"Fri 20 Dec"`). Keep it; set it only when the user gave you a date. |
| `cost` | Items/candidates, optional: an amount as a plain number (`349`, `54.99`), no currency sign or text. Set it when you know the real figure (a price you found, a quote); never guess one. A `total` card may carry `unit` (`"$"`, `"€"`), shown in front of every amount: keep it. |
| `checks` | Items, optional tick-list: `[{"t": "Buy paint", "done": false}]`. You may add lines and tick the ones you finished; never remove or untick the user's. |
| `options`, `answer` | `message` only: these make it a question card (core rule 2). `options` = 2 to 4 short strings; the board writes the user's pick into `answer`. |
| `url` | Items/candidates, optional: http/https link to the real listing or page ("Open listing ↗" on the card). |
| `pros`, `cons` | Items/candidates, optional: short string arrays, e.g. `"pros": ["Cheap to run"], "cons": ["Road noise"]` (green + / red − lines). |
| `target` | Portals only: the ID on another tab, e.g. `"2B"`. |
| `w`,`h` | Card size set by the user's resize grip (new prompts start at 370×250). Never add or change them. |
| `color` | Items (and edges): a `#hex` color the user picked. Never add or change it; keep it when editing. |
| `categories` | Optional top-level list of folder paths: sets sidebar folder order and keeps empty folders. Leave it alone. |
| `ref` | Items only, `true`: the user's 📌 Reference card (core Schema section). Only the user sets it. Never add, change or remove it. |
| `sent` | Prompts only, set by the board when the user presses Send in Listen mode. Never set, change or remove it. It matters only in `rules/listen.md`. |
