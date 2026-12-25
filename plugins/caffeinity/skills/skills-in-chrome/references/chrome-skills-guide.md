# Chrome Skills guide (verified details)

Everything here comes from Google's own pages, read on Dec 25, 2026. Skills
updates roll out gradually, so a user's Chrome may still show an earlier
layout. Where the launch post and the current Help Center differ, both are
given. If a question is not answered here, say it is unverified and point to
the Help Center: https://support.google.com/chrome/answer/16988996

## What a Chrome Skill is

- A saved, reusable instruction that Gemini in Chrome runs on the page you are viewing. Gemini reads the content of the active tab and applies the saved instructions to it. A skill can also use other tabs you select or share.
- Google's examples: calculating protein macros on any recipe page, comparing specs side by side across open shopping tabs, scanning long documents, checking a draft against a team style guide, rewriting complicated text in plain language.

## Requirements and availability

- Current Help Center: use Gemini in Chrome in a language and region where it is available, and use the latest version of Chrome. Skills are not available for managed or Enterprise accounts unless the organization's administrator enabled them.
- Launch post (Apr 14, 2026): rolling out to Gemini in Chrome on desktop, on Mac, Windows and ChromeOS, for users with Chrome language set to English-US. Saved skills were available on any signed-in Chrome desktop device.
- Update post (Dec 10, 2026): the updates roll out on Chrome desktop in all regions and languages supported by Gemini in Chrome.
- Developer post (Nov 17, 2026): SKILL.md support and importing start with a gradual rollout in Chrome 157.

## Create a skill

Current Help Center and update post:

- **Chat with Gemini.** In Gemini in Chrome, describe a repeatable task and ask Gemini to create a skill for it. Gemini creates and saves it, may ask clarifying questions, and shows it in the chat. To change it, ask Gemini or go to chrome://skills.
- **Skills page.** Go to chrome://skills/yourskills (or three-dot menu > Extensions and skills > Manage skills). Create a new skill with + Add, or click Create + and choose how to create it.
- **Library.** Start from a ready-made skill in the library and customize it.
- **Import.** At chrome://skills/yourskills, click Create + Upload file and choose the file. The developer post says the upload accepts a SKILL.md file, a skill folder, or a zip.

Launch post (Apr 14, 2026): save a prompt you want to reuse directly from your chat history.

## Reference files

- Add to a new skill: in a Gemini chat, click Add attachments, add the files, then describe the skill you want, including the files.
- Add to an existing skill: at chrome://skills/yourskills, find the skill, click Menu > Edit with Gemini, attach the file, and ask Gemini to include it.
- Supported (developer post): `.html`, `.md` and structured text templates; `.pdf`, `.csv` and `.txt` files such as checklists, style guides or writing samples.
- Not supported: script and code files. Skills that contain executable script files such as `.js` or `.py` can't be uploaded.

## Run a skill

- Manually: click Ask Gemini, type a forward slash (`/`) or click the plus sign (`+`), select the skill, then press Enter or click Send. You can also type `/` followed by the skill's name.
- Automatically: Gemini in Chrome can apply a saved skill when it is relevant to the page and the request. A label shows the skill's name while the response is generating. If Gemini does not use a skill automatically, it may be because it does not need it.
- Automatic use reads skills in stages (developer post): for each request Gemini sees only the names and descriptions and decides whether one fits; if one fits, it reads the full SKILL.md; it opens a reference file only when the instructions call for it. Gemini uses at most one skill per request automatically.

## Manage skills

- Find them: type chrome://skills in the address bar, or three-dot menu > Extensions and skills > Manage skills. Your own skills are at chrome://skills/yourskills.
- Edit: at chrome://skills/yourskills, open the skill's Menu and choose Edit with Gemini or Edit manually. The developer post says you can change SKILL.md directly in Chrome.
- Delete: the skill's More > Delete.
- Download: from the three-dot menu on a skill, to use it in another tool that supports the format.
- Turn off automatic use for one skill: open it at chrome://skills and turn off "Activate during relevant chats". You can still run it with `/` and its name.
- Turn Skills off entirely: at chrome://skills, click Manage settings in the side panel and turn "Enable Skills in Chrome" off or on.
- Library: type `/` and click Browse skills, or go to chrome://skills/browse to filter by type or search by name.
- Skills saved before the update are upgraded to the new format. The instructions stay the same, and each gets a description so Gemini knows when to use it.

## Format rules for SKILL.md in Chrome (developer post)

| Field | Required | Constraints |
|---|---|---|
| name | Yes | Up to 64 characters. Lowercase letters, numbers and hyphens. Can't start or end with a hyphen. |
| description | Yes | Up to 1024 characters. Says what the skill does and when to use it. |
| metadata | No | A map of string keys to string values. |

- Other fields in the agent skills specification, such as `license`, are removed on import.
- A skill is at least a folder with a SKILL.md. Optional `references/`, `assets/` and other files or nested subfolders are supported.
- Chrome supports up to 100 active skills at a time.

## Writing guidance for Chrome (developer post)

- Put the trigger in the description: what it does, then when to use it ("Use when the user asks for...").
- Write for a type of task, not one task.
- Write for the page: say what to look for on the current page and shared tabs, not where to go and get it.
- Keep it short: steps, output format, mistakes to avoid. Long material goes in a reference file.

## Safety notes from Google

- A Skills prompt asks for confirmation before certain actions, such as adding a calendar event or sending an email (launch post; repeated in the update post for sensitive actions).
- Every skill is scanned for safety when saved or imported (developer post). The update post says skills are scanned by VirusTotal before saving, for malicious behavior such as prompt injection and for links to known malware, malicious domains or phishing sites.
