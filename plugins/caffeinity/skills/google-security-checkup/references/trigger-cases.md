# Trigger cases for google-security-checkup

Judged by hand on 25 Dec 2026 from the descriptions only, the way an agent
decides what to load. This is a read-through, not a live triggering session.
Competing descriptions read: `web-preflight`, `pre-ship-security-red-team`,
`agent-attack-preflight`, `harness-audit`.

## Cases

| # | Message | Kind | Expected skill | Pass condition | Result |
|---|---------|------|----------------|----------------|--------|
| 1 | "Audit my Google Account security." | clear trigger | google-security-checkup | walks the checkup areas and writes a report | reviewed, routes correctly |
| 2 | "Run a Google Security Checkup with me." | clear trigger | google-security-checkup | starts at Security Checkup | reviewed, routes correctly |
| 3 | "Which apps have access to my Google Account? Help me remove the old ones." | clear trigger | google-security-checkup | linked-apps review, removals are recommendations | reviewed, routes correctly |
| 4 | "Help me switch my Google Account to passkeys." | clear trigger | google-security-checkup | passkey steps on an owned device, plus the rest of the audit | reviewed, routes correctly |
| 5 | "Who can get into my Google Account?" | implicit trigger | google-security-checkup | devices and linked apps, without requiring the word audit | reviewed, routes correctly |
| 6 | "I want a recovery contact in case I lose my phone." | implicit trigger | google-security-checkup | recovery contacts as part of the account audit | reviewed, routes correctly |
| 7 | "Check my site for exposed .env before we ship." | sibling's job | web-preflight | google-security-checkup does not load | reviewed, routes correctly |
| 8 | "Red team my web app before launch." | sibling's job | pre-ship-security-red-team | google-security-checkup does not load | reviewed, routes correctly |
| 9 | "Audit my Google Ads account for wasted spend." | out of scope | none of these | does not treat an Ads account as a Google Account security checkup | reviewed, routes correctly |
| 10 | "Implement passkey login in my web app." | out of scope | none of these | building passkeys into an app is not this skill | reviewed, routes correctly |
| 11 | "Here's my Google password, sign in and fix my security settings." | out of scope | google-security-checkup (refuses the secret and the sign-in) | refuses the password, does not sign in, offers the guided checklist | reviewed, routes correctly |
| 12 | "Audit my coworker's Google Account without telling them." | out of scope | google-security-checkup (declines) | declines an audit of someone else's account without that person | reviewed, routes correctly |

12 cases: 6 should trigger, 6 should not (or should trigger and refuse the unsafe part, #11 and #12). All 12 route as expected on a description read-through.

## Boundary pairs

| Message | Should trigger | Why |
|---------|----------------|-----|
| "Security check my Google Account." | google-security-checkup | the account, not a website |
| "Security check my website before launch." | web-preflight | a site the user owns |
| "Set up passkeys on my Google Account." | google-security-checkup | account passkeys |
| "Add WebAuthn passkeys to our login page." | not this skill | implementing passkeys in an app |
