---
name: google-security-checkup
description: >-
  Use when someone wants to audit their own Google Account: run a Google
  Security Checkup, see which devices are signed in, review or remove unused
  third-party and linked app access, set up or switch to passkeys, confirm
  recovery email, phone or recovery contacts, check 2-Step Verification, or get
  a checklist and report of what is done and what is still open. Also for "who
  can get into my Google Account", "which apps have access to my Google
  Account", and "help me move my Google Account to passkeys". Guides the person
  through official Google pages and writes the report only from what they
  confirm. Never asks for a password, passkey, recovery code or verification
  code, and never signs in or changes account settings itself. Not for
  pre-launch website or app security (use web-preflight or
  pre-ship-security-red-team), Google Ads or Analytics audits, Workspace admin
  security for an organization, or building passkey sign-in into an app.
version: 0.1.0
---

# google-security-checkup

A short, repeatable audit of one Google Account the person controls. Google's
own Security Checkup is three checks: review signed-in devices, remove old
third-party app access, and confirm recovery information. This skill adds the
passkey step from Google's 2026 account-safety guidance, keeps 2-Step
Verification in view, and ends with a written checklist so nothing unchecked
is marked done.

Sources, restated here in our own words:

- News from Google, X Article [70 of our most helpful tips and prompts of 2026](https://x.com/NewsFromGoogle/status/2135763894199050439), items 65 and 70.
- Google, [See who has access to your Gmail inbox in 2 minutes](https://blog.google/innovation-and-ai/technology/safety-security/google-security-checkup/) (30 Oct 2026).
- Sriram Karra and Claire Forszt, [5 helpful tools from Google to keep your accounts safe](https://blog.google/innovation-and-ai/technology/safety-security/world-password-day-2026/).

Unofficial. Not affiliated with Google. Settings screens change, so if a label
on screen differs from this skill, follow the screen and the linked Help page.

Open `references/official-steps.md` for the verified links and the steps under
each check. Open `references/report-template.md` before writing the report.
Open `references/source-notes.md` only if someone asks where a step comes from.

## Ground rules

- **Their account, their clicks.** The person opens the pages and makes every change. Do not sign in, and do not ask them to hand over the session.
- **No secrets.** Never ask for a password, passkey, backup code, recovery code or verification code. If they paste one, tell them to treat it as exposed, do not repeat it, and leave it out of the report.
- **Only what they confirmed.** Record a device, app or setting only if they described it or pasted it. A check they did not open is `not checked`, never `ok`.
- **Do not remove access on a guess.** Recommend a removal, say what it stops, and let them decide. Removing a Sign in with Google link stops automatic sign-in; it does not delete their data on that app. Removing an app's access to Google data stops future access; data the app already copied may still be with that developer.
- **Own devices only for passkeys.** A passkey lets anyone who can unlock that device into the account. Do not suggest creating one on a shared or public computer.
- **Unknown device is a different job.** If they do not recognize a signed-in device or recent activity, stop the routine audit and point them to Google's steps for securing the account on the devices Help page. Do not walk them through changing passwords in chat.

## Inputs

From the message, or one short question if missing:

1. **Whose account.** It must be theirs, or one they are helping with while that person stays in control. Decline an audit of someone else's account without that person.
2. **What they already see.** Pasted lists, notes or screenshots of devices, linked apps, passkeys or recovery settings. If they have none, give the checklist and the links, and mark every area `not checked`.
3. **Account type, if known.** A school or work Google Workspace account, or an account in the Advanced Protection Program, changes passkeys and recovery contacts. If unknown, say the exceptions may apply and do not assume a personal account.

## Procedure

1. **Start at Security Checkup.** Send them to [Security Checkup](https://myaccount.google.com/security-checkup). Google describes it as the place to review signed-in devices, remove old third-party app access, and confirm recovery information.
2. **Signed-in devices.** They review devices and sessions where the account is signed in, or was in the last few weeks. Several sessions with the same device name can be one device or several. Flag devices they do not recognize, no longer own, or that are lost. Details: `references/official-steps.md`.
3. **Linked apps.** They open [linked apps](https://myaccount.google.com/linkedapps) and look at three kinds of link: Sign in with Google, apps that were given some access to Google Account data, and apps where Google was linked to the other service. Also note any Gemini or agent permission to use a linked app. Recommend removing links they do not use or do not recognize, and say what removal does.
4. **Passkeys.** They open [passkeys](https://myaccount.google.com/signinoptions/passkeys). If none are listed, explain that a passkey signs in with the device screen lock and cannot be guessed or reused the way a password can, then point to Create a passkey on a device they own. If passkeys exist, list them only as they described them, and flag any on a lost or shared device for removal. A new passkey can take up to 7 days before it works at sign-in. Adding a passkey does not remove the password or other recovery factors.
5. **2-Step Verification.** Even with a passkey, Google recommends 2-Step Verification as a safeguard. Record whether they say it is on. Do not ask for codes.
6. **Recovery information.** They confirm the recovery phone and recovery email are current, at [recovery options](https://myaccount.google.com/signinoptions/recoveryoptions). The recovery email should be one they use and not the address they sign in with.
7. **Recovery contacts.** From item 70: a trusted person can help confirm it is really them if they are locked out, and that person never gets access to the account. Up to 10 contacts. Add them at [recovery contacts](https://myaccount.google.com/signinoptions/recoverycontacts) before a lockout; they cannot be added while locked out. A request lasts 7 days, and there is another wait of 7 days after acceptance before the contact can be used. Workspace accounts and Advanced Protection accounts cannot add recovery contacts. Child accounts cannot add them or be one.
8. **Write the report** in the shape in `references/report-template.md`. Then run `python3 scripts/audit_report_check.py <report.md>` and fix every failure before sending it.

## Report rules

Use exactly one status per area: `ok`, `action needed`, `not checked`, or `not applicable`.

- `ok` and `action needed` need an Evidence line taken from what the person confirmed.
- `not checked` is required when they did not look.
- `not applicable` needs a reason, such as recovery contacts on a Workspace account.
- End with the open actions, each naming the official page. Do not invent extra findings.

## Checklist before sending

- Every area has a status, and nothing unseen is `ok`.
- No password, code or other secret is in the report.
- Every link is one of the verified links in `references/official-steps.md`.
- Removals are recommendations, with what they stop.
- The report checker passed.
