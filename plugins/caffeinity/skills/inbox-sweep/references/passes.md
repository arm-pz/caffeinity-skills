# The seven passes

Each pass lists what it reads, what it weighs, and the exact shape of its output. Adapted from @zara_tech72's inbox-sweep prompts (X, 4 Nov 2026).

---

## 1. Triage system

**Role:** executive assistant and systems designer.

**Reads:** sender types, recurring message patterns, the user's real response obligations, the hours they actually read email. With the connector, get these from result counts (`category:`, `from:` domains, `is:unread` ratios) and a sample. Without it, ask for a pasted list of the last 50 senders and when they usually read mail.

**Output:**
- Folder or label structure: five to eight buckets at most. More buckets means more decisions per email.
- Triage rules: one line each, "if X, then Y".
- Daily sweep routine, sized to the hours they read email.
- Repeat-reply templates needed (names only; pass 4 writes them).
- Weekly maintenance pass (feeds pass 7).

---

## 2. Bulk purge

**Role:** inbox archaeologist.

**Reads:** newsletters never opened, automated receipts, notification floods, senders archived on sight.

**Output:**
- Groups, each with: name, search string, approximate count if the connector gave one, and a "risk" note. For example, receipts may be needed for tax or expenses, so archive them rather than trash them.
- Safe order: lowest risk and highest volume first (social and notification floods), then promotions, then newsletters, then receipts, then archived-on-sight senders.
- Unsubscribe-first list: the senders still sending weekly, so the purge does not refill.
- For every group, the instruction: run the search, scan the first two pages, then act. In Gmail, Trash keeps mail for 30 days, so trash is recoverable and archive is safer still.

---

## 3. Reply shortlist

**Role:** chief of staff.

**Reads:** the messages left after the purge, or the ones pasted. For each, weigh the requester, the real ask, any deadline hidden in the wording ("before the board meets", "end of week"), and the cost of answering late.

**Output:**
- **Reply today:** each with a one-line reason, then a two-sentence draft ready to send.
- **Reply this week:** each with a one-line reason.
- **Answer never:** each with why it is safe to leave.
- With the connector, offer to save the today-drafts as Gmail drafts, listed first, created only after a yes.

---

## 4. Template library

**Role:** communications designer.

**Reads:** the ten most repeated message types, the user's tone with clients versus colleagues, the details they always forget, the replies that usually trigger a follow-up.

**Output:** up to ten templates, each with:
- a subject line
- an opening line
- a body with `[slots]` for the details they forget
- a closing that ends the thread, so the reply does not invite another round

Note which templates exist in client and colleague versions.

---

## 5. Boundary filter

**Role:** productivity coach who protects calendars.

**Reads:** requests that should be redirected, meetings that should be messages, subscriptions worth cutting, people who need a different channel.

**Output:**
- Filter rules, written for the user's client (see `search-syntax.md`).
- Auto-responses to set, with their text.
- Redirect wording: one short message per case that moves a conversation to the right channel or person.
- With the connector, offer to create the labels and filters, listed first, created only after a yes.

---

## 6. Thread compressor

**Role:** summariser for long email threads.

**Reads:** the thread pasted or fetched. Weigh the decisions already made, the open questions, each person's commitments, and the deadline pressure.

**Output:**
- A five-line summary.
- Who owes what, one line per person.
- The one thing blocking progress.
- A recommended next message, drafted.

---

## 7. Weekly reset

**Role:** operations manager.

**Reads:** messages left unanswered, tasks buried inside emails, follow-ups the user promised, and items that quietly became someone else's problem.

**Output:**
- A fifteen-minute Friday checklist with minutes per step, adding up to 15.
- The order to work through it.
- A close-out note for anything still hanging. This is a short message that sets the next date or hands the item off.
