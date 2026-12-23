# Checks

## Run

Once per project being checked:

```
npm i -D playwright && npx playwright install chromium
node scripts/scrollshot.mjs --url http://localhost:5173 --out shots
```

On a phone-only setup such as Termux, do not force the Chromium install. Report the visual check as INCONCLUSIVE, name the missing piece, and hand over the command for a desktop or cloud workspace.

## Checkpoints

Screenshots at 0, 25, 50, 75 and 100 percent of page scroll, on desktop 1440 by 900 and phone 390 by 844. Ten shots. Open and look at every one.

## Report format

```
verdict: PASS | FAIL | INCONCLUSIVE
url: ...
desktop: 0 ok, 25 ok, 50 FAIL type over busy frame, 75 ok, 100 ok
phone: 0 ok, 25 ok, 50 ok, 75 WARN sideways scroll 12px, 100 ok
errors: console errors listed, or none
sideways scroll: px per checkpoint, or none
fonts: loaded, or fallback seen at checkpoint X
video and hotlinks: local, or hotlinked assets listed
pinned stage: moved between checkpoints, or WARN stopped between 50 and 75
fixes made: ...
not checked: ...
```

## Rules

- A pinned stage that stops moving between checkpoints is a warning to explain, not an automatic fail. Holds are intentional. An unexplained stop is a fail.
- Fix everything blocking and everything that fails at a checkpoint, then shoot once more.
- Fix the three worst breaks from the house style. Leave the rest listed, because endless polish delays shipping.
- If screenshots cannot be taken, verdict is INCONCLUSIVE. Never PASS on a check that never ran.
