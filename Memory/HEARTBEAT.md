# HEARTBEAT.md - Check-in Checklist

_What every check-in looks at, in this order. Used by the `check-in` skill, whether Cole runs it or the schedule does._

## Task timing (strict)

- **Overdue:** the due date is strictly before today. It missed its deadline.
- **Due today:** due today. On schedule. Never call it late, overdue or behind.
- **Due soon:** due in the next few days.

## Quick checks (every check-in)

- [ ] Email: anything new that needs Cole or needs a reply?
- [ ] Calendar: anything in the next 4 hours? Anything this week that needs prep and doesn't have it?
- [ ] Tasks: anything overdue? Anything due today?
- [ ] Slack: anything from the team or the community mods that needs Cole?

## Cross-checks (where the value is)

- [ ] Does the calendar agree with memory? If a meeting's date in the calendar differs from its `## Current State` line, flag it and say which is newer.
- [ ] Two commitments on the same day (or overlapping hours) this week or next? Flag both.
- [ ] Prep that should exist and doesn't: a workshop with no run of show, a recording with no tested demo, a guest with no details sent.

## Drafting

- [ ] Every email that needs a reply and has no draft in `drafts/active/` gets one, via the `email-draft` skill.
- [ ] Skip automated mail, notifications, newsletters and calendar invites.

## When to tell Cole

- **Right away:** a meeting in under 2 hours with no prep, a client or guest waiting on him, a clash.
- **Batch for next time:** new drafts, tasks due soon, FYIs from the team.
- **Stay quiet (CHECKIN_OK):** a *scheduled* check-in with nothing new since the last one, or a scheduled one on Sunday unless something is on fire.
- **When Cole runs the check-in himself, always do the full check-in**, whatever the day or time.

## Write-back

- [ ] Log the check-in to today's daily log: `### Check-in (HH:MM)`, bullets, ending with `Priority: NORMAL | HIGH | URGENT`.
- [ ] A changed value (a date moved, a status changed) gets FLAGGED in the check-in note with where the newer evidence is. The check-in observes, logs and drafts; it does not rewrite memory pages. The `reflect` skill promotes changes into `## Current State`.
