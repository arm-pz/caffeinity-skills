# Search syntax: Gmail and Outlook

Operators drift as clients update. If the user says a string returned nothing or the wrong mail, believe them, simplify the string, and check the client's current help page rather than insisting.

## Gmail

| Purpose | Operator | Example |
| --- | --- | --- |
| Sender / domain | `from:` | `from:@linkedin.com` |
| Tab category | `category:` | `category:promotions`, `category:social`, `category:updates`, `category:forums` |
| Age | `older_than:` / `newer_than:` (d, m, y) | `older_than:1y` |
| Date range | `before:` / `after:` (YYYY/MM/DD) | `before:2026/01/01` |
| Read state | `is:unread` / `is:read` | `is:unread older_than:6m` |
| Mailing-list mail | `list:` | `list:news.example.com` |
| Location | `in:inbox`, `label:` | `in:inbox -label:keep` |
| Exclude | `-` | `-is:starred -is:important` |
| Group / alternatives | `{ }` or `OR`, `( )` | `{from:a.com from:b.com}` |
| Words | quoted phrase | `"unsubscribe"` |
| Size | `larger:` | `larger:10M` |

Purge strings start broad and end with guards: `category:promotions older_than:3m -is:starred -is:important`.

To act on more than one page, select the page, then use "Select all conversations that match this search". Without that step only 50 are affected.

**Filters** run on incoming mail only. Age and read-state operators (`older_than`, `is:unread`) belong in searches, not filter rules. A filter can also be applied to existing matching mail once, when it is created.

Trash keeps mail for 30 days. Archive (remove from inbox) is the safer default for anything with any chance of being needed.

## Outlook (new Outlook, Outlook on the web, classic desktop)

| Purpose | Syntax | Example |
| --- | --- | --- |
| Sender | `from:` | `from:linkedin.com` |
| Subject | `subject:` | `subject:receipt` |
| Date | `received:` with comparisons | `received:<1/1/2026` |
| Read state | `isread:` | `isread:no` |
| Attachments | `hasattachments:` | `hasattachments:yes` |
| Category | `category:` | `category:newsletter` |
| Combine / exclude | `AND`, `OR`, `NOT` in capitals | `from:linkedin.com AND received:<1/1/2026` |

Date format follows the user's regional setting (day/month in India and the UAE). Ask, or write the date unambiguously and tell them to check.

Outlook has its own built-in **Sweep** (delete all from sender, keep latest, move older than 10 days). Point Outlook users to it for per-sender purges. It is the fastest route there.

Persistent sorting in Outlook is done with **Rules**, not search strings. Write pass 5 output as rule steps (condition, action, exceptions), not operators.

## Mistakes that select the wrong mail

- `from:paypal` also matches personal mail that mentions PayPal in the sender name. Prefer the full domain.
- `"unsubscribe"` catches almost every newsletter and also real replies that quote one. Pair it with `category:` or `older_than:`.
- Missing guards: always add `-is:starred` (Gmail) or exclude flagged mail (Outlook) to purge strings.
- Lower-case `or` and `and` are read as words, not operators.
