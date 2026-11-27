# Log

A few lines per session: what was done, what broke, what was confusing.

## 2026-11-26

- Opened the AWS account (new sign-up, Free Plan, 100 USD, 182 days). The region
  is fixed at Sydney; activating advanced features would have meant a paid
  account, so we stayed.
- Signed in from the command line with `aws login` (profile `takko-ops`). The
  CLI gets a role with short-lived keys, not the root login.
- Stage 1 built: `usage_watch/rule.py`, `replay.py`, 7 tests. The rule fires
  first at 9:00 JST on Nov 18, about two days before the limit.
- Found without the 100-query floor: 2 false alarms, but also 2 real early
  signs on Nov 17. The floor costs about two hours of warning.
- Explain it back (first try):
  1. Rows per read: right idea (reads stay flat, each read does more work).
     Missed: total rows also climbs on a busy normal day, so it cannot tell busy
     from broken. The ratio can.
  2. The floor: mixed up the two numbers. 100 rows per read is the "too much
     work" line; the floor is 100 *reads*, so a few odd reads cannot swing the
     average (Oct 28: 5 reads, 516 rows each).
  3. What it misses: right, a slow creep that stays under 100 rows per read.
     Also missed: a flood of cheap reads (a bot or a loop) keeps the ratio low;
     and nothing here watches writes, Worker requests or room server time yet.
- Moved from the site repo into this repo.
