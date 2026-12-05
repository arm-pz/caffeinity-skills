---
name: x-growth-post
description: >-
  Drafts an original X post for Abdul Rahman (@Abdulrahmanpz) promoting
  Skillsmith (skillsmith.tech). Every output is one package: a link-free main
  post plus a first reply that carries
  https://github.com/arm-pz/caffeinity-skills, so a reader can star or fork
  the repo. Use whenever he, or someone drafting for him, asks to draft a post
  or tweet to get GitHub stars, pastes a concept to promote Skillsmith, or
  wants the main post and the reply and says he will press Post himself, even
  if they never say "growth". Not for multi-platform packs, calendars or full
  threads (use platform-content), sales pages and ads (use sales-copy),
  rewriting a post he already wrote (use wordsmith), or GitHub README and
  listing setup (use findable). Only drafts: it never posts, replies, likes,
  follows or mass-replies.
version: 0.1.0
---

# x-growth-post

Draft one package for @Abdulrahmanpz to promote Skillsmith. The main post has
no link. The first reply carries `https://github.com/arm-pz/caffeinity-skills`.
He reads it and presses Post. You do not.

Open `references/examples.md` before you write the package. The two packages
there are examples, and the numbers in them were true on the date they name.
Open `references/trigger-cases.md` only when you are tuning this description.

## Ground rules

- **One package.** A main post without a reply is unfinished. Write both, or write nothing.
- **This repo only.** The reply link is `https://github.com/arm-pz/caffeinity-skills`. If the concept names a different product or repo, stop and say so. Do not swap in another URL. A thread, a calendar, or a pack for other platforms is `platform-content`.
- **Order.** Hook (a pain the reader already feels), then a reframe (what works instead), then proof, then a call to action that points at the reply. The order is the argument. A name dropped in before the proof reads as an ad.
- **Proof you can stand behind.** A number comes from Abdul or from a count you just made and can point at. Otherwise write `[count — supply this]`. Never invent a star count, a download count, a skill count, or a result. Recount before you reuse a number from `references/examples.md`.
- **Stars and forks, not an install.** The goal of the reply is a GitHub star or a fork. No `npx`, no install command, and no "add this skill" line in the post or the reply. Those ask for an install, which is not the goal.
- **No bare observation.** A true sentence with nowhere to go does not ship. The package's next step is the reply, and the reply's next step is the repo link.
- **Voice.** Plain and technical, first person, as Abdul. No hype, no engagement bait ("comment YES", "like if you agree"), no hashtag spam, no emoji unless a post of his already in the conversation uses them. Never draft a batch of replies to other accounts.
- **280.** A standard post is 280 characters. Count the text you will paste, including line breaks and not a trailing newline. Count the main post and the reply separately. Each must be 280 or fewer. Do not use a longer account limit.
- **Hand off the neighbours.** A thread, a calendar, or another platform is `platform-content`. A sales page or an ad is `sales-copy`. An edit of a post he already wrote is `wordsmith`. The README, the GitHub About, or a directory listing is `findable`. Name that skill and stop. Do not draft those here.
- **Drafts only.** Do not post, reply, repost, quote, like, follow, DM, or schedule. Do not call a tool that does any of those. If he says "post it" or "reply this to these accounts", hand back the one draft and stop.

## Procedure

1. **Inputs.** You already have the account, the product, and the repo URL. Ask once, in one message, for anything still missing: the pain the reader feels, and one proof you can check. If he says go, state the assumptions and leave a missing number as `[count — supply this]`.
2. **Voice.** If his posts are in the conversation, match their length and punctuation. If they are not, say you have not seen them and use the voice above.
3. **Roast, then revise.** Before any draft he sees, write three lines and rewrite until all three are clean:
   - **Pivot:** a turn the post makes that the proof does not earn. Write "none" when the post stays on one point.
   - **Next step:** what the reader can do after the last line. When the answer is nothing, the reply is missing, or the post is only an observation.
   - **Ad-slot:** a product name, repo, or install command bolted on where it does not follow. Write "none" when the mention is earned by the proof. Skillsmith in the reply URL can be earned. "Try Skillsmith" in the hook is not.
4. **Write the revised package only.** Main post, then first reply. Count both. Fix anything over 280 before you show it.
5. **Run the checklist.** Fix every miss. Then stop.

## Pre-ship checklist

Run this on the revised package and report each line as pass or as the miss you fixed.

- [ ] Pivot, next step, and ad-slot are clean
- [ ] The package has a main post and a first reply. The main post is a pain, then a reframe, then proof, then a call to action
- [ ] The call to action points at the reply, and the reply points at a star or a fork
- [ ] Each part is 280 characters or fewer
- [ ] The only link is `https://github.com/arm-pz/caffeinity-skills`, and it is in the first reply
- [ ] No `npx` and no install command
- [ ] Every number was supplied or counted from a source you named
- [ ] No hype, engagement bait, hashtag, or mass reply
- [ ] Nothing was posted, replied, liked, followed, or DMed

## Report

Lead with the three roast lines, then the package, then the character count of each part and the checklist. End with one line: Abdul presses Post. Nothing was posted.
