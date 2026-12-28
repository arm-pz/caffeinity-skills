# Citation overlap, outreach sheet and rerun

Open at step 9. The ledger explains one lost question at a time. This looks across all of them: which outside pages keep getting cited, which could add you, and what changed after a fix.

Idea from a citation outreach post by CrowdReply ([@CrowdReply_io](https://x.com/CrowdReply_io)). The scoring, filter reasons, disclosure rules and rerun comparison are this skill's own.

## The citation log (`aeo/citations.json`)

`examples/citations.example.json` is a filled sample (fictional companies and URLs).

- `runs`: one entry per saved answer, with `id` (the same question ID as the ledger), `engine`, `run`, `own_status` (`recommended | cited | mentioned | absent`) and `cited` (every cited URL). An answer that cited nothing gets an empty list; do not drop it, it counts in the totals.
- `pages`: one entry per cited page you reviewed.

| Field | Value |
| --- | --- |
| `url`, `owner` | owner is `competitor`, `publisher`, `community`, `directory` or `own-site` |
| `opened` | `true`, or `false` with a `reason` |
| `names_us`, `names_competitors` | what the opened page says: true or false, and a list |
| `accepts_additions` | `yes`, `no` or `unknown`. `yes` needs a sign on the page: a submission form, an update note, a contact line |
| `paid` | optional, `true` if getting listed costs money |
| `contact` | optional `{"name", "found_at"}`; `found_at` is the public page that shows the contact |
| `section` | optional, the exact table, heading or list where you belong |
| `pitch` | optional draft text |

Leave out questions classed `not-a-fit`. Use 3 or more runs per question and engine; the script warns below that.

## 1. Overlap

`python3 scripts/citations.py overlap aeo/citations.json -o aeo/overlap.md`

Pages rank by **steady** questions first, then by all questions citing them, then by runs. Steady means that on one engine, with 3 or more runs, at least half the runs cited the page. A page cited once in one run is a sample, not a target. URLs that differ only by scheme, `www`, trailing slash, fragment or tracking tags count as one page.

## 2. Filter

The same report gives every page a verdict. Rejected, each with its reason: not reviewed, could not open, our own, a competitor's, a community thread, a homepage, already names us, names no competitor, closed to additions.

Community threads are never pitched. Someone from the company can join one under their own name when they can help.

## 3. Outreach sheet

`python3 scripts/citations.py outreach aeo/citations.json -o aeo/outreach.md`

For each kept page, starting at the top, fill in `contact`, `section` and `pitch`:

- **Contact**: only what the publication shows publicly, with the page it came from. Never guess an email address from a pattern. Not found is a valid answer.
- **Section**: quote the heading or table. If you cannot name where you belong, the page is probably not a fit.
- **Pitch**: say who is writing and that they work at the company. Name the section, give one checkable fact with a link, and make one request. Do not claim to be a neutral reader, invent customers or results, or offer payment for an undisclosed mention.
- **Paid placements** are marked in the sheet. They must be disclosed as sponsored.

The sheet is drafts. This skill never sends them; the user reviews and sends each one.

## 4. Rerun

After a fix ships or a page adds you, sample the same question IDs on the same engines with the same number of runs. Save a new file, keep the old one, and re-open the pages so `names_us` is current:

`python3 scripts/citations.py compare aeo/citations-before.json aeo/citations-after.json -o aeo/compare.md`

- Questions or engines in only one file are listed as not compared.
- "Every run flipped" means never to always, or always to never, with 3 or more runs each side. Everything else is labelled as possible run-to-run variation.
- Neither label shows what caused the change. Report the counts, not "the outreach worked".
