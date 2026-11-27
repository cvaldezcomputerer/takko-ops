# Takko Ops: build guide

A live AWS monitor for the back end of takkotaco.com. It watches two things:
how hard the site is using its database, and whether a class can start a race.

This is the working guide: what each part does, why it is there, and the order
to build it. The decisions behind it are in
`docs/aws-project-ideas.md` in the site repo (`dog_SITE`). **Stage 1 code is written
(2026-11-26); nothing runs on AWS yet.**

Moved from the site repo to this repo on 2026-11-26. The short public page is
[README.md](../README.md); this is the full guide.

## Progress

- [ ] 0. Sort out the AWS account
- [ ] 1. Find the incident in saved data (no AWS)
- [ ] 2. Ask Cloudflare for live numbers (no AWS)
- [ ] 3. Put it on AWS by hand, once
- [ ] 4. Rebuild it with Terraform
- [ ] 5. Deploy from GitHub
- [ ] 6. Class check
- [ ] 7. Status card
- [ ] 8. Load test and write-up
- [ ] Version 2: feedback inbox (after version 1 is live)

## The whole thing in one picture

```mermaid
flowchart LR
  S1[EventBridge Scheduler<br>every hour] --> U[Lambda<br>usage watch]
  S2[EventBridge Scheduler<br>school hours, JST] --> C[Lambda<br>class check]
  P[SSM Parameter Store<br>Cloudflare token] --> U
  U -->|asks for usage| CF[Cloudflare GraphQL API]
  C -->|plays a tiny race| R[takkotaco.com<br>ABC race room]
  U --> M[CloudWatch metrics]
  C --> M
  M --> A[CloudWatch alarms] --> N[SNS topic] --> E[Email]
  U --> B[S3 status.json]
  C --> B
  B --> W[Card on cristianvaldez.jp]
```

In words: a timer wakes a small program. The program asks one question and
writes down the answer as a number. AWS watches the number and sends an email
when it looks wrong.

## Every part, and why it is there

| Part | What it does here | Why this one |
|---|---|---|
| EventBridge Scheduler | Starts each Lambda on time | Takes a time zone, so "9:00 in Asia/Tokyo" needs no UTC math |
| Lambda | Runs the Python, then stops | A check takes seconds. A server would sit idle all day |
| SSM Parameter Store | Holds the Cloudflare token, encrypted | Keeps it out of the code. Secrets Manager adds rotation we do not need, and costs more |
| CloudWatch Logs | Keeps what each run printed | First place to look when a run fails. Set a retention time, the default is forever |
| CloudWatch metrics | Stores our numbers over time | Alarms read from here |
| CloudWatch alarms | Compare a metric to a rule | Lambda reports, the alarm decides. Rules can change without new code |
| SNS | Sends the email | An alarm can call it directly |
| S3 | Holds one `status.json` | The portfolio is a static page and can fetch a file |
| IAM roles | Say what each Lambda may touch | One role each, so one bad program cannot read the other's secrets |
| AWS Budgets | Emails when spending passes a limit | Made before anything else |
| Terraform | Describes all of the above in files | The whole setup can be deleted and rebuilt |
| GitHub Actions + OIDC | Deploys on push | GitHub gets a short-lived role, so no AWS key is stored anywhere |

**There is no VPC, on purpose.** Both Lambdas only call public addresses.
Putting them in a private subnet would need a NAT gateway, which costs money by
the hour and adds nothing here. Be ready to say that in an interview.

## How we work

**Decided 2026-11-26: Claude writes all the code; Cristian understands it.**
Priorities, in order: a résumé project that is live and does something useful,
then Cristian's learning. Cristian does not write code by hand, but must be able
to explain every part in an interview.

1. **Explain first.** Before any code, Claude says what it will do and what else
   was possible, in plain words.
2. **Small pieces.** One function or one AWS resource at a time, so each change
   can be read in a few minutes.
3. **Break it on purpose.** Every stage has something to break. Cristian guesses
   the cause from the error before Claude fixes it.
4. **Explain it back.** Answer the stage's questions from memory before ticking
   it off. A wrong answer means go back, not move on.
5. **Keep a log.** A few lines in [`docs/LOG.md`](LOG.md) per session: what was done, what
   broke, what was confusing. These become interview stories.

