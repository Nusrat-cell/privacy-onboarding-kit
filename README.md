# privacy-onboarding-kit

A small Python toolkit for the first weeks of a privacy platform rollout, the stretch between "we signed the contract" and "the team can run this without us". It checks a register of processing activities, screens for impact assessments, tracks requests from people against the one-month clock, and lays out the onboarding plan with a weekly red, amber and green status.

I built it to understand what a customer actually has to get right in a GDPR tool rollout, so every check is tied to the article it comes from.

## Run it

```
pip install -r requirements.txt
python -m privkit.report data 2026-12-03
python -m privkit.report plan 2026-12-07
python -m pytest
```

The demo data is a made-up company with seven activities and six requests, written so that each rule fires at least once.

## What it checks

| Area | Rule | Article |
|---|---|---|
| Register | Lawful basis must be one of the six; retention must be a real period | 6(1), 30 |
| Register | Special category data gets a note that a second condition is needed | 9 |
| Transfers | Outside the EEA: adequacy, or SCC or BCR recorded. Derogations are flagged as a fix | Chapter V, 49 |
| Processors | A processor with no signed agreement blocks the activity | 28 |
| DPIA | The three automatic cases, plus the "two or more risk criteria" rule from the regulators' guidance | 35 |
| Requests | One month from receipt; three months only if the case is complex and the person was told in time | 12(3) |
| Breaches | 72 hours from becoming aware, unless harm is unlikely; tell people if the risk is high | 33, 34 |
| Plan | Seven phases laid end to end on working days, with a red, amber, green rule | n/a |

## What worked

Keeping every rule small and testable. The request clock looked easy until I tried month ends: 31 January plus a month is 28 February, and a complex case started on 30 November runs to 28 February, not 2 March. The tests for that came from getting it wrong first.

The report groups findings as block, fix and note. In a kick-off meeting people only fight about the blockers, so showing those first kept the room on the right things.

## What did not

My first draft marked the extension of a complex request as automatic. It is not. The person has to be told within the first month, so the code only counts the extra two months when that has happened.

The adequacy list is hard coded and short. It changes, so a real engagement checks the Commission's current decisions before trusting the transfer check. I left a note in the code rather than pretend it is complete.

The red, amber and green rule is a straight line between start and end. Real phases are lumpier than that, so treat the colour as a prompt to ask a question, not as the answer.

## Not covered

Cookie scanning, data discovery inside real systems, and the legal judgement on lawful basis. This tool tells you where to look, not what the answer is.
