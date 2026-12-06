# Skills Are Folders

_Saved 2026-11-22. Notes by Lena, published 2026-11-17 at example.com/notes/skills-are-folders._

An agent skill is a folder. At the top sits one file with a name, a one-line description and the instructions. Next to it go scripts and reference files the instructions point to.

Only the description is always in front of the model. The instructions load when the skill is used, and the reference files load only if the instructions say to read them. That is the whole trick: you can give an agent fifty procedures and pay for fifty sentences until one is needed.

The description decides whether the skill ever runs. Write it as when-to-use, in the words people actually say: "use when asked to draft a reply", not "email capability". A vague description means the skill sits unused while the agent improvises.

Keep the instructions a procedure, not an essay. Numbered steps, the commands to run, the checks to pass. When a section grows past a screen, move it to a reference file and link it.

Put deterministic work in scripts inside the folder. Counting, formatting and checking are cheaper and more reliable as code the skill calls than as instructions the model follows.

A skill beats a long system prompt for the same reason: the prompt is paid on every turn and dilutes attention on tasks it has nothing to do with. Test a skill the way you test anything else: run the same real tasks with it and without it, and keep it only if the results differ.