## Stage 0: sort out the AWS account

**Account opened 2026-11-26** through AWS's new sign-up ("new AWS experience",
with projects). It is on the **Free Plan: 100 USD credit, 182 days, no card**.
Spending stops when the credit or the time runs out, so a mistake cannot become
a bill. Version 1 is sized to stay inside the always-free amounts anyway.

**Region: `ap-southeast-2` (Sydney), fixed.** The new sign-up picks the region
and it cannot be changed. Only "activate advanced features" unlocks regions, and
that needs the account upgraded to paid first and removes the spend limit, so
we stay. Sydney is fine: the monitor only calls Cloudflare's public API. Every
service in the plan (Lambda, EventBridge, CloudWatch, SNS, S3, Systems Manager,
IAM, STS, Budgets) is on the new experience's Free Tier list. Still to check at
stage 5: whether AWS's managed guardrails allow a GitHub OIDC provider and role.

Setup:

- [ ] MFA on the root user. Stop using root after that.
- [ ] A budget alarm. Pick the number before you need it (5 USD is a fair start).
- [ ] Remove the old account's keys from `~/.aws` on this Mac.
- [x] (2026-11-26) Sign in with `aws login` (already in the installed CLI). It gives
      short-lived keys.
- [x] Use the profile `takko-ops` with region `ap-southeast-2`.

**Explain it back:** Why not use root every day? What is the difference between
an access key and a role? Does a budget alarm stop spending?

## Stage 1: find the incident in saved data

No AWS, no internet. Just Python and the files in [`fixtures/`](../fixtures/).

Cloudflare keeps about a month of this data, so the November incident would have
been gone by mid-December. It was saved on 2026-11-25:

- `d1-daily.csv`, `d1-hourly.csv`: database rows read and number of queries
- `workers-daily.csv`: requests per Worker
- `durable-objects-daily.csv`: room server time

All times are UTC. October 16 (the Durable Objects incident) was already too old
to save, so it can be written up but not replayed.

The feedback database, where the leaderboard lives:

| Day (UTC) | Rows read | Read queries | Rows per query |
|---|---:|---:|---:|
| Nov 16 | 10,351 | 1,588 | 7 |
| Nov 17 | 272,357 | 4,530 | 60 |
| Nov 18 | 1,483,738 | 6,406 | 232 |
| Nov 19 | 3,063,786 | 5,691 | 538 |
| Nov 20 | 5,453,895 | 6,536 | 834 |
| Nov 21 (fixed) | 86,082 | 1,857 | 46 |
| Nov 24 (school day) | 108,013 | 4,343 | 25 |

From Nov 18 to 20 the number of queries hardly moved. Each query just did more
work. That is why **rows per query** is the number to watch, and not total rows
or traffic.

A first rule was tried on the hourly file: alert when an hour has at least 100
queries and 100 or more rows per query. It first fires at 2026-11-18 00:00 UTC
(9:00 in Japan), two days before the limit was hit, and never outside Nov 18-20
in the saved month. **The rule was picked after seeing the answer**, so it still
has to prove itself on new weeks.

The 100-query floor matters. On Oct 28 the daily figure reached 158 rows per
query from only 18 queries.

**Built 2026-11-26.** Run these from the repo root:

```sh
python3 replay.py             # every hour that would alert
python3 replay.py --no-floor  # the same without the 100-query floor
python3 -m unittest -v        # the tests
```

| File | What it does |
|---|---|
| `usage_watch/rule.py` | The rule only: no files, no network. The Lambda will import this same file in stage 3. |
| `replay.py` | Reads a CSV, asks the rule about each hour, prints the alerts. |
| `tests/test_rule.py` | Small made-up hours (empty, busy but cheap, expensive, few queries) plus the real month. |

Why the rule sits in its own file: the part that decides is the part worth
testing, and it should not care whether the numbers came from a CSV (now) or
from Cloudflare's API (stage 2).

**Result:** 407 hours read, 29 alerts, all on the feedback database between
2026-11-18 00:00 and 2026-11-20 UTC. The first is 9:00 JST on Nov 18.

