# Context Is a Budget

_Saved 2026-11-08. Field notes by Ines, published 2026-11-02 at example.com/notes/context-budget._

Every token you put in front of a model competes for its attention. Teams that treat the context window as free storage get agents that are slower, more expensive and, worst of all, less accurate: the model weighs a stale paragraph from page four as seriously as the instruction you care about.

Treat context like a budget. Decide what must always be there (who the agent is, the rules it must follow, the current state of the work) and load that first. Everything else is fetched when a task needs it. In our tests, agents with a small always-loaded core plus on-demand reads beat agents that were handed everything up front, on both accuracy and cost.

Three habits made the difference:

1. **An index the agent reads first.** A short catalog with one line per page lets the model choose what to open. It is cheaper than search and the agent can explain its choice.
2. **Trim from the least important end.** When the always-loaded core grows past budget, cut reference material first and the current state last.
3. **Write back.** An agent that updates its notes after acting keeps the next session's context accurate without anyone pasting anything in.

An index-first approach held up in our tests up to several hundred pages before navigation got slow. Past that, add search as a fallback, not a replacement.
