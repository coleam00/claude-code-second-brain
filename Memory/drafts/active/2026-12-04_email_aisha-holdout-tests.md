---
type: email
source_id: t-aisha-1204
source_message_id: m-aisha-1204
recipient: Aisha
subject: "Re: Holdout tests question from today's workshop"
context: Member question after the 12/4 workshop. Answer points to the module 5 lesson on tests (rule 6, no call).
created: 2026-12-04T17:12:00-06:00
status: active
decision: none
attachments: none
---

## Original Message

Hi Cole, loved today's workshop! Quick question on holdout tests: do you write them before the agent starts, or after the first PR? I keep ending up with tests that just mirror what the agent built. Thanks, Aisha

## Draft Reply

Hi Aisha,

Thanks for being there today!

Before. Write the holdout tests from the spec before the agent starts, and keep them where the agent can't read them. If it can see the tests, it builds to the tests and you get exactly the mirroring you're describing.

Module 5, lesson 4 walks through it with the factory's own holdout folder.

Thanks,
Cole