Without the floor there are 49 alerts. Two are false alarms (Oct 28 and Nov 15,
each from 5 queries). Two are real early signs on Nov 17 (93 and 42 queries,
just over 100 rows each), so the floor costs about two hours of warning. That
trade is a good interview answer: fewer false alarms for a slightly later
alert.

**Break it:** remove the floor (`--no-floor`) and look at the extra alerts.
Change `MIN_QUERIES` or `MAX_ROWS_PER_QUERY` in `rule.py` and watch which test
fails. Delete the `read_queries == 0` check and run the tests (dividing by zero).

**Explain it back:** Why a ratio? Why a floor? What kind of incident would this
rule miss?

## Stage 2: ask Cloudflare for live numbers

**Build:** `usage.py` sends one GraphQL request and prints the last full hour as
the same columns as the saved file. Python's standard library is enough. The
working query to copy from is `tools/scripts/analytics/d1.mjs` in the site repo.

Account and database IDs come from settings, never from the code, because the
repo will be public. Make a new Cloudflare token that can only read analytics.

**Break it:** wrong token, network off, a misspelled field. GraphQL can answer
200 with an `errors` list, so a 200 alone does not mean it worked.

**Explain it back:** What is in the request headers and body? Why read the last
full hour and not this one? What should happen when Cloudflare is down?

## Stage 3: put it on AWS by hand, once

Click through it in the console one time, so Terraform is not magic later.

**Build:** one Lambda (Python 3.14, to match this Mac), the token in Parameter
Store as a SecureString, a role, an hourly schedule, three metrics, their
alarms, one email.

| Metric | Alarm |
|---|---|
| `D1RowsPerQuery` (not sent when the hour is under the floor) | Yes |
| `D1RowsReadToday` (total since 00:00 UTC) | Yes, at half of the 5 million cap |
| `UsageWatchOk`, 1 after each good run | Yes, and missing data counts as bad |

The last one catches the monitor itself dying. Durable Object time and Worker
requests join later, each with an alarm at half of its daily cap. The site is on
Cloudflare's Free plan, where going over a cap means errors until 9:00 in Japan. Keep the total at 10 metrics and 10 alarms, the CloudWatch
free amount. Each different dimension value counts as another metric.

**Break it:** take away the role's permission to read the parameter and find the
error in the logs. Turn the schedule off and wait for the missing-data email.

**Explain it back:** What is the difference between the Lambda's role and the
Scheduler's role? Which exact actions does each need, and why not `*`? Why does
`D1RowsPerQuery` treat missing data as fine when `UsageWatchOk` does not?

**When it works, delete all of it.**

## Stage 4: rebuild it with Terraform

Terraform is not installed on this Mac yet.

**Build:** the same setup as code. State lives in an S3 bucket with
`use_lockfile` on (the older DynamoDB locking is deprecated). That bucket has to
exist before Terraform can use it, so it is made by hand, with versioning on.

**Break it:** change something in the console, run `terraform plan`, and read the
difference. Destroy everything and bring it back with one command.

**Explain it back:** What is state, and why must it not be public? What do plan
and apply each do? What happens if two people apply at once?

## Stage 5: deploy from GitHub

**Build:** GitHub Actions runs tests and `plan` on a pull request, and `apply` on
`main`. It signs in with OIDC.

The role's trust rule must name this repo and the `main` branch. GitHub repos
made after 2026-07-15 use a `sub` value with ID numbers in it, so copy the real
form from GitHub's page and do not trust an old tutorial. Pull requests get a
separate read-only role.

**Break it:** try to assume the deploy role from another branch. It must fail.

**Explain it back:** What does GitHub send, and what does AWS check? Why is this
safer than an access key in GitHub secrets? What could a stranger's pull request
do?

## Stage 6: class check

**Build:** a second Lambda that does, in order:

1. DNS: look up takkotaco.com
2. TCP and TLS: connect and check the certificate
3. WebSocket: upgrade at `/parties/abc-race/<code>`
4. Host: open a room. Join: add one student. Start: the student sees the race
   begin
5. Reset and close both sockets

It stops at the first failed step and reports that step's name and time. The
steps and messages to copy are in `tools/scripts/games/check-abc-race.mjs` in the site repo.

