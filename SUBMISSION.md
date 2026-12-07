# CampusFlow — Submission Checklist

**Student:** Mark Sabadosh  
**Course:** CISC 121, Queen's University  
**Current status:** Phase 9 is complete: the project is published on GitHub and verified from a fresh download. Render deployment and onQ submission are pending.

The supplied `Project Guidelines --F26.pdf` specifies **onQ submission of a GitHub repository link and a Render app link** on page 1. Page 2 lists the repository deliverables; pages 4–6 describe the documentation and rubric. The separate README template's Hugging Face heading does not replace the PDF's Render requirement.

## 1. Review the Local Project

- [x] Include `app.py`, `merge_sort.py`, `test_merge_sort.py`, `requirements.txt`, `README.md`, and genuine screenshots.
- [x] Explain the problem, Merge Sort choice, input rules, stable ties, four computational thinking pillars, flowchart, and complexity.
- [x] Record actual expected/actual test results: 117 unit tests passed in the project environment and a fresh installation on December 5, 2026. Browser/API checks and screenshots are described in the README.
- [x] Credit Mark Sabadosh and retain the README author/AI section exactly as requested. Subsequent contributions are summarized in [AI_CONTRIBUTIONS.md](AI_CONTRIBUTIONS.md).
- [ ] Mark reviews the code, README, and public contribution record and can explain the main functions and stable tie rule. This review has not been confirmed.

## 2. Publish to GitHub — Complete

- [x] Confirm the intended GitHub account: [SlowHax](https://github.com/SlowHax).
- [x] Verify the publishing connection identifies SlowHax. The user approved the existing public repository `SlowHax/CampusFlow_SmartShuttleDispatcher`.
- [x] Publish the source, tests, requirements, documentation, and screenshots. Local environments, caches, and agent instructions are excluded from the current publication files.
- [x] Record the actual repository URL in the README and below.
- [x] Verify GitHub renders the README, three embedded screenshots, and Mermaid diagram; check local relative file/image links in the downloaded copy.
- [x] Verify the public repository opens without signing in, so viewing it does not require an invitation.
- [x] Download the published application and verify all 26 content hashes and 117 passing tests on December 7, 2026. Later status edits change documentation only.

## 3. Deploy to Render — Following Phase

- [ ] Connect the intended GitHub repository and configure a Python web service for this Gradio app, including its host/port and dependency installation.
- [ ] Confirm any plan or cost choice before activating a paid service.
- [ ] Deploy the intended revision successfully and record the real HTTPS Render URL in the README and below.
- [ ] Open that URL in a fresh browser session and verify a normal ranking, a tie, an all-zero case, invalid input, sample generation, and clearing.
- [ ] Verify the deployed chart, Previous/Next/Reset, Play/Pause/Replay, speed control, comparison count, and independent sessions.
- [ ] Check the narrow layout and document the actual deployment test results. Local tests alone do not establish deployed behavior.
- [ ] Publish the final README with both working links, and check them again from GitHub.

## 4. Submit Through onQ

- [ ] Open the current CISC 121 project assignment in onQ and check its deadline and any additional instructor announcements or required fields. Those details are not included in the supplied PDF.
- [ ] Confirm both links below are final and accessible; replace every pending value before submission.
- [ ] Submit the GitHub repository URL and Render app URL in the fields or format requested by onQ. If the live assignment asks for additional files, include those too.
- [ ] Complete any final confirmation step and retain the onQ receipt or submission confirmation. Only mark the project submitted after that evidence is visible.

## Final Link Record

| Item | Value |
| --- | --- |
| GitHub repository | [SlowHax/CampusFlow_SmartShuttleDispatcher](https://github.com/SlowHax/CampusFlow_SmartShuttleDispatcher) — public, published, and checked. |
| Render application | Pending — not deployed yet. |
| Published application verified | December 7, 2026 — fresh download, 26 matching files, 117 passing tests; subsequent changes are documentation only. |
| onQ submission confirmation | Pending — not submitted. |

When the links have been verified, the submission text can follow this format, adjusted to the live assignment's fields:

```text
Mark Sabadosh — CISC 121
CampusFlow — Smart Shuttle Dispatcher
Problem: Shuttle Stop Crowd Ranking
Algorithm: Stable descending Merge Sort
GitHub repository: [insert the verified repository URL]
Render application: [insert the verified Render URL]
```

Do not submit `localhost` or `127.0.0.1` as the Render link; those addresses open only the local preview.
