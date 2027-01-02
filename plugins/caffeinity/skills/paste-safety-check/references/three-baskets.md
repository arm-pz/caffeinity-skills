# The three baskets, in plain words

From Lesson 1, [What the model does with your words](https://learn.caffeinity.com/ai-basics/what-the-model-does/): sort what you would trust into three baskets, like sorting shopping.

| Basket | Meaning | Examples |
| --- | --- | --- |
| Accept | Fine as it is. If it is wrong you would notice, and fixing it costs nothing. | The order of your points, spelling and commas, public information |
| Check | Look before you trust it. | Numbers and reasons in an answer, hidden instructions inside pasted text, invisible characters |
| Keep out | Should never go into a chat app. | A customer's phone number, a password left in the notes, a private remark about a colleague, card and bank numbers, ID and passport numbers, API keys |

## What the scanner looks for

- **Personal details:** email addresses, phone numbers, home addresses, dates of birth, labelled names, ID, passport, national ID and social security numbers.
- **Money details:** card numbers (only if the card checksum is valid), bank account numbers and IBANs.
- **Secrets:** passwords, PINs, API keys and access tokens in common shapes, login or reset links that carry a token, private key blocks.
- **Other people's records:** customer, client or patient IDs, names and details, diagnoses and prescriptions.
- **Private remarks:** lines starting with phrases like "between us" or "off the record".
- **Hidden instructions:** phrases like "ignore previous instructions" or "do not tell the user", HTML comments, text hidden with white colour or display:none, and invisible characters.

## Placeholders

`[EMAIL 1]`, `[PHONE 1]`, `[CARD 1]`, `[BANK 1]`, `[ID 1]`, `[DOB 1]`, `[ADDRESS 1]`, `[NAME 1]`, `[PASSWORD 1]`, `[KEY 1]`, `[LOGIN LINK 1]`, `[PRIVATE KEY 1]`, `[HIDDEN INSTRUCTION 1]`, `[HIDDEN NOTE 1]`, `[CUSTOMER 1]`, `[PRIVATE REMARK 1]`.

The same detail always gets the same number. Invisible characters are removed rather than replaced.

## Limits

The scanner matches patterns. It can miss names without a label, addresses in unusual formats, passwords that are not labelled, and new kinds of keys. It can also flag something harmless. Always read the cleaned copy yourself.
