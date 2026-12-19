# Storyboard Hub rules: groups

Part of `STORYBOARD_SKILL.md` (read that first; everything in it still holds). Read this before you add a `group`, or wire a card from one.

- **Groups.** To bundle related assets under an item (a character's Animations, Clothing, Voice, Sounds), add a
  `group` node wired from the item (`{"from": "1C", "to": "1C6"}`, no label). A group's entries are **rows** listed
  in its `entries` array (`"entries": ["Combat", "Walking animation", "Sitting"]`); each row has its own output
  pin on the board, and the group card has no output pin of its own. Wire a card to an entry with an `entry`
  field on the edge, naming the row exactly: `{"from": "1C6", "to": "1C7", "entry": "Combat"}` (add
  `"label": "prompt"` / `"candidate"` etc. as usual when the card is one). A card wired from an entry takes the
  next child ID of the root (`1C7`, `1C8`…) and can carry `media` and its own prompts and candidates. Add a new
  entry name to `entries` before wiring to it. Every edge from a group must carry `entry`. (Older boards named the
  entry in the edge `label`; the board still shows those as rows. Use `entry` for new wires.)
