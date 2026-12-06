# Plan Before You Build

_Saved 2026-11-21. Article by Sam, published 2026-11-19 at example.com/posts/plan-before-you-build._

Most bad agent PRs are bad plans that nobody read. The agent picked an approach in its first minute, and everything after that was typing.

Split the work in two. First ask the agent for a written plan and nothing else: the files it will touch, the steps in order, and the exact commands that will prove each step worked. Read the plan, not the code. A wrong plan costs you two minutes to fix. The same mistake found in a finished PR costs an afternoon.

Then execute in a fresh session that reads only the plan. The planning session is full of dead ends and abandoned ideas; the build session should not inherit them. If the plan is good enough to hand to a new session, it is good enough to build from.

Put the validation commands in the plan, not after it. A plan that names its checks ends in evidence: the tests ran, the build passed, here is the output. A plan without them ends in "done", which tells you nothing.

Keep the planning procedure itself as a reusable command, so every plan has the same sections and you can review them quickly. Teams that do this stop arguing about code style in review and start arguing about approach before any code exists, which is where the argument belongs.
