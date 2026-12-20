# Storyboard Hub

Storyboard Hub is a planning board that you and your AI assistants share.

You put your ideas on the board as cards. When you want something done, you write a request on a card and tell your
AI **"check the hub"**. The AI reads the board, does the work, and puts its answers back on the board as new cards:
pictures, options to choose from, notes, 3D models. You look, pick what you like, and ask for the next thing.

It works for any kind of project: a game, a website, a video, a book, a room makeover, a big purchase, homework.

![A Storyboard Hub board. This one is a realtor getting a home ready to sell: every room is a card, and the AI's staging ideas come back as cards to keep or reject.](docs/board-realtor.png)

[![Watch the one-minute Storyboard Hub video on YouTube](docs/video-poster.jpg)](https://youtu.be/eqLln8LIyiA)

▶ **[Watch the one-minute video on YouTube](https://youtu.be/eqLln8LIyiA)**

*The pictures on this page are example boards made to show how it looks.*

Everything stays on your own computer. Nothing is uploaded anywhere.

**It runs on Windows and Linux.** There is no installer and no `.exe`. The download is a plain folder, and you
start the board by running its start file: `StartWIN.bat` on Windows, `StartLIN.sh` on Linux. A Mac should work the
same way as Linux, but that has not been tested yet.

## What you need

1. **Python 3.** It is free: get it from python.org. On Windows, tick **"Add python.exe to PATH"** while installing.
2. **An AI tool that can open and save files on your computer**, such as Claude Code, Gemini CLI, Codex or Cursor.
   A chat website on its own cannot do this, because it cannot reach the files on your computer.
3. **A web browser.** Any current one works.

## Start it

1. Get it from **https://github.com/Shinbotz/StoryboardHub**: press the green **Code** button and choose
   **Download ZIP**. Unzip it and put the folder on your **Desktop**.
2. **Windows:** double-click **`StartWIN.bat`**.
   **Mac or Linux:** open a terminal in the folder and type `sh StartLIN.sh`.
3. The board opens in your browser.

To stop, close the browser tab. The board shuts itself down a few seconds later.

## The first time

**Want to see it before you set anything up?** Press **▶ Try the demo** on the welcome screen. It makes a small example
project and walks you through the whole loop in about a minute: you type a prompt, answers show up as cards, you keep
the one you like. The board plays the AI's part, so it needs no AI and uses no tokens. When the demo ends, the example project
removes itself, so your board is clean again.

The board walks you through five steps:

1. **Name your project.**
2. **Say what it is** (game, website, book and so on). This changes which cards and suggestions you get.
3. **Pick your AIs.** Each AI gets its own tab on the board.
4. **Working with somebody?** Optional. Collab adds two tabs: **Collab** for shared notes and a change log, and
   **Members** with a folder for each teammate. You can turn it on later in Settings too.
5. **Optional extras.** Everything here starts off, so the board uses as few AI tokens as it can. Each extra carries
   a small label: green **No AI tokens** means it costs you nothing with your AI, yellow means it makes your AI do
   more work. You will see the same labels in Settings.

Then the board shows one **setup prompt** for each AI. Copy it and paste it into that AI. This tells the AI where
your board is and how to use it. You only do this once per AI.

**Already have a project going?** Under each setup prompt there is a blue box marked **Optional · Backfill**. It holds
a second prompt. Give it to your AI and it looks through the project you already have and puts the things in it on
the board, so the board does not start empty. It is a read-only pass: the AI asks which folders to look in, shows you
the list of cards it wants to make, and waits for your OK. The more folders you point it at, the more tokens it uses.
You can find it again later under **⚙ Settings › Setup prompts**.

## How you use it

1. **Make a folder.** A folder holds one part of your project, like "Characters" or "Kitchen".
2. **Add a Prompt card.** An empty folder shows a green **Start** card: click it and choose **Prompt**.
3. **Type what you want.** For example: "Give me three ideas for the hero's outfit."
4. **Tell your AI: "check the hub".** The card shows *working*, then *completed*.
5. **Look at what came back.** If the AI made options, press **✓** on the one you like. The others are removed.

That loop is the whole idea: ask on a card, say "check the hub", pick from the answers.

## The cards

You add a card by dragging the small round **pin** on the edge of any card into empty space, or by clicking the
Start card. A menu asks what kind of card you want.

| Card | What it is for |
|---|---|
| **Prompt** | A request for your AI. |
| **Dictation** | A prompt for thinking out loud. The AI saves your exact words as a page you can re-read. |
| **Item** | A plain card: a title, a note, a picture, a link, pros and cons. |
| **Picture** | A card showing a picture, video, sound, 3D model or piece of writing (`.md`, `.txt`, `.docx`) from your computer. A piece of writing shows as a page: click it to read the whole thing. |
| **Group** | A list of named rows. Each row has its own pin, so one card can branch into many. |
| **Link-out** | A shortcut to a card on another tab. |
| **Checklist** | Lines you can tick off. |
| **Compare** | Connect several cards to it and it shows them side by side. |
| **Total** | Connect cards to it, type an amount for each, and it adds them up. Good for budgets. |
| **Recap** | A ready-written prompt asking the AI to sum up the folder. |
| **First image, Last image, Video script** | Video projects only. Three prompts that build one shot, left to right. |

The menu also offers cards that fit your kind of project. A game gets Mechanic, Asset and Playtest note. A video
gets Shot and Scene. A website gets Page and Section. Shopping and rooms get Option. A realtor's board gets Listing.
Homework, careers and businesses get Assignment, Milestone and Task, each with a due date. Books and stories get
Writer, Character and Place.

A **Writer** card is one scene or chapter. It has three rows, and you pull a prompt off the one you want: **Writing**
for the words, **Imagery** for pictures of the scene, and **Choices** for the paths a reader can pick. Choices is only
for stories where the reader decides what happens next. If yours is not that kind of story, ignore the row or remove it.

Your AI can add three more kinds of card:

- **Options** (the board calls them candidates): two or more choices for one prompt. **✓** picks one, **✕** rejects one.
- **A red message:** the AI could not do what you asked, and says why. **✓ Got it** clears it so you can ask again.
- **A question:** the AI needs you to choose before it continues. Click an answer, then say "check the hub".

## Connecting cards

The lines between cards are called wires. They show what led to what.

- **Connect two cards:** drag a pin from one card and drop it on the other.
- **Move a wire:** drag the pin on the *left* side of a card. It picks up the wire coming in, and you can drop it on a
  different card.
- **Remove a wire:** click it, then press the red ✕.

## Moving around the board

| To do this | Do this |
|---|---|
| Move the board | Drag the empty background |
| Zoom in and out | Scroll the mouse wheel |
| See everything | Press **F** |
| Move a card | Drag it |
| Change a card | Click the ✎ on the card |
| Delete a card | Click the 🗑 on the card. An **Undo** button appears for a few seconds. |
| Select several cards | Hold the **middle mouse button** and drag a box around them |
| Add a card on the spot | **Middle-click** the empty board |
| Zoom to one card | **Middle-click** the card |

Every mouse and keyboard control is also listed inside the board: **⚙ Settings**, then **Controls**. That list
includes the 3D viewer, and it changes to match the mouse you pick.

**No middle mouse button?** Laptop touchpads and some mice do not have one. Open **⚙ Settings**, open **Controls** and
choose **No middle button**. Then:

| To do this | Do this |
|---|---|
| Select several cards | Hold **Shift** and drag a box around them |
| Add a card on the spot | **Double-click** the empty board |
| Zoom to one card | Hold **Ctrl** and click the card |
| Grab a card and everything connected after it | **Press and hold** the card, then drag |

The list on the left shows your folders and cards. Click one to show it on the board. Point at an empty folder and a small ✕ appears: click it to delete the folder. The **💡 Hints** button at
the bottom of the board lists more tricks.

## Notes for yourself

Your AIs never read these, so write whatever you like.

- **Comment box:** select some cards and press **C** to draw a labelled box around them.
- **Note on a wire:** click a wire, then **C**.
- **AI comment:** a short note an AI leaves beside a card. Delete it once you have read it.

## Talking instead of typing

Prompt cards have a 🎤 button in **Chrome** and **Edge**. Click it and speak.

Other browsers do not have this feature built in, so the button is hidden there. You can still talk:

- **Windows:** click into a prompt card and press **Win + H**.
- **Mac:** turn on Dictation in System Settings › Keyboard, then press the 🎤 key in a prompt card.
- **Linux:** install Chromium and open the board in it, or use a dictation app such as Speech Note.

## Projects and settings

- **⌂ Home** (top right) lists your projects. **+ New Project** makes another one. Projects never mix.
- **⚙ Settings**, inside a project:
  - **Project name:** rename the project. Afterwards, paste the setup prompts into your AIs again.
  - **Project type:** change what kind of project it is.
  - **Add or remove AIs:** tick the AIs you use. Removing one keeps its cards on your computer, and adding it again
    brings them back.
  - **Setup prompts:** shows the prompts again.
  - **Working with somebody?:** turns Collab on or off. Turning it off keeps its notes and members on your
    computer, and turning it on again brings them back.
  - **Linked folders:** point at a folder of big files (such as 3D models) so the board uses them where they are
    instead of copying them.
  - **Cleanup:** lists pictures and files that no card uses, so you can delete them.
  - **Remove project:** takes the project off the board. Nothing is deleted. Its folder moves to
    `Storyboard/projects/.removed`, and moving it back out of there brings the project back.
  - **Theme** and **Text size.**
  - **Experimental: Sub-agent orchestration.** Off by default. Some AI tools split big jobs between helper AIs. This
    lets you choose which of them writes the cards. It is still being tested, so check the board after a big job.

## If something goes wrong

- **"Python 3 was not found":** install Python from python.org, then run the start file again.
- **"Another program is already using port 8000":** close that program, then run the start file again.
- **A red bar says "The board is not connected":** keep the tab open and run the start file again. The tab reconnects
  by itself and saves what you did.
- **Nothing happens when you run the start file:** make sure you unzipped the folder first. It cannot run from inside
  the ZIP.
- **The AI did not notice your prompt:** say "check the hub" again. Check that you pasted the setup prompt into that AI.

## Keeping your work safe

**The 💾 button** at the top right saves a copy of the open project's cards, connections and notes. Press it whenever
you want one, for example before a big change. The board keeps the last 3 copies: each new one pushes the oldest out.
To go back to one, open **⚙ Settings**, find **Backups** and choose **Restore a backup**. Restoring first saves the
board as it is now, so you can undo it. These copies do not include your pictures, videos or 3D models. If you would rather not think about it, tick
**Also back up by itself, once a day** in the same place. It is off unless you turn it on.

Your projects live in the **`Storyboard/projects`** folder, one folder per project. To back up everything, pictures
included, copy that folder somewhere safe. To move to a new computer, copy the whole Storyboard Hub folder and paste the setup prompts into
your AIs again.

## Passing work from one AI to another

If you use more than one AI, you can ask one to hand a job to another. For example, tell Claude: "send this to
Gemini, I want theme music for this character."

Claude then writes a prompt card on Gemini's tab, in a folder called **From Claude**, and adds a link back to the card
it is about. That way Gemini has the context without you explaining it again. Gemini picks the prompt up the next
time you tell it "check the hub".

An AI only does this when you ask. It never hands work to another AI on its own.

## Reading while you work, and Reference cards

Click a piece of writing on a card and it opens as a page in a panel on the right side of the board. The board next
to it keeps working, so you can read and type a prompt at the same time. Open more pages and each one gets its own
tab at the top of the panel. **⤓ End** jumps to the last lines. **📑 Pages** at the bottom of the board hides the
panel and brings it back. Drag the panel's left edge to make it wider or narrower. A page updates by itself when
its file changes.

Some cards you want in front of you all the time: a list of names, the rules of your world, a style guide. Hover
over the card and press **📌**. That makes it a **Reference card**:

- It stays in the panel, first in the row of tabs, while you work anywhere on that AI's tab.
- Your AI follows it for every prompt on that tab, so you do not have to say "use my name list" each time.

Not sure what to press? **💡 Hints** at the bottom of the board explains the page panel and the 📌 button when
they apply to what is on your screen.

To unpin a card, press **✕** on its tab in the panel, or press 📌 on the card again. The card itself stays on the
board. A Reference card costs no extra AI tokens when its text is written on the card,
because the AI reads the cards on its tab anyway. If the card links a file, the AI reads that file once per chat.

## Listen mode (optional, off by default)

Normally your AI only looks at the board when you say "check the hub". That is the cheapest way to work, so it is
the default.

With **Listen mode** on (**⚙ Settings**, under Experimental), you say "check the hub" once. After that your AI waits.
Type a prompt, press **➤ Send** on it, and the AI picks it up by itself. A 👂 on the AI's tab shows it is listening, and a 💤 shows it is not.
The AI leaves a prompt alone until you press Send, so you can take your time typing.

**Your AI has to stay open.** Listen mode only works while your AI's window (Claude, Codex, Gemini and so on) is
open and listening. The board cannot start your AI for you. If you closed it, nothing picks up your prompt: open it
and say "check the hub" again. A 💤 on its tab, and the words **not listening** on the Send button, mean nobody is
listening. A prompt you send then is not lost: it waits on the board until your AI checks.

**What it costs.** Waiting is free: a small program on your computer does the waiting, not the AI. Each pick-up
costs the same as one "check the hub". If you send nothing for a while, the AI wakes up to wait again, and each of
those costs a little. After about 4 hours with nothing sent it stops listening, and "check the hub" starts it again. While it listens,
your AI's chat window may be busy: press its stop key to talk to it.

## Getting a newer version

The version of your copy is shown at the bottom of **⚙ Settings**. Your projects are never part of a download, and
the updater never touches them. Before it replaces anything it saves a safety copy in `Storyboard/.before-update/`
(the last 3 are kept), and when it is done it checks that your projects are exactly as they were.

Pick the way that suits you. They all run the same updater.

**1. Download and install (version 0.9.3 and newer).** Go to the **All projects** page, open **⚙ Settings**, open
**⬆ Check for an update** and press **⬇ Download and install**. The board fetches the newest version from GitHub,
swaps in the new files and closes itself. Start it again the way you always do. The board only goes online for this
when you press that button.

**2. Pick the zip yourself (version 0.9.1 and newer).** Get the newer zip (on the GitHub page: the green **Code**
button, then **Download ZIP**) and do not unzip it. In the same place in Settings, press **⬆ Choose the zip…** and
pick it. The board swaps in the new files and closes itself.

**3. Let your AI do it (also works when your copy has no Update button yet).** Paste this into the AI you use with the board, and fill in where the zip is:

```text
Update my Storyboard Hub to a newer version. Follow these steps exactly, in order. If any check fails, stop and tell
me what you found. Do not improvise a fix.

Hard rules
- Never create, edit, move, rename or delete anything inside any Storyboard/projects folder. That folder is my work.
- Never delete or move my existing Storyboard Hub folder, and never copy program files by hand. The new version has
  its own updater; you only run it.
- The only things you may delete are the folder you create in step 3 and, with my yes, the zip (steps 7 and 8).
- Do not start or stop the board, and do not edit your instructions file.

Steps
1. OLD = my existing install. Your instructions file has a "## Storyboard Hub" section with a line "The board: <path>".
   That path ends in /Storyboard/projects/<project name>. OLD is the folder that contains that Storyboard folder.
   Check that OLD/Storyboard/server.py, OLD/Storyboard/hub.html and OLD/Storyboard/projects all exist. If you have no
   such section, ask me for the folder.
2. ZIP = the newer Storyboard Hub zip I downloaded: <PUT THE PATH HERE, or delete this and the AI will ask>.
   If the path is missing or the file is not there, ask me. Do not search my disk for it.
3. Unzip ZIP into a NEW, empty folder that is not inside OLD (for example a folder named storyboard-hub-new next to
   the zip; if that name is taken, use another). NEW = the folder in there that contains Storyboard/update.py.
   If there is no Storyboard/update.py, stop: that download cannot update this way.
4. Ask me "Is the board's browser tab closed?" and wait for my yes.
5. Run exactly this (python3, or python on Windows), with the real paths in quotes:
       python3 "NEW/Storyboard/update.py" "OLD" --yes
   If your tool needs my permission to write outside your workspace, ask me for it. Do not work around it.
6. Read the output. Success is a last line that begins UPDATE OK. Show me these lines exactly as printed: Version,
   Program files replaced, Safety copy, Your projects.
   If the last line begins UPDATE FAILED, show me the whole output and stop. The updater has already put every file
   back. Do not retry with other options, and never add --allow-older.
7. Clean up, only if the last line began UPDATE OK. I want one copy of Storyboard Hub on this computer: OLD.
   Delete the folder you created in step 3 (the one you unzipped into, with everything in it) and nothing else.
   Before you delete it, check all three, and if any check fails do not delete anything and tell me:
   a. Its path is not OLD, it is not inside OLD, and OLD is not inside it.
   b. You created it yourself in step 3. It did not exist before.
   c. NEW/Storyboard/projects holds no project folders (a file named .gitkeep is all that may be there).
8. Ask me "Delete the zip too?" and delete it only if I say yes.
9. Tell me: there is now one copy, at OLD; start the board the way I always do. Tell me the updater kept a
   safety copy in OLD/Storyboard/.before-update on purpose. Do not delete that.
```

Two things **not** to do: do not start the board from the newly unzipped folder (it will look empty, because your
projects are in your old folder), and do not delete your old folder.

## Like it?

Storyboard Hub is free and open source. If it saves you time and you feel like saying thanks, you can
[buy me a coffee on Ko-fi](https://ko-fi.com/shinbotz). There is also a small ☕ link at the bottom of ⚙ Settings.
Totally optional: nothing is locked behind it.

## Under the hood

This part is for people who want the technical details. You do not need it to use the board.

| File | What it is |
|---|---|
| `StartWIN.bat`, `StartLIN.sh` | Start files for Windows, and for Mac and Linux |
| `Storyboard/listen.py` | The small program an AI runs to wait for your prompts in Listen mode |
| `Storyboard/update.py` | The updater. The Update button and the AI prompt both run this one file |
| `Storyboard/.before-update/` | Safety copies made before each update (the last 3) |
| `Storyboard/hub.html` | The board itself |
| `Storyboard/server.py` | A small program that saves your work. It only talks to your own computer (`127.0.0.1`, port 8000). |
| `Storyboard/STORYBOARD_SKILL.md` | The instructions every AI follows |
| `Storyboard/rules/` | Extra instructions, one small file per project type. An AI reads only the one for its project. |
| `Storyboard/version.json` | The version number of your copy |
| `Storyboard/BOARD_WRITER.md` | Instructions for the optional helper AI |
| `Storyboard/projects/<Project>/config.json` | The project's tabs and settings |
| `Storyboard/projects/<Project>/<tab>.json` | The cards and wires of one tab |
| `Storyboard/projects/<Project>/<tab>.comments.json` | Your notes on that tab |
| `Storyboard/projects/<Project>/assets/` | Pictures, sounds, videos and 3D models |
| `Storyboard/projects/<Project>/.backups/` | The copies made by the 💾 button |
| `Storyboard/vendor/three/` | three.js, the 3D viewer library (MIT license) |

- **Python:** version 3.7 or newer. Nothing extra to install.
- **Setting up an AI by hand:** copy `STORYBOARD_SKILL.md` and the `rules` folder to where your AI reads instructions, set `STORYBOARD_DIR`
  (the full path of the `Storyboard` folder) and `STORYBOARD_PROJECT` (the project name) at the top, then say
  "check the hub".
- **Tabs** are listed in `config.json`. Each has an `id`, `label`, `role`, `color` and `file`.
- **License:** MIT. See `LICENSE`.
