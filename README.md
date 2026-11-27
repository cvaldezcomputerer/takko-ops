# Takko Ops

AWS monitoring for [takkotaco.com](https://takkotaco.com), a live English
learning site used by Japanese school classes.

In November 2026 one database query got slower every day until the site used up
its daily database limit in the middle of a school week. Takko Ops watches for
that kind of problem and emails before the limit is reached. Replayed on the
saved data, its rule fires about two days early.

**Status:** stage 1 of 8 (the rule and its replay, no AWS yet).

## Run it

```sh
python3 replay.py          # hours in the saved month that would alert
python3 -m unittest -v     # tests
```

Python 3.12 or newer, standard library only.

## Planned AWS parts

EventBridge Scheduler, Lambda (Python), Systems Manager Parameter Store,
CloudWatch metrics and alarms, SNS, S3, IAM, Budgets, Terraform, GitHub Actions
with OIDC.

The full build guide, with the reasons behind each part, is
[docs/guide.md](docs/guide.md).
