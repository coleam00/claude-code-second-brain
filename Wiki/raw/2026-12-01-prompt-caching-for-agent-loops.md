# Prompt Caching for Agent Loops

_Saved 2026-12-05. Engineering notes by Ravi, published 2026-12-01 at example.com/eng/prompt-caching._

An agent loop sends nearly the same prompt over and over: the same system prompt, the same tool definitions, the same always-loaded memory, plus a few new turns at the end. Prompt caching lets the model provider reuse the processed prefix, so repeated calls are much cheaper and faster.

What makes caching work is a stable prefix. Put what never changes first (instructions, tools, the memory core) and what changes last (the new turns). Anything that varies early in the prompt, like a timestamp at the top, breaks the cache for everything after it.

This changes how to think about an always-loaded memory core. A few thousand tokens of stable context at the front of every call costs little once it is cached, so a well-curated index loaded every session is cheaper than it looks. But past roughly a hundred pages, an index the model has to read in full stops being worth it; at that point the agent should retrieve pages by search rather than navigate an index.
