# Agents on a Timer

_Saved 2026-11-26. Article by Omar, published 2026-11-23 at example.com/posts/agents-on-a-timer._

The most useful agent I run is one nobody talks to. It wakes up on a schedule, looks at a few sources, does a small job and goes back to sleep.

A scheduled agent starts cold every run. It has no conversation history and no person to ask, so everything it knows has to be in files it reads at the start, and everything it learns has to be written back before it exits. If it does not write back, the next run makes the same discovery again.

Make it quiet by default. Report only what changed since the last run. A run that finds nothing should log one line and stop. An agent that pings you every half hour with the same news gets muted within a week, and then it might as well not exist.

Give it narrow permissions. It can read, draft and log. Anything that leaves the machine, an email or a message, is a draft for a person to send.

Run the same skills on the timer that you use in an interactive session. Then the scheduled run behaves like the one you watched, and fixing a skill fixes both.

Watch the timer itself. Log every run with its time and result, and alert when runs stop arriving. A scheduled agent fails silently by default: when it breaks, nothing happens, and nothing happening looks exactly like nothing to report.
