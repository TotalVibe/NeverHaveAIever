# Never Have AI ever

A swipe-based party game for choosing the next kind of “Never Have I Ever” prompt. Play with a group, pick a topic with a swipe or tap, and react with **Done It!** when a prompt applies to you.

## How to play

1. Open the game and answer the 18+ question on the first card. The first time you play, a **Yes** shuffles the deck and shows the intro card; the answer is remembered on the device.
2. Swipe the card toward a category, tap one of the emoji buttons, or use an arrow key to choose the topic for the next prompt.
3. Tap **Done It!** if you have done what the card describes. Each card only counts once, even if you undo it.
4. Keep playing: a level-up card appears after **15 card swipes or 7 Done It! responses**, whichever happens first. After accepting a level-up, both counters reset and progression starts again toward the next intensity.
5. On the level-up card, swipe right or choose **Yes** to advance the intensity; the next prompt comes from the newly selected spicy level. Swipe left or choose **No** to keep the current intensity.

The three spicy intensities are **Cheeky**, **Spicy**, and **Unhinged**. Leveling up is offered at each stage until Unhinged. Undo can restore the level-up card after accepting a change; **Restart** starts a fresh round at Cheeky.

Cheeky prompts and dares avoid kissing, sexual topics, and adult themes. Spicy keeps the existing mix. Unhinged always offers one sexual dare, one chaotic dare, and one non-sexual safe dare to choose from.

Every visit starts on **Cheeky**. The intensity isn't saved between visits, so changes last only for the current session.

In **Shots & Dares**, a level-up card appears after three completed rounds. Choose to move up or stay at the current intensity; the offer returns after three more rounds if you stay. It stops at **Unhinged**.

## Age confirmation

The game contains sexual, drug, and violence themes written for adults. On the first visit, the first card asks **Are you 18 or older?**

- **Yes** saves a flag in the browser's local storage, so the question isn't asked again on that device.
- **No** shows a message and locks the game until the page is reloaded.

Clearing the site's data, using a private window, or switching browsers asks the question again.

## Categories

| Direction | Category | Prompts |
| --- | --- | --- |
| Up | Spicy | Dating secrets, romantic fails, guilty pleasures, and intimate truths |
| Left | Cringe | Awkward moments, embarrassing stories, and funny fails |
| Right | Party | Nightlife, drinking, wild nights out, and adventures |
| Down | Wholesome | Childhood memories, daily habits, food quirks, and relatable moments |

## Controls

- **Swipe or drag** the card toward one of the four category buttons.
- **Tap** an emoji button to choose that category immediately.
- **Arrow keys** select Up/Spicy, Left/Cringe, Right/Party, or Down/Wholesome.
- **Spacebar** chooses a random category.
- **Z** undoes the previous card.
- **M** toggles sound.
- **Restart** resets the round and intensity to Cheeky.

While a game is active, supported browsers keep the screen awake. The wake lock is released when you return to the game selector and reacquired when you return to the tab.

The **Customize** screen lets you choose an intensity and tick who is playing. The six audience chips resolve to groups: Mostly men is **boys**, Mostly women is **girls**, and LGBTQ+ next to one of them turns that into **gays** or **lesbians**. Couples, Family, and Coworkers are topics. Picks that make no sense together (both gender chips, or LGBTQ+ with no gender chip) count as nothing picked, so the rest of the picks decide. Each prompt in the sheet says which groups it suits, and the game never shows a prompt that doesn't suit the group. This runs locally and is not AI. The "Describe your group" box is a placeholder for now and doesn't change anything. Your selections are not saved or sent anywhere, and the intensity changes the spicy question pool for the current session only.

## Run locally

The game is a static web app with JavaScript modules. Serve the project directory locally, for example:

```bash
python3 -m http.server 3000
```

Then open <http://localhost:3000> in a browser.

## Managing prompts in Google Sheets

