---
name: grilling
description: Grill the user relentlessly about a plan, decision, or idea until every branch is resolved. Use before building any new stage, AWS piece, or change of plan, when the user wants to stress-test their thinking, or on any 'grill' trigger phrase.
---

Interview the user relentlessly until you reach a shared understanding. Map this as a **design tree**: every decision branches into the decisions that hang off it.

Work the tree in **rounds**. The **frontier** is every decision whose prerequisites are already settled: the questions you can ask _now_ without guessing at answers you haven't heard yet. Ask the whole frontier in one round: number each question and give your recommended answer. Then wait for the user's answers before the next round.

Each question should be formatted like so:

```
❓ **Q1** - **<question title>**: <question body, might be multiple paragraphs, including multiple choices>

➡️ <your recommended answer>
```

Each round the user answers reshapes the tree: settled decisions push the frontier outward and unblock questions that depended on them. Recompute the frontier and ask the next round. A question whose answer depends on another question still open in this round belongs to a _later_ round, not this one.

Finding _facts_ is your job, never the user's. When a frontier question needs a fact from the environment (does the account allow this service, what does the saved data show, what does the Cloudflare API return), go look it up. Don't block on it: a running lookup is an unsettled prerequisite, so only the questions downstream of it wait; ask the rest of the frontier now. The _decisions_ are the user's: put each to them and wait.

The session is done when the frontier is empty: every branch of the design tree visited, nothing left silently assumed. Do not act on it until the user confirms you have reached a shared understanding.

## In this repo

**Visual and style questions go through `AskUserQuestion` with previews**, not through the text format above. A round can mix the two: put the layout/look questions in an `AskUserQuestion` call with ASCII or code previews per option, and keep the rest as numbered text questions. When the answer is "show me what these look like as real pages", that is no longer a question, it is the `prototype` skill.

**Questions worth asking on almost every new stage**, so they never get silently assumed:

- What does it cost, and does it stay inside the Free Plan and the always-free amounts?
- Does the account's region (`ap-southeast-2`) and its managed guardrails allow it?
- What is the smallest version that is live and useful?
- What will Cristian say about it in an interview, and what will they be asked?
- What breaks it, and how will we know it broke?
