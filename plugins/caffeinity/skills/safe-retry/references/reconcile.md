# Finding out what really happened

Check the provider's current docs for every point here. Do not assume that one provider works like another.

| The provider offers | Do this after an unclear reply |
| --- | --- |
| Lookup by your own reference (metadata, client reference, custom ID) | Look it up. Found: record it. Not found: wait out the settle window, look again, then resend. |
| An idempotency key | Resend with the same key and the same body. Keys expire, so once the documented window has passed, treat the outcome as unknown and look it up. |
| Only a list of recent sends | Match on something you control in the content, such as a reference in a header or the subject. Recipient plus rough time is not enough: a different message to the same person would match. |
| Webhooks or events | Useful as a second source. A missing event does not prove that nothing was sent. |
| Nothing | Hold for a person. Never resend on a guess. `never_accepted` will fail, and that is accurate: the job can't finish alone. |

## Which replies are unclear

- Timeout, dropped connection, or a 5xx: **unclear**. The provider may have acted before it failed.
- 408, 409, 425 or 429: usually not accepted, but wait and look before trying again.
- Other 4xx: **refused**. The same request will be refused again. Hold it.
- A success with no ID: **unclear**. Without the ID there is no receipt.

## Settle window

Set it longer than the job's request timeout plus the longest delay before a new send shows up in the lookup. If the provider does not publish that delay, measure it in their test mode and leave a wide margin. Waiting costs minutes, and a second invoice costs more.

## After a hold

Give a person one command to release an action after they fix the cause. Releasing should put it back to *unknown*, so that the next run still looks it up before sending.
