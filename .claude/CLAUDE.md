# Takko Ops

A live AWS monitor for the back end of takkotaco.com (Cristian's classroom
site). It is first a résumé project for cloud support / infrastructure jobs in
Japan and something useful, and second a way for Cristian to learn.

**Read [docs/guide.md](docs/guide.md) before doing anything.** Its Progress list
says where we are; each stage says what to build, what to break, and the
questions Cristian answers back. Decisions in it are settled: build them, do not
re-debate them.

## How we work

- **Claude writes all the code; Cristian must understand it** well enough to
  explain any part in an interview. Explain what you will do, and what else was
  possible, in plain words before writing it. One function or one AWS resource
  at a time.
- After each stage's "Explain it back", correct wrong answers plainly and
  briefly. A wrong answer means go back, not move on.
- At the end of a session, add a few lines to [docs/LOG.md](docs/LOG.md) and
  update the guide's Progress list.
- Keep replies short. Cristian dislikes long explanations of choices he already
  made.

## The site repo

The site lives in `/Users/dog/Desktop/webDevProjects/dog_site/dog_SITE`
(Astro on Cloudflare Workers). Look there for:

- `docs/aws-project-ideas.md`: why this project was chosen over others.
- `docs/hosting.md`: the site's Workers, D1 databases and Durable Objects.
- `tools/scripts/analytics/*.mjs`: working Cloudflare GraphQL queries
  (`d1.mjs`, `durable-objects.mjs`) to copy from. Its `.env` holds a read-only
  analytics token; stage 2 makes a separate one for this project.
- `tools/scripts/games/check-abc-race.mjs`: the ABC race steps for stage 6.

Never change the site repo from here without asking.

## AWS

- Profile `takko-ops`, region `ap-southeast-2` (Sydney, fixed by AWS's new
  sign-up; it cannot change). Always pass `--profile takko-ops`.
- Free Plan: 100 USD credit, 182 days from 2026-11-25. Spending stops when it
  runs out. Ask before creating anything that is not in the guide or that costs
  money outside the always-free amounts.
- Never delete AWS resources or Terraform state without asking.
- Sign-in expires after 12 hours. If a command says the token expired, ask
  Cristian before running `aws login --profile takko-ops` again (it opens his
  browser).

## Public repo rules

This repo will be public. Never commit an AWS account ID, Cloudflare account or
database ID, token, or email address. They come from settings (SSM, `.env`),
never from code. `.env` is gitignored.

## Writing rules

- **Never commit or push.** Cristian writes his own commit messages. Never name
  Claude as an author or co-author anywhere.
- No emojis. No em dashes in prose (fine in code comments).
- Plain, short English in docs: Cristian reads them to understand the system.
- Python uses the standard library unless the guide says otherwise.

## Skills

In `.claude/skills/`: `grilling` (`/grill-me`) before any non-trivial change of
plan, `writing-for-agents` before editing this file or a skill.
