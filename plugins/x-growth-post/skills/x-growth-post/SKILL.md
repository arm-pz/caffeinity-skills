---
name: x-growth-post
description: >-
  Drafts an X (Twitter) growth post for a developer promoting an open-source
  project: a link-free main post plus the first reply that carries the GitHub
  link. Use when someone wants a post or reply to get stars for a repo, asks
  to draft something for X or Twitter about their project, or pastes a concept
  to promote, even if they never say "growth". Not for multi-platform packs,
  calendars or full threads (use platform-content), sales pages and ads (use
  sales-copy), rewriting prose they already wrote (use wordsmith), or GitHub
  README and listing setup (use findable). Only drafts: it never posts,
  replies, likes, follows or sends DMs.
version: 1.0.0
---

# x-growth-post

A growth post ships as a package: the main post and the first reply, together.
The post names a pain the reader already feels, says what works instead, proves
it with a fact, and points at the reply. The reply holds the repo link. The
human presses Post. This skill only writes the draft.

The repo URL is an input. The worked example uses Skillsmith,
`https://github.com/arm-pz/caffeinity-skills`. Do not reuse that URL, or its
proof line, for anyone else's project.

## Ground rules

- **Package.** The main post and the first reply go out together. A post with no reply is unfinished.
- **Shape.** Hook (a pain the reader recognizes) → reframe (what works instead) → proof (a concrete fact) → a call to action that points at the first reply.
- **Link in the reply.** The main post stays link-free for reach. The GitHub URL goes in the first reply, where a reader can star the repo. No `npx` and no install command in the post or the reply.
- **Voice.** Plain, technical, first person. No hype, no engagement bait ("comment YES", "like if you agree"), no spam. No emoji or hashtags unless the author's own posts use them. When you can see their replies, match that style: length, punctuation, and whether they greet people. Never draft a batch of replies to other accounts.
- **Proof you can stand behind.** A number comes from the user or from a count you just made and can point at. Otherwise write `[count — supply this]`. Never invent a star count, a download count, or a result.
- **Every original post has a next step.** A bare observation does not ship. It needs a concrete link or a next step. In this package the next step is the reply.
- **Drafts only.** Do not post, reply, repost, quote, like, follow, DM, or schedule. Do not call the X API or any tool that does those. If they say "post it" or "reply this to these accounts", hand back the one draft and stop.

## Procedure

1. **Inputs.** Ask once, in one message, for anything missing: the repo URL, the reader, the pain they already feel, one proof you can check, and a few of the author's recent posts if they have them. If they say go, state the assumptions you used. Leave a missing proof as `[count — supply this]`.
2. **Voice.** If their posts or replies are in the conversation or the repo, match them. If they are not, say so and use the default voice above.
3. **Roast, then revise, then show.** Before any draft the human sees, write three lines:
   - **Pivot:** a turn the post makes that the proof does not earn. Write "none" when the post stays on one point.
   - **Next step:** what the reader can do after the last line. When the answer is nothing, the reply is missing.
   - **Ad-slot:** a product name, repo, or install command bolted onto a sentence it does not follow from. Write "none" when the mention is earned by the proof.
   Rewrite until those three are clean. Show the three lines, then only the revised package.
4. **Write the package.** Main post, then first reply. Count the characters you will paste, including line breaks and not a trailing newline. Each part must be 280 or fewer.
5. **Run the checklist.** Fix every miss. Then stop. Tell them they press Post.

## Pre-ship checklist

- [ ] The package has a main post and a first reply
- [ ] Each part is 280 characters or fewer
- [ ] The only link is the repo URL, and it is in the first reply
- [ ] Every number was supplied by the user or counted from a source you can name
- [ ] The main post's call to action points at the first reply
- [ ] No `npx` or install command in the post or the reply
- [ ] No emoji, hashtag, or engagement bait unless their posts already use them
- [ ] Nothing was posted, replied, liked, followed, or DMed

## Good example

Skillsmith. The proof line was counted from this repo's bundled skill list when
the example was written (72 skills, so "70+ skills so far" was true). Recount
before you reuse it.

**Pivot:** none. The post stays on lost prompts, then a file the agent can load.

**Next step:** the reply. Without it the reader has nowhere to go.

**Ad-slot:** an earlier line said "Try Skillsmith." The name did not follow from the pain. It was cut. The URL in the reply is the mention the proof earns.

MAIN (212)

```
I kept pasting the same agent prompts, then lost them a week later.

One markdown file per workflow fixed that. The agent matches the description and loads the file.

70+ skills so far.

The link is in the reply.
```

REPLY (53)

```
The repo: https://github.com/arm-pz/caffeinity-skills
```

## Bad example

Do not ship this. The post ends in an unrelated install command.

```
Agent skills are the future.

npx skills add arm-pz/caffeinity-skills
```

It fails the checklist: the install command is in the post, and it does not follow from the sentence above it (an ad-slot); there is no felt pain, no reframe, and no true proof; there is no first reply; "the future" is hype. A post that is only "Most developer marketing is a feature list." fails the same way a bare observation fails: no link and no next step.

## Report

Lead with the three roast lines, then the package, then the character count of each part and any checklist miss you fixed. End with one line: they press Post.

`references/trigger-cases.md` holds the trigger cases; open it when tuning this description.
