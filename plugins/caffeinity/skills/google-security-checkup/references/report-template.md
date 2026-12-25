# Audit report template

Fill this from what the person confirmed. Leave Evidence blank only when the
status is `not checked`.

```markdown
# Google Account security audit

Account: <personal / Workspace / Advanced Protection / unknown>
Date: <date the person checked>

## Signed-in devices
Status: <ok | action needed | not checked | not applicable>
Evidence: <devices or sessions they described, or blank>
Notes: <unfamiliar, lost, or unused devices>

## Linked apps
Status: <ok | action needed | not checked | not applicable>
Evidence: <apps and link types they described, or blank>
Notes: <recommended removals, and what each removal stops>

## Passkeys
Status: <ok | action needed | not checked | not applicable>
Evidence: <passkeys they described, or blank>
Notes: <create on an owned device, or remove one on a lost or shared device>

## 2-Step Verification
Status: <ok | action needed | not checked | not applicable>
Evidence: <on or off, as they said, or blank>
Notes:

## Recovery information
Status: <ok | action needed | not checked | not applicable>
Evidence: <whether recovery phone and email are current, or blank>
Notes:

## Recovery contacts
Status: <ok | action needed | not checked | not applicable>
Evidence: <whether a trusted contact is set, pending, or unavailable, or blank>
Notes: <Workspace and Advanced Protection cannot add recovery contacts>

## Open actions
1. <action> — <official link>
```

Status meanings:

- `ok`: they checked, and nothing needs changing.
- `action needed`: they checked, and something should change.
- `not checked`: they did not look. Never upgrade this to `ok`.
- `not applicable`: the check cannot apply, with the reason in Notes.
