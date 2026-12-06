---
title: Community Tutor
type: entity
category: project
tags: [project, factory, community]
related:
  - "[[community]]"
  - "[[software-factory]]"
created: 2026-10-30
updated: 2026-12-03
---
# Community Tutor

The AI tutor members chat with about the course and workshop replays. Being rebuilt from scratch by the software factory, as a real-world test of the factory on an app people use every day.

## Current State
<!-- Keyed. Exactly one entry per key, REPLACED on update, always dated. -->
- **Cutover** (2026-12-03): staging live and stable. Production cutover blocked on two things: the email sender for sign-in links, and re-importing member accounts. Target Fri 12/18.
- **Staging** (2026-12-01): every fix since 11/24 was merged by the factory, none by hand.

## Log
<!-- Append-only. Never edit or delete an entry. -->
- (2026-10-30) Rebuild started from a PRD; the factory owns every PR.
- (2026-11-12) First working chat on staging.
- (2026-11-24) Staging deploys automatically from main.
- (2026-12-01) Staging stable for a week. Nico listed what blocks cutover.
- (2026-12-03) Cutover target set to Fri 12/18, after the email sender and the account import.
- (2026-12-05) [[ashley]] finished the member export for the account re-import; she hands it to Nico Mon 12/7.

## Related

Built by the [[software-factory]], used by the [[community]].
