---
title: Software Factory Kit
type: entity
category: project
tags: [project, open-source, factory]
related:
  - "[[factory-console]]"
  - "[[factory-principles]]"
  - "[[theo]]"
  - "[[ryan]]"
  - "[[jake]]"
created: 2026-09-20
updated: 2026-12-05
---
# Software Factory Kit

The open-source kit Cole builds with Theo and Nico: an issue goes in, a validated pull request comes out, with nobody at the keyboard. A workflow runs plan, build, validate and review in isolated worktrees; a trigger keeps it running on a schedule. Cole uses it to build real apps (the [[community-tutor]]) and teaches from it in workshops.

## Current State
<!-- Keyed. Exactly one entry per key, REPLACED on update, always dated. -->
- **v0.18 release** (2026-12-05): release candidate passing every check. Tag Mon 12/7 at 2 PM, after Cole reviews the release notes Theo wrote; the console installer joins if Nico has it.
- **Cold-setup test** (2026-12-05): fresh Windows home, empty folder to first validated PR in 14 minutes. A Mac run is still to do.
- **Usage guard** (2026-11-21): the factory pauses itself at about 65% of the weekly usage limit so a live event never runs out.

## Log
<!-- Append-only. Never edit or delete an entry. -->
- (2026-09-20) Started the kit as its own repo, split out of the workshop demos.
- (2026-10-25) Lesson: never hand-edit the factory's trigger state file. Every fire failed for 75 minutes.
- (2026-11-08) v0.16: stages hand their answers forward, so a decision made in planning survives into the build.
- (2026-11-14) Head-to-head build test: 24 PRs merged in 13.6 hours. Parallel PRs conflicted with main more than expected.
- (2026-11-21) Added the usage guard after a live run nearly hit the weekly limit.
- (2026-11-28) v0.17 released; the members' bootcamp kit is pinned to it.
- (2026-12-02) v0.18 release candidate built: faster cold setup, clearer error when a stage has nothing to do.
- (2026-12-05) Cold-setup test on a fresh Windows home: 14 minutes to the first PR. All checks green on the release candidate.
- (2026-12-05) [[ryan]] (member) confirmed the proxy fix from the README troubleshooting section: cold setup clean on three machines at his company.

## Related

Built with [[theo]] and Nico. Watched through the [[factory-console]]. Lessons collected in [[factory-principles]]. Run outside the team by [[ryan]]'s company; the subject of Cole's January talk at [[jake]]'s meetup.
