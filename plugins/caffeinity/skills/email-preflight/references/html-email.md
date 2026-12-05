# HTML email conventions

Read this before writing the HTML body in step 3. The aim is a message that looks typed by a person in a mail client, on a phone, in light or dark mode.

## Structure

- Use only `<p>`, `<br>`, `<ul>`, `<ol>`, `<li>`, `<b>`, `<i>`, `<a>`, `<span>`. No `<style>`, `<script>`, images, tables, fonts or colours: clients strip them or flag the mail, and a job application is not a newsletter.
- One idea per `<p>`. Keep the whole message near 120 to 180 words unless the user wrote more.
- Lists are `<ul><li>`, never typed hyphens. Three to five items; more reads as a pasted resume.
- No Markdown anywhere. Asterisks and hashes arrive as literal characters.
- Signature: name, phone, then links, each on its own line with `<br>`.

## Links

Every link is an explicit anchor with readable text and a full `https://` address:

    <a href="https://www.linkedin.com/in/handle">LinkedIn profile</a>
    <a href="https://example.com">example.com</a>
    <a href="mailto:name@example.com">name@example.com</a>

Never leave a bare domain or path in the text, and never paste a link copied from a mail client or search result: those carry redirect wrappers (`google.com/url?q=`, safelinks, `utm_` parameters).

## Names that look like domains

Technology and product names ending in a real top-level domain get linked by clients: ASP.NET, VB.NET, ADO.NET, Socket.io, and any company written as its domain. Names ending in `.js` are safe because `.js` is not a top-level domain. When the word is a name and not a link, split it so no linker matches:

    ASP<span>.</span>NET Core

It reads and copies as `ASP.NET`. If the sentence allows, the plainer fix is to reword: ".NET (ASP.NET Core)" still needs the split; "C# and .NET web APIs" does not.

Status: seen working on 17 Nov 2026 in the Gmail Android app, sent through a send-only Gmail connector: the split name showed as plain text and the explicit anchors showed no redirect address. Other clients are unproved; the step 5 test still applies.

## Plain-text alternative

Same words, no HTML. Write links as `Label: https://full.address`. It is what a text-only client and some spam filters read, so it must not be empty or differ in meaning.

## Subject

Role or purpose first, then the name. Under 60 characters where possible, because phones cut the rest. No pipes stacked with status words, no "URGENT", no emoji.

## Attachments

File name is `Firstname_Lastname_Role.pdf` or similar: no "final", "v2", "copy" or a location the recipient is not in. Mention the attachment in the body. Check the saved time printed by the lint script against the last change the user asked for.
