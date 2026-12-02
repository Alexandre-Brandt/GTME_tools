# Read the documentation in the browser (markserv with our styling)

[markserv](https://github.com/markserv/markserv) shows the project's Markdown files (`documentation/`,
`NextSteps.md`, `CLAUDE.md`, `todo.md` and so on) as web pages and reloads a page each time you save the file.
These steps install it and add our styling on top. Nothing in the repo is changed and nothing is sent anywhere:
the pages are served on your own machine.

## What you get

- **Checked to-do items are greyed out** (`- [x]`), including items in lists with blank lines between them.
- **A `(done/total)` count after each entry in the Contents list**, for example `Next Steps Alexandre (10/53)`.
  It updates when you tick a box and save the file.
- More space between list items (extra for checkbox items), between a checkbox and its text, and above headings.
- A grey background on table header cells (lighter than the page on the dark theme, pale grey on the light theme).
- **Wide tables can use the whole window**: a table with long cells grows past the text column (up to 96% of the
  window width), centred on the page, so it wraps less. Small tables stay where they are.

## Install (once)

You need Node.js and Python 3. Check:

```bash
node -v && npm -v && python3 --version
```

If `node` is missing on a Mac: `brew install node`.

Install markserv. The version is pinned because the patch script edits markserv's own template files:

```bash
npm install -g markserv@1.21.1
```

If npm says `EACCES` / permission denied, don't use `sudo`. Point npm at a folder you own instead, then
repeat the install:

```bash
npm config set prefix ~/.npm-global
export PATH="$HOME/.npm-global/bin:$PATH"   # also add this line to ~/.zshrc
```

Add our styling (run from the repo folder):

```bash
cd ~/dev/GTME_tools
python3 scripts/markserv/patch_markserv.py
```

It prints `patched …` twice. Running it again is safe: it replaces its own block and never adds a second one.

## Use

```bash
cd ~/dev/GTME_tools
markserv .
```

A browser tab opens at `http://localhost:8642` (the next free port if that one is taken) with a list of the
project's files. Click `documentation/`, then a page. Links between pages work.

**Start it from the project root**, not from inside `documentation/`: the pages link to `../NextSteps.md`, which
markserv can only serve if the root is the project folder.

Keep the terminal open while you read. Press `Ctrl+C` to stop it.

After the first patch, or after any later patch, **hard-reload the tab** (`Cmd+Shift+R`) so the browser drops
the old stylesheet.

The page has two controls at the bottom right: a round button that switches theme (dark, light, synthwave,
solarized) and a slider for the page width.

**Started with `npx markserv` instead of a global install?** `npx` keeps its own copy, which the script does not
find by itself. Find it and pass it with `--dir`:

```bash
find ~/.npm/_npx -path '*markserv/lib/templates' -type d
python3 scripts/markserv/patch_markserv.py --dir <the folder it prints>
```

## After updating or reinstalling markserv

A new install brings back the original template files. Run the patch again:

```bash
python3 scripts/markserv/patch_markserv.py
```

## Change the styling

The styling lives in two files next to this README:

| File | What it holds |
|---|---|
| `markserv-extra.css` | All the CSS rules (greying, spacing, table header colour, count colour). |
| `markserv-extra.html` | The small script that adds the `(done/total)` counts. |

Edit one of them, run `python3 scripts/markserv/patch_markserv.py` again, restart `markserv`, hard-reload.
Common tweaks in `markserv-extra.css`:

- How faint checked items are: `opacity: 0.6` (lower = fainter, `1` = off).
- Space between checkbox items: `margin-top: 1.1em`. Space above headings: `margin-top: 2.5rem`.
- Table header colours: the two `background-color` values near the end.
- How wide tables may grow: `max-width: 96vw` in the *Wide tables* rule (`100%` = keep them in the text column).

## Remove our styling

```bash
python3 scripts/markserv/patch_markserv.py --restore
```

This puts back the original files, which the first patch saved as `*.orig` next to them.

## Good to know

- **The counts only show in a file with a Contents list** (none of this project's files has one yet). They need this
  layout: a bold `**Contents**` line followed by a bullet list of
  links to the headings (`[Title](#heading-link)`). Headings starting with `Next Steps ` count everything up to
  the next `Next Steps ` heading. Any other heading counts up to the next heading of the same or a higher level.
- **Heading links:** keep dashes, dots and other special characters out of headings you link from Contents.
  markserv builds the link from the heading text a little differently from GitHub, so such links can break.
- **Browser:** the greying uses the CSS `:has()` selector: Chrome 105+, Safari 15.4+ or Firefox 121+.
- **Only the markserv view changes.** VS Code's preview and GitHub show the file without our styling or counts.
- The patch marks its block in markserv's files as `clay-markserv-custom`, a name kept from the project this
  folder was copied from. Don't rename it: the script finds and replaces its old block by that name.
- **Windows:** the same commands work in PowerShell; use `py` instead of `python3` and `cd` to your clone.