Python has no WebSocket client built in, so this Lambda has to be packaged with a
library. That is a lesson on its own.

**Rules, because real classes are using the same site:** a random room code and
a random host key every time. On `room_taken`, close and pick another code. Never
save a score. Retry once before calling it a failure, and alert after two failed
runs in a row.

It runs only in school hours, so "no data" at night is normal. Decide how its
alarm handles that before writing it.

**Break it:** run it against a local worker that is stopped, one that refuses the
upgrade, and one that never starts the race. Each must name a different step.

**Explain it back:** Walk through every packet-level step from name lookup to
first message. What does each failure look like? Why does a working web page not
prove the race works?

## Stage 7: status card

**Build:** both Lambdas write their own small JSON file to S3 and the portfolio
page reads them. Two files, so they never overwrite each other. The page must
load with the files missing, and must say so when the last check is old.

**Break it:** delete a file, put bad JSON in it, and set the time to last week.

**Explain it back:** What is CORS, and why does this need it? What is public in
that bucket, and what is not? How does the page know data is old?

## Stage 8: load test and write-up

**Build:** from the laptop, against a local copy with made-up scores: 30 students
save a score and open the board together. Run it on the code from before and
after the November 20 fix. The main result is rows read per class. Never aim it
at the live site.

Then one page per incident: what happened, how it was found, the fix, and which
alert covers it now.

**Explain it back:** Tell the November 20 story in two minutes without notes.

## Version 2: feedback inbox (after version 1 is live)

Decided 2026-11-26: part of Takko Ops, not a new project, and only after the
monitor is live. Today feedback comes from three places: the site's feedback
box and contact form (both already go to D1 and Discord) and ALTopedia comments
(email, if Cristian donates 5 USD there).

Sketch: a subdomain address such as `feedback@in.takkotaco.com` receives mail
through SES, which saves it to S3. That starts a Lambda, which stores each item
in DynamoDB. The site's two forms send a copy to the same place. One weekly
digest email. Student text stays private, never on the status card.

New ideas it adds: work that starts when something arrives (events), not on a
clock; SES, S3 events, DynamoDB.

Check before donating: does SES receive email in `ap-southeast-2`, and do the
account's managed guardrails allow it?

## For the résumé

Name: **Takko Ops: AWS monitoring for a live education site**

Put it on the résumé after stage 5, when it is live. Fill the blanks with real
numbers and remove anything not finished:

> Built and run AWS monitoring for a classroom site with ___ visits per school
> day (Lambda, EventBridge Scheduler, CloudWatch, SNS, IAM, Terraform, GitHub
> Actions OIDC). Replayed a real database incident to set the alert, which
> detects it ___ before the limit was reached.

Do not list Python as a skill: the code was written with an AI tool. Say so
plainly if asked; being able to explain it is the point.

## Words

- **Metric:** one number, recorded over time.
- **Alarm:** a rule about a metric.
- **Role:** a set of permissions that a program borrows for a short time.
- **Trust policy:** who may borrow a role. **Permission policy:** what the role
  may do.
- **OIDC:** a way for GitHub to prove who it is to AWS without a saved password.
- **State:** Terraform's record of what it made.
- **Fixture:** saved real data used for tests.
- **Least privilege:** only the permissions the job needs.

## Sources (checked 2026-11-25)

- [Cloudflare Workers](https://developers.cloudflare.com/workers/platform/pricing/) and [D1](https://developers.cloudflare.com/d1/platform/pricing/) limits
- [AWS Free Plan](https://docs.aws.amazon.com/awsaccountbilling/latest/aboutv2/free-tier-plans.html) and [FAQ](https://aws.amazon.com/free/free-tier-faqs/)
- [Lambda runtimes](https://docs.aws.amazon.com/lambda/latest/dg/lambda-runtimes.html)
- [Scheduler time zones](https://docs.aws.amazon.com/scheduler/latest/UserGuide/schedule-types.html)
- [CloudWatch pricing](https://aws.amazon.com/cloudwatch/pricing/)
- [Terraform S3 state](https://developer.hashicorp.com/terraform/language/backend/s3)
- [GitHub OIDC with AWS](https://docs.github.com/en/actions/how-tos/secure-your-work/security-harden-deployments/oidc-in-aws)
