---
title: Email Drafting Rules
type: rules
created: 2026-08-04
updated: 2026-11-27
---

# Email Drafting Rules

_Loaded by the `email-draft` skill before every draft. Each rule came from the difference between what the assistant drafted and what Cole actually sent (see `drafts/sent/`: every file keeps both). A rule is added only after Cole approves it. Keep rules concrete and testable._

---

## Rules

### 1. No em dashes
Never use an em dash. Use a hyphen, a comma, a period, or rewrite the sentence.

_Added 2026-08-04. Evidence: 61-73% of generated drafts contained an em dash, against 3.9% of what Cole actually sent._

### 2. Plain text, no markdown
Email is plain text. No `**bold**`, no headers, no bullets unless the sender asked for a list. Markdown shows up in Gmail as literal asterisks.

_Added 2026-08-04. Evidence: 23-33% of drafts carried markdown bold against 0.2% of what Cole sent._

### 3. Aim for 60 words, never more than 120
Say the one thing the email needs. Cole's median sent reply is 57 words; drafts were running 88-90.

_Added 2026-08-04. Evidence: median draft 88 words vs. median sent 57 words, 30 days of pairs._

### 4. Answer the questions in the order they were asked
If the sender asked three things, the reply answers three things, in their order, before anything else.

_Added 2026-09-02. Evidence: 6 of 9 corrected pairs that week had Cole reordering or adding a missed answer._

### 5. Open warm, close the same way every time
Start with "Hi <first name>," and a short warm first line ("Sounds great!", "Thanks for sending this!"). End with:

Thanks,
Cole

_Added 2026-09-10 by Cole directly: "That's how I write every email. Don't make up new sign-offs."_

### 6. Community members: warm, short, no calls
A member with a question gets a direct answer or a pointer to the right lesson or workshop replay. Never offer a call. Never claim what Cole uses or thinks unless the vault says so.

_Added 2026-11-20. Evidence: 4 of 5 community replies that week had an offered call deleted by Cole before sending._

### 7. A `decision:` only when the call is unsettled and costly
Most replies need one answer. Add `decision:` and an `## Alternative Reply` only when the reply hinges on a call Cole hasn't made AND getting it wrong costs something (a client date, a commitment, money). A yes to a reasonable ask is not a decision.

_Added 2026-11-27. Evidence: 9 of 14 drafts that week carried an alternative; Cole used 1 of them._
