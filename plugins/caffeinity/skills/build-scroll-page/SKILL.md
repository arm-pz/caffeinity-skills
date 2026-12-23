---
name: build-scroll-page
description: >-
  Builds a scroll-driven landing page, hero, portfolio or storefront with one scroll moment (camera move, layers parting, route drawing itself, frame-sequence film, sideways reel), starting from an original pattern, rebranding it, and checking screenshots at 0, 25, 50, 75 and 100 percent on desktop and phone. Also writes a full-source handoff prompt for Lovable, Bolt, v0 or Cursor. Use whenever the user asks for a landing page where scrolling moves a scene, a hero that feels less like a template, scrollytelling, parallax, or a scroll animation, even if they never say scroll. Not for general site prompts (site-prompt), local business detail pages (local-business-site), or copy only (sales-copy).
---

# build-scroll-page

Most AI-built pages scroll like a document, sections stacked and fading in. This skill builds a page with **one moment the scroll performs**, starting from an original pattern in this skill, getting that pattern running first, making it the user's own, and checking it all the way down the scroll.

Read in this order, and only what the step needs: this file, then `references/patterns-index.md` to choose, then `references/house-style.md` before you change the look, then `references/checks.md` when you check, then `references/handoff.md` only if the user wants a prompt for another builder instead of code.

## 1. Settle the brief

Decide quickly and say what you decided in one line, because a round of questions costs more than a stated assumption the user can correct.

- **Who and what**: the business or person, and the visitor the page has to win.
- **The scroll moment**, in one sentence. Example: scrolling flies the camera from the shopfront to the watch on the counter. If the brief has none, propose one.
- **Mood** in three words.
- **Where it goes**: an existing project means build inside it in its stack. No project and Node available means a new Vite and React project. No build step or no Node means one self-contained `index.html` from the patterns. A prompt for another builder means follow `references/handoff.md` instead of building.
- **Scope**: a full page unless they asked for a hero or a single section.

Ask only for what you cannot invent and cannot go on without, such as the real name of a real business. Never invent a real company's prices, reviews or customer numbers. Use a marked placeholder, because invented facts ship.

## 2. Choose the pattern

Open `references/patterns-index.md` and choose by scroll moment and shape, because subject matter matters least. A jewellery film and a watch film are the same pattern.

Tell the user in one line which pattern you are starting from and why, then keep going. If none fits, say so and hand off: a general site prompt goes to site-prompt, a local business page with services and prices goes to local-business-site, copy only goes to sales-copy.

## 3. Get the base running first

Build the pattern exactly as written before you rebrand it, because anything that breaks afterwards is then clearly a change you made.

- Scaffold, write the files, put assets in `public/` or beside `index.html`, install, run. The build must be clean before you change the look.
- Keep a single scroll loop. If the project already runs Lenis or its own loop, drive the sections from that one, because two loops fight.
- In Next.js, scroll components are client components. On Tailwind v3, move theme tokens into the config or scope the CSS to the section.
- Look at the base once before changing anything. A quick checkpoint run or a browser view is enough at this stage.

## 4. Make it theirs

Keep the structure, the scroll moment, the timing and the level of detail. Change everything that makes it someone else's page.

- **Words**: rewrite the content completely. Headline, sub, nav, calls to action, cards, footer. Specific beats clever: a number with a unit, a real place, a real promise. Keep the content file's keys and shapes, because the components read them.
- **Look**: palette and fonts in their one block, following `references/house-style.md`. One accent, a tinted ground, the type ranges, the house curves.
- **Media**, in this order: the user's own photos or footage, then generated media in both a landscape and a portrait cut, then the pattern's stand-in assets named plainly as stand-ins, then a type-led page. Never grey boxes where media should be, because grey boxes read as unfinished.
- **Beats**: if new media has different moments, rewrite the windows and beats for it. Keep everything the pattern calls load-bearing.
- **Cut** sections the brief does not need. Do not add sections it did not ask for.

## 5. Check it down the whole scroll

Follow `references/checks.md`: run `scripts/scrollshot.mjs`, open and look at every checkpoint on desktop and phone, fix everything blocking and everything that fails at a checkpoint, then shoot once more.

If you cannot take screenshots, say the visual check is INCONCLUSIVE and name why. Never claim a visual check you did not do, because a good first screen hides a broken scroll scene.

## 6. Hand over

- Where the files are and how to run them.
- Three shots if you took them: the top on desktop, the desktop checkpoint where the scroll moment peaks, and one phone shot.
- Two lines: the pattern you started from, and what you changed.
- What to replace before shipping: stand-in media, placeholder facts, and any form with no backend behind it.

## Other requests

- **Make my page better**: run the checkpoint script on it first. Find its scroll moment, or the lack of one. Rebuild the weakest part around one pattern, and show before and after.
- **Add a section**: reuse the page's tokens and type. One pattern per section, because two scroll moments in one section cancel out.
- **Prompt instead of code**: follow `references/handoff.md` and embed the full source, because a description of the pattern will not rebuild it.

## Files

- `references/patterns-index.md`: read to choose a pattern and to get its working code.
- `references/house-style.md`: read before you change palette, type or motion.
- `references/checks.md`: read when you check, for the checkpoint list and report format.
- `references/handoff.md`: read only for a prompt for Lovable, Bolt, v0, Cursor or Windsurf.
- `scripts/scrollshot.mjs`: run at check time. Needs Playwright in the project being checked.
