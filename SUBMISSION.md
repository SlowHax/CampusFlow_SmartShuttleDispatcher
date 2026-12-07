# CampusFlow — Submission Checklist

**Student:** Mark Sabadosh  
**Course:** CISC 121, Queen's University  
**Current status:** GitHub publication and Render deployment are complete and verified. Mark has confirmed his review and understanding of the code. Final onQ submission remains pending.

The supplied `Project Guidelines --F26.pdf` specifies **onQ submission of a GitHub repository link and a Render app link** on page 1. Page 2 lists the repository deliverables; pages 4–6 describe the documentation and rubric. The separate README template's Hugging Face heading does not replace the PDF's Render requirement.

## 1. Review the Local Project

- [x] Include `app.py`, `merge_sort.py`, `test_merge_sort.py`, `requirements.txt`, `README.md`, and genuine screenshots.
- [x] Explain the problem, Merge Sort choice, input rules, stable ties, four computational thinking pillars, flowchart, and complexity.
- [x] Record actual expected/actual test results: 117 unit tests passed in the project environment and a fresh installation on December 5, 2026. Browser/API checks and screenshots are described in the README.
- [x] Credit Mark Sabadosh and disclose the full AI assistance in the README and [AI_CONTRIBUTIONS.md](AI_CONTRIBUTIONS.md). Mark explicitly approved updating the previously frozen acknowledgment.
- [x] Mark confirms that he has reviewed and understands the code and can explain it, including Merge Sort, validation, recorded steps, and tests. Confirmation received December 7, 2026.

## 2. Publish to GitHub — Complete

- [x] Confirm the intended GitHub account: [SlowHax](https://github.com/SlowHax).
- [x] Verify the publishing connection identifies SlowHax. The user approved the existing public repository `SlowHax/CampusFlow_SmartShuttleDispatcher`.
- [x] Publish the source, tests, requirements, documentation, and screenshots. Local environments, caches, and agent instructions are excluded from the current publication files.
- [x] Record the actual repository URL in the README and below.
- [x] Verify GitHub renders the README, three embedded screenshots, and Mermaid diagram; check local relative file/image links in the downloaded copy.
- [x] Verify the public repository opens without signing in, so viewing it does not require an invitation.
- [x] Download the published application and verify all 26 content hashes and 117 passing tests on December 7, 2026. The later Render startup changes are checked separately below.

## 3. Deploy to Render — Complete

- [x] Prepare `render.yaml` for a Free Python web service, `.python-version` for Python 3.12.14, and the app's Render host/port settings.
- [x] Rerun all 117 unit tests and verify a temporary server using Render-style environment settings locally. This is not verification of the hosted app.
- [x] Create or connect the Render service to the intended GitHub repository and verify its actual configuration.
- [x] Verify the service uses the Free compute plan. No paid service was activated.
- [x] Deploy the intended revision successfully and record the real HTTPS Render URL in the README and below.
- [x] Open that URL in a fresh browser session and verify a normal ranking, a tie, an all-zero case, invalid input, sample generation, and clearing.
- [x] Verify the deployed chart, Previous/Next/Reset, Play/Pause/Replay, speed control, comparison count, and independent sessions.
- [x] Check the narrow layout and document the actual deployment test results. Local tests alone do not establish deployed behavior.
- [x] Publish the final README with both working links, and check them again from GitHub.

## 4. Submit Through onQ

- [ ] Open the current CISC 121 project assignment in onQ and check its deadline and any additional instructor announcements or required fields. Those details are not included in the supplied PDF.
- [x] Confirm the GitHub and Render links below are final and accessible. Reopen both before submitting.
- [ ] Submit the GitHub repository URL and Render app URL in the fields or format requested by onQ. If the live assignment asks for additional files, include those too.
- [ ] Complete any final confirmation step and retain the onQ receipt or submission confirmation. Only mark the project submitted after that evidence is visible.

## Final Link Record

| Item | Value |
| --- | --- |
| GitHub repository | [SlowHax/CampusFlow_SmartShuttleDispatcher](https://github.com/SlowHax/CampusFlow_SmartShuttleDispatcher) — public, published, and checked. |
| Render application | [CampusFlow](https://campusflow-smart-shuttle-dispatcher.onrender.com) — live, Free plan, verified December 7, 2026. |
| Published application verified | December 7, 2026 — fresh download and 117 passing tests. Render startup changes also pass 117 tests and a local HTTP/API check; the live deployment passed 16 browser groups and additional HTTP/API checks. |
| onQ submission confirmation | Pending — not submitted. |

When the links have been verified, the submission text can follow this format, adjusted to the live assignment's fields:

```text
Mark Sabadosh — CISC 121
CampusFlow — Smart Shuttle Dispatcher
Problem: Shuttle Stop Crowd Ranking
Algorithm: Stable descending Merge Sort
GitHub repository: https://github.com/SlowHax/CampusFlow_SmartShuttleDispatcher
Render application: https://campusflow-smart-shuttle-dispatcher.onrender.com
```

Do not submit `localhost` or `127.0.0.1` as the Render link; those addresses open only the local preview.
