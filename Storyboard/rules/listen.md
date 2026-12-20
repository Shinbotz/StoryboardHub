# Storyboard Hub rules: listen mode

Part of `STORYBOARD_SKILL.md` (read that first; everything in it still holds). Read this when `config.json` has
`"listen": true`. Missing or false = never listen: act only when the user says "check the hub".

Listen mode saves the user from saying "check the hub" for every prompt. You wait with a local script, which costs no
tokens while it waits, and do a check each time it wakes you. The goal is fewer tokens, so keep every listening turn
as small as you can.

1. **Start** only after a "check the hub" (or "listen to the hub") that the user asked for. Finish that check
   completely first, including the second `.refresh` (core rule 5).
2. **Wait.** Run, with the absolute path of your own tab file:

       python3 "STORYBOARD_DIR/listen.py" "<your tab file>" --minutes 60

   (`python` on Windows.) It blocks until there is work, prints one line and exits. If your tool can run a command in
   the background and tell you when it exits, run it that way: a background command is not cut off by your tool's
   time limit for a single command. Otherwise set `--minutes` a little below the longest time your tool lets one
   command run. Never start it in the foreground with a longer `--minutes` than that: the tool would cut it off and
   the user would be left with nobody listening. While it runs, do nothing: no polling, no sleeping, no re-reading the tab
   file, no messages to the user. The script is the only waiting.
3. **Act on the line it prints.**
   - `WAKE: sent <ids>` or `WAKE: answered <ids>`: do a check as core rule 2 says, with one difference. Act only on
     `unread` prompts that carry `"sent": true`, and on your question cards that now have an `answer`. An `unread`
     prompt without `"sent": true` is still being typed: do not list it, do not mark it `working`, do not touch it.
     Then go back to step 2.
   - `IDLE: ...`: go back to step 2 and write nothing to the user. Stop after about 4 hours with no work (4 `IDLE` lines at 60 minutes), or after 8 `IDLE` lines in a row if your
     `--minutes` is shorter, whichever comes first: tell the user
     in one line that you have stopped listening and that "check the hub" starts it again.
   - `OFF: ...`, or the command fails with an error: stop listening and say so in one line. Do not retry.
   - No line at all, because your tool cut the command off at its own time limit: that is not a failure. Count it as
     one `IDLE` and go back to step 2 with `--minutes` set below that limit.
4. **The user comes first.** If the user writes to you, or the command is cancelled, stop listening and answer them.
   Start listening again only after the next check they ask for.
5. **A check the user asks for in words is unchanged:** "check the hub" acts on every `unread` prompt, sent or not.
6. **`sent`** is the board's field: the user's Send button sets it, and editing the prompt's text removes it. Never
   set, change or remove it yourself.
7. Rule files you have already read in this session do not need reading again for a `WAKE` check, unless your
   context was reset.
