# CampusFlow: Development and AI Contribution Record

**Student author:** Mark Sabadosh  
**Course:** CISC 121, Queen's University

The project permits AI use up to Level 4, including end-to-end coding assistance with full disclosure. This record supplements the [README acknowledgment](README.md#author--ai-acknowledgment) and distinguishes the student's confirmed contributions from assistance provided by OpenAI ChatGPT/Codex.

**Student contributions:** Mark Sabadosh contributed to the initial parts of the code, selected the project problem, algorithm, data structure, GUI/visualization/testing tools, deployment target, and phased workflow, and directed development through requirements, feedback, and approvals. He provided the GitHub repository, connected his GitHub and Render accounts, and approved publication and deployment. Codex performed the file uploads and created and deployed the Render service through those connected accounts, as recorded below.

**Student understanding and review:** On December 7, 2026, Mark confirmed that he had reviewed all of the code, understands it, and can explain how it works, including Merge Sort, validation, recorded steps, visualization, and tests. He remains responsible for the accuracy and integrity of the submission.

| Phase | Codex contribution | Verification performed |
| --- | --- | --- |
| Initial planning | Inspected starter files and the supplied guidelines/template; developed the computational thinking plan, input assumptions, stable tie policy, flowchart, complexity analysis, and proposed tests. | Read the six-page guidelines and README template. No execution results were claimed at that stage. |
| Merge Sort | Implemented manual stable descending Merge Sort, independent execution snapshots, and sorting/history tests. | 22 tests passed; fixed an incorrect expected comparison count in an initial test. |
| Input validation | Implemented parsing, bounded input rules, duplicate-name checks, random samples, and parser/integration tests. | Full suite reached 45 passing tests. |
| Gradio interface | Built Blocks layout, recommendations, per-session state, and clearing behavior; configured local dependencies. | 61 tests and 10 browser checks passed. Fixed delayed edit events clearing newly computed results. |
| Step visualization | Added Matplotlib charts, actual-event explanations, growing merge display, and Previous/Next/Reset. | 85 tests and 12 browser checks passed. Changed chart output from SVG to PNG after a browser rendering failure. |
| Playback and visual design | Added Play/Pause/Replay, speed control, cumulative comparison counts, responsive cards, contrast, keyboard focus, and chart scrolling. | 103 tests and 16 browser checks passed, with additional desktop/mobile/dark layout checks. |
| Comprehensive testing | Added 14 verification/regression tests; fixed paste/deletion handling using the textbox change event and matching-text guards. | 117 tests passed in the project environment and a fresh dependency installation. Checked 1,093 small inputs, seeded traces, comparison bounds, 12 new browser/API groups, and 16 rerun interface checks. |
| Documentation | Organized the README, explained the worked example and rubric evidence, verified the flowchart/links, and prepared the submission checklist. | Checked 34 local links, rendered the Mermaid diagram, and executed the worked example. |
| Final acknowledgment review | Read the syllabus and rechecked the project guidelines, then updated the acknowledgment with Mark's explicit permission to disclose the full AI assistance and his confirmed initial coding contribution and understanding. | Compared the disclosure with the development record. A source audit passed the documented algorithm restrictions. No application code changed, and the unit/browser suites were not rerun for these documentation edits. |

Substantial portions of the completed application, tests, visual styling, documentation revisions, and debugging above were generated or revised with AI assistance. The original README also credited earlier ChatGPT brainstorming and computational thinking support. The automated tests and browser/deployment checks in this record were executed by Codex using development tools.

Screenshots are actual browser captures, not generated mockups. Python's built-in sorting is used only as a testing reference. Browser automation tooling was used for verification and is not an application dependency.

**Remaining work:** Final onQ submission. GitHub publication and Render deployment are verified, and Mark has confirmed his review and understanding. The project has not yet been submitted through onQ.