The prompt bank lives in the [game content sheet](https://docs.google.com/spreadsheets/d/1dWzE_-l4m1GKSitoKVYqiNGwAW85TZj774YvJkSQe6o/edit?usp=sharing). The columns, in this exact order, are:

`type`, `category`, `level`, `tier`, `text`, `emoji`, `boys`, `girls`, `lesbians`, `gays`, `couples`, `families`, `coworkers`

The last seven columns are checkboxes (select the cells, then **Insert → Checkbox**). Use one row per prompt:

- Questions use `type=question` and the category `spicy`, `cringe`, `party`, or `wholesome`. Spicy questions also need a `level` of `cheeky`, `spicy`, or `unhinged`; leave `level` blank for the other question categories.
- Dares use `type=dare` and a `level` of `cheeky`, `spicy`, or `unhinged`. Leave `category` blank: dares have no categories.
- Unhinged dares also need a `tier` of `sexual`, `chaotic`, or `safe`. Leave `tier` blank for other rows. Keep several dares in each Unhinged tier.
- Put the prompt sentence in `text`; `emoji` is optional.
- **Tick no box and the prompt is for everyone.** Tick boxes and the prompt is shown to a group that matches **any** of the ticks:
  - **Identity boxes** (`boys`, `girls`, `lesbians`, `gays`) say who the prompt is written for. Tick every identity that can play it. Anything that names a body part or an identity needs one; a "cock" prompt gets `boys`, `girls`, and `gays`, a "pussy" prompt gets `girls`, `boys`, and `lesbians`.
  - **Topic boxes** (`couples`, `families`, `coworkers`) say which situation the prompt belongs to. "Forgot to take the kids to school" gets only `families`, so it appears only when Family is picked.
  - Mix them to widen a prompt: "hooked up with my boss" ticked `coworkers`, `boys`, and `girls` reaches any Coworkers group and any boys or girls group, but never lesbians or gays on their own.
- Cheeky stays vanilla: no sex, kissing, or explicit words, at any group.
- Groups with a topic or identity picked see their prompts about three times as often as everyday prompts.

Before pasting a new version into the sheet, run the checker. It validates every rule above, flags explicit prompts that have no identity ticked, and shows how many prompts each group would see at each intensity:

```bash
python3 tools/check_content_bank.py bank.csv        # a CSV export
python3 tools/check_content_bank.py --live          # the live sheet
```

Protect the sheet from typos with dropdowns (Data → Data validation → Add rule → Dropdown, "Reject the input", blank allowed), one rule per column from row 2 down:

| Column | Dropdown values |
| --- | --- |
| `type` (A) | `question`, `dare` |
| `category` (B) | `spicy`, `cringe`, `party`, `wholesome` (leave blank on dares) |
| `level` (C) | `cheeky`, `spicy`, `unhinged` |
| `tier` (D) | `sexual`, `chaotic`, `safe` |

A single mistyped cell makes the game ignore the whole sheet and use its bundled prompts, so run the checker after editing. Other helpers:

```bash
python3 tools/backup_content_bank.py                                        # dated copy of the live sheet in design/backups/
python3 tools/suggest_tick_changes.py --live design/tick-suggestions.csv    # rows whose ticks look wider/narrower than the wording needs
```

`tools/migrate_content_bank.py` converted the earlier tag-based sheet to this format; the old `tags` format is still read, so the app keeps working until the sheet is switched over.


The app reads the sheet as a public CSV at startup. Set the sheet's general access to **Anyone with the link — Viewer**; the prompt content will then be publicly readable, as it is in the game. New edits appear the next time the game loads. If the sheet cannot be fetched or its rows are incomplete or invalid, the game logs the issue and uses its bundled prompt bank instead. `content-source.js` contains the CSV URL if the sheet ever needs to be changed.

## Project layout

- `index.html`, `style.css`, `app.js`: the game. It's a static app with no build step.
- `questions.js`: question banks for each category and intensity. Each question can carry its own emoji, which becomes the card's background watermark.
- `content-bank.csv`: the original six-column prompt bank (old format, kept for reference). The current format is `design/migrated-content-bank.csv`.
- `content-source.js`: Google Sheets CSV loader, schema validation, group-checkbox parsing, and bundled-data fallback.
- `prompt-matching.js`: turns the Customize chips into groups and decides which prompts each group may see.
- `tools/check_content_bank.py`, `tools/migrate_content_bank.py`: sheet checker and the one-off migration from the tag format.
- `sound.js`, `confetti.js`: sound effects and the confetti burst.
- `privacy.html`: the privacy page.
- `images/`: reaction and decoration images.
- `manifest.json`, `sw.js`, icon files: installable app support.
- `tools/compress_images.py`: optional image compression. It backs up the originals to `images_backup/`, which is git-ignored.
