# Trigger cases (written, then read against the description by hand; no automated triggering loop was run)

| # | Message | Expected | Pass condition |
| --- | --- | --- | --- |
| 1 | "Make me a 5 second match cut of circles using free public domain images" | public-domain-match-cut | clear trigger, no skill name |
| 2 | "Everything-is-a-circle montage from Wikimedia and the Met, no stock fees" | public-domain-match-cut | clear trigger |
| 3 | "Rapid-cut video where a clock, a plate and the moon sit in the same spot" | public-domain-match-cut | clear trigger, describes the effect only |
| 4 | "I need a copyright-safe visual loop where one shape stays fixed while the pictures change" | public-domain-match-cut | implicit trigger |
| 5 | "Can you turn these NASA and museum photos into a short silent video with cuts on the beat of the circle?" | public-domain-match-cut | implicit trigger |
| 6 | "Where should I cut away to B-roll in my uploaded reel?" | reel-cutaway-storyboard | near miss: existing video, storyboard job |
| 7 | "Generate a video of a spinning planet with AI" | none of this skill | near miss: AI-generated media, no public-domain images |
| 8 | "Find me free stock photos of circles for my website" | none of this skill | near miss: sourcing images with no video |
| 9 | "Trim and colour-grade the clip I shot yesterday" | none of this skill | near miss: shares "video" and "cuts" only |
| 10 | "Make a match cut, but use images from Google Images" | public-domain-match-cut | boundary: triggers, then declines Google Images because the library list and licence gate are fixed |
