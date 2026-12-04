---
title: Factory Console
type: entity
category: project
tags: [project, factory, web-app]
related:
  - "[[software-factory]]"
created: 2026-10-24
updated: 2026-12-02
---
# Factory Console

The web console for the software factory: a live map of every item moving through the stages, plus the run history. Built mostly by the factory itself; Nico owns it.

## Current State
<!-- Keyed. Exactly one entry per key, REPLACED on update, always dated. -->
- **Map view** (2026-12-02): Windows fix shipped; loads in about 6 seconds.
- **Next** (2026-12-02): generate the map from the factory pack instead of a hand-kept view file, so the two can't drift.
- **Windows installer** (2026-12-05): Nico building it; may or may not make the v0.18 notes.

## Log
<!-- Append-only. Never edit or delete an entry. -->
- (2026-10-24) Started; the factory builds its own console from a PRD.
- (2026-11-05) Decision: four tabs only. Health and history go through the agent, not more tabs.
- (2026-11-20) 53 PRs in; used live at the members' bootcamp.
- (2026-11-27) Map view never loads on Windows. Nico investigating.
- (2026-12-02) Fixed: a path separator bug in the pack loader. Map loads in about 6 seconds.
- (2026-12-05) Nico started on a Windows installer.

## Related

Part of the [[software-factory]].
