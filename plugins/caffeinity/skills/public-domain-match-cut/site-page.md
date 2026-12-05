---
title: "Public-domain match-cut videos for Claude Code and Cursor"
description: "Build a short match-cut video from public-domain museum and archive images, with a licence check, an aligned mp4 and a credits file."
slug: public-domain-match-cut
repo: https://github.com/arm-pz/public-domain-match-cut
install: "npx skills add arm-pz/public-domain-match-cut"
tags: [agent-skills, claude-code, cursor, public-domain, match-cut, ffmpeg]
---

# public-domain-match-cut: public-domain match-cut videos

An agent skill that builds a short match-cut video from public-domain and CC0 images in museum and archive libraries. One shape, such as a circle, stays in the same spot while the picture changes. It checks each licence, aligns the shots, and renders a silent mp4 plus a credits file. It does not edit footage you already shot, generate AI video, or hunt stock photos with no video to make.

## What you can ask it

| Ask | What it does |
| --- | --- |
| A 5 second match cut of circles from public-domain images | Searches the ten libraries, keeps only public-domain or CC0 items, aligns the circles, renders an mp4 and credits |
| A triangle (or star) version from the Met and NASA | Same method, with a different anchor shape and those libraries |
| A loop where a clock, a plate and the moon sit in the same spot | Same method; you name the objects, it keeps the shape locked |

## Install

```
npx skills add arm-pz/public-domain-match-cut
```

Or copy the folder into `~/.claude/skills/`, `.agents/skills/` or `.cursor/skills/`. Needs `python3` with Pillow, and `ffmpeg`.

## Example

[Paste a real output here after a run that used actual library images. This repo only has synthetic test frames so far, so this slot stays empty.]

## Questions

**Does every image from those libraries count as public domain?**
No. Each item is checked on its own page. The build script rejects licences that are not a public-domain or CC0 dedication, including CC BY.

**Is it related to Sac-Y/match-cut?**
No. That skill makes beat-synced product promo films, often through Renoise. This one only uses public-domain and CC0 stills and a local ffmpeg render. They share the phrase "match cut", not the job.

**What about JustinPerea/match-cut or thomasmillercarr/match-cut-skill?**
Those are other drafts of the same public-domain stills idea. This skill lives at `arm-pz/public-domain-match-cut`.

## Related

- [reel-cutaway-storyboard](https://github.com/arm-pz/reel-cutaway-storyboard) storyboards cutaways for a reel you already have; it does not build a new match cut from library images.
- [Source on GitHub](https://github.com/arm-pz/public-domain-match-cut)
