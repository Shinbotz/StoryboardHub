# Storyboard Hub rules: Video/Film projects (`video`)

Part of `STORYBOARD_SKILL.md` (read that first; everything in it still holds). These are the extra rules for a project whose `config.json` says `"type": "video"`.

- **video:** shots, scenes and frames: a still or short clip per shot, in shot order.
  A shot is built left to right from three prompts the board tags with `"kind"` (the card says first image, last image,
  video script). Never drop or change a prompt's `kind`.
  - **`"kind": "first"`:** make the opening still of the shot from the user's words: 2-3 pictures as candidates, each
    with `"kind": "first"` so the one the user accepts stays labelled.
  - **`"kind": "last"`:** the closing still of the same shot. Follow the wires back from the prompt to the nearest
    card with `"kind": "first"` and open that picture: keep the same characters, place, style, lighting and picture
    shape, and change only what the user says is different by the end. 2-3 candidates, each `"kind": "last"`. With no
    first image upstream, make it from the user's words alone and say so in a `message`.
  - **`"kind": "script"`:** follow the wires back to find the shot's first and last images and look at both. Write the
    video that runs between them as ONE `item` with `"kind": "script"`, titled after the shot, with the script as
    plain text in `body` (never a PNG: the user copies it into a video tool). Lay it out as short labelled lines:
    `Action:` what moves and changes from the first image to the last, `Camera:`, `Lines:` who says what (the user's
    own lines word for word), `Sound:`, `Length:` in seconds. Leave out a line you have nothing for. Mark the prompt
    `completed`.
  - Only make the video clip itself when the user asks for it and you have a tool that can; then it is an `item`
    with the clip in `media`, wired from the script card.
