# TechTriage user study protocol

**Goal:** measure whether TechTriage helps Student Technical Support staff find the
correct fix faster than their usual way, without losing accuracy.

## Participants

- 6–10 Student Technical Support staff who are **not** on the project.
- Mix of experience (at least one lead, at least one newer staff member).
- Voluntary; each person signs the consent form (`consent_form.md`) first.

## Design (within-subjects, counterbalanced)

Each participant does **10 tasks**: 5 their usual way and 5 with TechTriage.

| Participant | First block | Second block |
|---|---|---|
| P1, P3, P5, P7, P9 | Set A, usual way | Set B, TechTriage |
| P2, P4, P6, P8, P10 | Set B, usual way | Set A, TechTriage |

Switching which task set goes with which condition means a "harder set" can't make
either condition look better. Tasks are in `tasks.csv`.

**Usual way** = anything they normally use: Google, Stanford help pages, Slack
bookmarks, their notes. No asking coworkers during the timed part (note if they say
they would).
**TechTriage** = the deployed app; they may also open its source links.

## Procedure (about 25 minutes per person)

1. **Intro (2 min).** Explain the study, hand over the consent form, answer questions.
2. **Practice (2 min).** One untimed practice question in TechTriage so the interface
   isn't new during timing.
3. **Block 1 (about 7 min).** For each task: read the scenario aloud from the Study Timer
   page, press **Start**, they search and say the fix out loud, press **Found it** when
   they say they're done. Record their answer, where they found it, and confidence.
   Ask them to think aloud; jot down quotes in `observation_log.md`.
4. **Block 2 (about 7 min).** Same with the other condition and other task set.
5. **Survey (3 min).** `survey.md`, filled in privately.
6. **Interview (4 min).** `interview_script.md`. Write down quotes word for word.
7. **Download the study log** from the Study Timer page before closing.

Tell the participant what they're trying to do (the scenario), never how to do it.

## What we measure

| Measure | How | Success criteria |
|---|---|---|
| Time to fix | Study Timer seconds, per task | ≥ 30% less mean time with TechTriage |
| Correctness | Grade each answer against `key_answer` in `tasks.csv` (correct / partly / wrong) | TechTriage correctness ≥ usual way |
| Confidence | 1–5 per task | Reported, no fixed target |
| Usefulness | Survey questions 1–6 | Most staff agree they'd keep using it |
| Real use | `feedback.csv` from shifts (rating, escalations) | Majority 👍 or "partly" |

Analyze with `python study/analyze_study.py logs/study_log.csv study/grades.csv`.

## Ethics notes

- Scenarios are made up and contain no student information.
- Participants can stop at any time; their data is then deleted.
- Logs store participant codes (P1…), never names.
