# CampusFlow — Smart Shuttle Dispatcher

**Course:** CISC 121, Queen's University  
**Status:** GitHub publication and Render deployment are complete. All 117 local unit tests passed; the live app passed 16 browser check groups and additional HTTP/API checks on December 7, 2026. Mark has confirmed that he reviewed and understands the code. Final onQ submission remains pending.

**Live app:** [Open CampusFlow](https://campusflow-smart-shuttle-dispatcher.onrender.com)

[Demo](#demo-screenshots) · [Run locally](#steps-to-run-locally) · [Computational thinking](#problem-breakdown--computational-thinking) · [Testing](#testing-and-verification) · [Submission checklist](SUBMISSION.md)

## Chosen Problem

Campus shuttle stops can become overcrowded when many students are waiting for transportation. CampusFlow ranks stops by crowd count and recommends where an additional shuttle should be sent, while explaining the sorting process step by step.

Data is entered manually or generated for demonstration; no CSV/JSON files or external data source are required. Sample campus names are illustrative labels, not a verified shuttle route or live crowd feed.

## Demo Screenshots

These are genuine captures of the live Render app on December 7, 2026. The first two use the four-stop example below; the completed run uses A 1/B 2.

![CampusFlow with dispatch results beside the sorting player, speed control, and comparison count](screenshots/render-desktop.png)

![CampusFlow building a merged group with orange bars and one of five comparisons displayed](screenshots/render-merging.png)

![CampusFlow completing a two-stop playback and offering Replay](screenshots/render-completed.png)

[Live Render app at 390 pixels](screenshots/render-mobile.png).

Earlier local captures: [Initial guidance](screenshots/phase6-empty.png) · [390-pixel layout](screenshots/phase6-mobile.png) · [Dark appearance](screenshots/phase6-dark.png) · [Input validation](screenshots/phase6-validation.png).

Additional testing evidence: [31-stop validation error](screenshots/phase7-validation.png) · [All four input limits together](screenshots/phase7-boundaries.png) · [320-pixel layout and keyboard focus](screenshots/phase7-narrow.png).

## Project Files

| File | Responsibility |
| --- | --- |
| [app.py](app.py) | Parse input, recommend a stop, draw charts, and manage the Gradio interface and session state. |
| [merge_sort.py](merge_sort.py) | Manually sort tuples and record actual execution events independently of the interface. |
| [test_merge_sort.py](test_merge_sort.py) | Run 117 unittest tests for sorting, validation, recommendations, history, charts, and playback. |
| [requirements.txt](requirements.txt) | Pin the Gradio and Matplotlib runtime dependencies. |
| [.python-version](.python-version) | Select the verified Python 3.12.14 runtime on Render. |
| [render.yaml](render.yaml) | Describe the Free Python web service, build/start commands, and health check. |
| [screenshots/](screenshots/) | Real browser captures used as visual evidence. |
| [SUBMISSION.md](SUBMISSION.md) | Track GitHub, Render, and onQ hand-in steps. |
| [AI_CONTRIBUTIONS.md](AI_CONTRIBUTIONS.md) | Summarize actual AI assistance and development verification. |
| [.gitignore](.gitignore) | Exclude local Python environments and generated caches. |

## Chosen Algorithm: Merge Sort

Merge Sort is the only sorting algorithm. It divides a list into smaller halves, sorts those halves recursively, and merges them into descending order. Its divide-and-merge structure is suitable for a visual explanation, and its predictable O(n log n) core running time suits ranking a list of stops.

The sort is **stable**: when two stops have equal crowd counts, the merge takes the stop from the left half first. This preserves original input order instead of introducing an alphabetical tie-breaker. The input does not need to be sorted beforehand.

Sorting is implemented manually without `sorted()`, `list.sort()`, or library sorting functions. The guidelines also list `in` among prohibited shortcuts (page 3); application and algorithm code use index-based `while` loops and direct comparisons. Built-in sorting is used only as a reference for test results.

### Implemented Sorting Functions

```python
ranked_stops, steps = merge_sort(stops)
```

`merge_sort()` copies the input, starts recursion, records completion, and returns the ranking and history. `_sort_segment()` sorts a segment of that working list and returns control to its caller. `_record_step()` saves independent list copies so later changes cannot overwrite earlier history. A leading underscore marks a helper intended for use inside its module.

For example, merging `[("A", 20)]` and `[("C", 20)]` chooses A first because the comparison uses `>=`. Applying that tie rule at every merge preserves stability throughout the sort.

Each step is a dictionary containing `event`, `stops`, `start`, `end`, `middle`, `depth`, `compared_indices`, `merged`, and `explanation`. The `end` index is excluded, as with Python slicing. Events are `divide`, `base_case`, `compare`, `merge`, `merged`, and `complete`. A `merge` event shows one append to the temporary group; `merged` shows that completed group written back to the working list.

## Assumptions and Preconditions

The algorithm accepts a **list of tuples**, each containing a stop name and a non-negative integer count:

```python
[("Victoria Hall", 35), ("ARC", 58), ("Stauffer Library", 12)]
```

| Input or situation | Application behavior |
| --- | --- |
| Custom input | One `stop name, crowd count` pair per line. Reject non-text input; treat `None` as missing input. |
| Stop names | Strip outer whitespace; require 1–60 printable characters. Accents and punctuation are allowed. Reject control characters. Commas separate fields. |
| Crowd counts | Accept integers from 0 to 10,000 written using ASCII digits `0-9`. Trim surrounding whitespace and allow leading zeros. Reject signs, decimals, scientific notation, missing values, words, NaN, infinity, and other digit characters. |
| Malformed record | Identify the affected line and reject the entire submission; do not return partial data. |
| Blank lines | Ignore blank lines while retaining their line numbers for errors. Require at least one stop. |
| Duplicate counts | Allow them and preserve the original order of tied stops. |
| Repeated stop names | Reject names that match after trimming and case-insensitive comparison. Each entry represents one estimate for a distinct stop. |
| Submission limits | At most 30 stops and 10,000 total input characters. These are demonstration limits, not shuttle capacities. |
| Empty list at algorithm level | Return an empty ranking and record base case/completion with zero comparisons. The interface rejects empty input. |
| One stop | Preserve it with zero comparisons. Recommend it only if its count is positive. |
| All counts zero | Preserve order and explain that no additional shuttle is needed based on these counts. |
| Highest count tied | Recommend the first tied stop in input order and explain which stops share that count. |

`parse_stop_data()` enforces these rules before sorting. The sorting function itself assumes valid tuples and does not validate names or counts. It retains repeated tuples in algorithm-level tests; duplicate-name rejection belongs to the input layer. Sorting leaves the caller's input unchanged.

The recommendation considers crowd size only. It assumes an extra shuttle is available and does not model travel time, capacity, accessibility, weather, or schedules. This is an educational ranking tool, not a live dispatcher.

### Input Parsing

`parse_stop_data()` splits text into lines and each non-blank line into two fields, validates both fields, converts the count, and appends `(stop_name, crowd_count)` in input order. It uses `casefold()` and an index-based loop to compare each name with earlier names.

Invalid input raises `ValueError`. For example, `ARC, -1` produces `Line 1: crowd count must be a whole number from 0 to 10,000, using digits 0-9 only.` The GUI displays the message and clears old results. `_parse_crowd_count()` checks significant-digit length before conversion, so very long numbers cannot bypass validation or trigger an oversized conversion.

`generate_sample_data()` returns four editable lines for Victoria Hall, ARC, Stauffer Library, and Mitchell Hall, with random counts from 0 to 100. Generated and custom data use the same parser. These are illustrative estimates, not live data.

## Using the Gradio Interface

1. Enter one stop/count pair per line, or select **Generate sample**.
2. Select **Rank stops** to validate, sort, and display the final ranking and recommendation.
3. Use **Previous** and **Next** to inspect saved steps, or **Play** to advance automatically. **Pause** holds the current step; **Replay** restarts a completed run.
4. Set **Playback speed** from 0.5× to 2×. **Comparisons** shows the current cumulative count and total; the progress bar shows the replay position.
5. **Reset** returns to the first recorded step and pauses playback while retaining the final ranking.
6. Correct errors shown in **Status** and rank again. Editing, pasting, deleting, generating another sample, or selecting **Clear data** clears the old run and stops playback.

Desktop cards place input and dispatch results beside the sorting player. On narrow screens the cards stack; scroll within the chart or table to see content outside its panel. The interface supports light/dark appearance, keyboard controls, and expandable help.

`build_app()` constructs Gradio Blocks without launching a server on import. `rank_stops()` joins validation, sorting, recommendations, and table formatting. `gr.State(value=new_session_state)` creates separate state for each session: `ranked_stops`, `steps`, `step_index`, `input_text`, `status`, `playing`, and `comparison_counts`. Reloading starts a fresh session; no results are stored permanently.

`clear_results()` responds to `Textbox.change`, including paste and deletion. It preserves an already processed matching input, preventing a delayed edit event from erasing a new result. `load_sample()` and `clear_form()` save their new text/status so their programmatic changes also preserve the intended messages. Related actions share a queue group and cancel pending input/timer events. Speed settings remain unchanged when a run is cleared.

Implementation references: [Gradio Blocks](https://gradio.app/docs/gradio/blocks), [session State](https://gradio.app/docs/gradio/state), [Textbox events](https://gradio.app/docs/gradio/textbox), and [Dataframe](https://gradio.app/docs/gradio/dataframe).

## Problem Breakdown & Computational Thinking

### Decomposition

1. Collect custom or generated stop data.
2. Validate fields and build a list of tuples.
3. Divide a segment into halves until each has at most one stop.
4. Recursively sort each half.
5. Merge halves using crowd count, choosing the larger count and the left stop on a tie.
6. Record real recursion, comparison, merge, and completion events.
7. Display those events with a chart, explanations, and controls.
8. Show the ranking and explain the dispatch recommendation.

### Pattern Recognition

- Every non-trivial segment repeats the same split, recursively sort, and merge procedure.
- Merging repeatedly compares the next unused stop from each half. Each choice advances one index; once a half is exhausted, copy the remaining stops from the other half.
- Choosing the left stop on a tie at every merge preserves the same input-order rule throughout the algorithm.

### Abstraction

- **Keep:** each stop's name and crowd count. Compare only the count but move the complete tuple.
- **Show:** list order, active segment, split, compared stops, merged group, step number, and explanation.
- **Hide:** memory details and unrelated transport factors. Recursion depth is explained without requiring a recursion tree.
- **Separate:** `merge_sort.py` produces results and events; `app.py` handles validation, GUI, plotting, navigation, and recommendations.

### Algorithm Design

The main flow is **input → validation → Merge Sort with recorded events → interactive explanation and results**.

1. For zero or one stop, record a base case and return to the caller.
2. Otherwise find the midpoint, record the split, and recursively sort both halves.
3. While both halves contain unused stops, record their next comparison. Choose the larger count, choosing the left on equality, and record the append.
4. Record the remaining appends after one half is exhausted, without counting them as comparisons.
5. Write the completed group back to the working list and record the new order.
6. After the outermost call returns, record completion and return the ranking and history.

```mermaid
flowchart TD
    A[Enter stop data or generate a sample] --> B[Parse and validate input]
    B --> C{Valid non-empty input?}
    C -->|No| D[Show a helpful message]
    D --> A
    C -->|Yes| E[Create working copy and empty step history]
    E --> F[Call Merge Sort]
    subgraph MS[Merge Sort procedure]
        F --> G{Segment has at most one stop?}
        G -->|Yes| H[Record base case and return to caller]
        G -->|No| I[Record split into left and right halves]
        I --> J[Call this procedure for each half]
        J --> K[Compare next counts and record each choice]
        K --> L[Larger count first; choose left on a tie]
        L --> M[Append remaining stops and record each append]
        M --> N[Write back merged segment, record it, and return to caller]
    end
    H --> O[After the outermost call returns, record completion]
    N --> O
    O --> P[Store steps and current index in session state]
    P --> Q[Show chart, explanation, ranking, and recommendation]
    Q --> R{Navigation action}
    R -->|Previous or Next| S[Move within recorded step bounds]
    R -->|Reset| T[Return to the first recorded step]
    R -->|Play or Pause| U[Toggle playback for this session]
    U --> V{Timer ticks while playing?}
    V -->|Yes| W[Advance one event; stop at the last event]
    V -->|No| Q
    W --> Q
    S --> Q
    T --> Q
```

Recursive helpers update the working list and return control to their caller. Only the outer `merge_sort()` returns the final ranking/history; results are displayed after it finishes. The interface rejects empty input, while the algorithm supports an empty list directly. Diagram reference: [Mermaid flowcharts](https://mermaid.js.org/syntax/flowchart.html).

### Worked Example

Paste this into the input box and select **Rank stops**:

```text
Victoria Hall, 35
ARC, 58
Stauffer Library, 12
Mitchell Hall, 46
```

| Rank | Shuttle stop | Crowd count |
| --- | --- | ---: |
| 1 | ARC | 58 |
| 2 | Mitchell Hall | 46 |
| 3 | Victoria Hall | 35 |
| 4 | Stauffer Library | 12 |

The recommendation is **ARC**. This run records **24 steps and five crowd comparisons**. Steps include divisions, base cases, comparisons, individual appends, completed writebacks, and completion, so a step is not always a comparison.

One comparison sorts each pair. The final merge compares 58 with 46, then 35 with 46, then 35 with 12, and appends the remaining stop. That makes five comparisons overall.

### Visualization and Playback

Each snapshot copies the full current list and growing merged group during actual execution. The chart shows saved stop order from top to bottom. **Merged group so far** shows the temporary group until it is written back; the final ranking remains fixed during replay.

| Color or marker | Meaning |
| --- | --- |
| Blue | Active division or single-stop base case. |
| Orange | Comparison, merge append, or completed intermediate merge. |
| Green | Entire list sorted. |
| Gray | Outside the active segment. |
| Dark outlines | The two stops being compared. |
| Dashed line | Boundary between the left and right halves. |
| Colored dots | Visible representation of zero crowds. |

Long labels wrap and dollar signs remain literal text. PNG output works in the browser. Figures are created directly rather than retained in pyplot's figure list, and are not stored in session state. Tall charts scroll within a 460-pixel panel; a 600-pixel minimum image width keeps labels readable on narrow screens.

`previous_step()`, `next_step()`, and `reset_steps()` change only the stored index and pause playback. Indices are clamped to the saved range. All controls are disabled without history; Previous is disabled at the first step, Next at the last. Reset is disabled when already paused at the first step. A single stop has two events: base case and completion.

`toggle_playback()` controls the session's `playing` flag; `advance_playback()` advances one event per active timer tick and stops at the last event. Replay reuses the history rather than rerunning Merge Sort. Late ticks cannot move a paused run. `playback_interval()` validates speeds from 0.5 to 2 and returns `1 / speed` seconds. Actual displayed timing also includes rendering and queue overhead.

`count_comparisons()` builds cumulative counts from actual `compare` events. Moving backward rewinds the displayed count. The four-stop example totals five comparisons, A 1/B 2 totals one, and a single stop totals zero. The optional recursion tree is not implemented; recursion depth appears in the explanation.

References: [Gradio Plot](https://gradio.app/docs/gradio/plot), [Gradio Timer](https://gradio.app/docs/gradio/timer), [Matplotlib horizontal bars](https://matplotlib.org/stable/api/_as_gen/matplotlib.axes.Axes.barh.html), and [figures in web applications](https://matplotlib.org/stable/gallery/user_interfaces/web_application_server_sgskip.html).

## Time and Space Complexity

Let **n** be the number of stops, **m** the input-text length, and **s** the number of recorded events.

| Part | Time | Additional space | Reason |
| --- | --- | --- | --- |
| Core Merge Sort | O(n log n), best/average/worst for n ≥ 2 | O(n), including O(log n) recursion depth | Each level merges O(n) records over O(log n) levels. Empty/single lists take O(1). |
| Recorded visualization | O(n² log n) total | O(n² log n) stored history | Each of O(n log n) events copies a full O(n) list; this is extra educational overhead. |
| One chart update | O(n) preparation | O(n) display data | One bounded-label bar/record per stop; plotting/serialization also incur library overhead. |
| Comparison counter | O(s) once per run; O(1) lookup | O(s) | Store cumulative comparison counts for every event. |
| Input parsing | O(m + n²) | O(m + n) | Scan text and check each bounded-length name against earlier names. |

The core sorting space cost is O(n); it must not be confused with the larger saved-history cost. The app limits demonstrations to 30 stops. Navigation updates the index without sorting again, followed by rendering and Gradio state/output processing.

## Testing and Verification

On **December 5, 2026**, all **117 unittest tests passed** in both the project environment and a fresh environment installed only from `requirements.txt`, using Python 3.12.14 on Windows, Gradio 6.33.0, and Matplotlib 3.11.2.

| Test group | Methods |
| --- | ---: |
| Sorting/history | 22 |
| Parsing/integration | 22 |
| Sample generation | 1 |
| Recommendations | 5 |
| Interface callbacks | 11 |
| Navigation | 12 |
| Charts/output | 12 |
| Playback/counter/speed | 18 |
| Comprehensive checks/regressions | 14 |
| **Total** | **117** |

Coverage includes **all 1,093 count sequences of lengths 0–6 over 0, 1, and 2**, compared with Python's stable descending sort used only as a test reference. Seeded cases up to 30 stops check prefixes, comparison choices, writebacks, untouched segments, and recursion events. Across 145 seeded datasets, comparisons stay within `n * ceil(log2(n)) - 2**ceil(log2(n)) + 1`. Tests also verify all 24 PNG frames of the worked example, independent snapshots/sessions, repeated replay, and that replay never calls the sorting function again.

The final phase 7 headless Edge run passed **12 new browser/API check groups** and **16 previous interface/playback checks rerun after fixes**. These cover 19 invalid-input cases, combined input limits, literal names, reload/deletion during playback, simultaneous tabs, API rejection of oversized input, full 30-row output, keyboard controls, chart scrolling, dark appearance, and 320/390/768/1440-pixel layouts. Temporary browser scripts are development tools; the repository includes the unittest suite and genuine screenshots.

Browser testing found and verified fixes for delayed edit events erasing new rankings, SVG charts failing to display (changed to PNG), and paste/deletion leaving stale results (changed to `Textbox.change`). Regression tests preserve these fixes. Dependency checks passed in both environments. A source audit found no built-in sorting, membership shortcuts, `for` loops, or comprehensions in application code, and no imports in the algorithm module.

| Case | Input or action | Expected result | Actual result |
| --- | --- | --- | --- |
| Typical ranking | Victoria 35, ARC 58, Stauffer 12, Mitchell 46 | ARC 58, Mitchell 46, Victoria 35, Stauffer 12; recommend ARC. | Passed in tests/browser; full-name example records 24 steps and five comparisons. |
| Stable ties | A 20, B 5, C 20, D 5 | A 20, C 20, B 5, D 5. | Passed: tie order retained. |
| Tied priority | Z stop 20, Low stop 5, A stop 20 | Recommend Z stop and explain the input-order tie. | Passed in unit/browser checks. |
| Descending/ascending/odd sizes | A 30/B 20/C 10; A 10/B 20/C 30; A 3/B 8/C 1 | Descending output with every tuple retained. | Passed: same order; C/B/A; B/A/C respectively. |
| Empty input | Empty list or blank form | Algorithm handles empty; form requests a stop and clears old results. | Passed with zero comparisons and useful validation. |
| Single stop | ARC 7 or ARC 0 | Preserve stop, zero comparisons, recommend only positive crowd. | Passed; two events and visible zero marker. |
| All zero | A 0, B 0, C 0 | Preserve order; no extra shuttle. | Passed in tests/browser. |
| Invalid counts | Negative, decimal, signs, words, scientific notation, NaN, infinity, missing count | Reject with a line-specific explanation. | Passed; no partial ranking or stale chart. |
| Invalid record | Missing name/comma or extra field | Explain format error. | Passed. |
| Duplicate names | ARC 7, arc 9; whitespace/case variants | Reject normalized duplicate. | Passed, including across blank lines. |
| All limits together | 30 stops, 60-character names, counts 10,000, text length 10,000 | Accept and preserve all records/ties. | Passed in tests, browser, and full 30-row API output. |
| Excess input | 31 stops, 61-character name, count 10,001, text length 10,001 | Reject above each limit. | Passed; browser character limit and independent API rejection checked. |
| Long numbers | 5,000 leading zeros then 7; 5,000 significant nines | Accept 7; reject oversized value safely. | Passed without oversized integer conversion. |
| Samples | Generate/parse/rank five samples | Four named stops, counts 0–100, correct ranking. | Passed. |
| Repeated tuple in algorithm | A 7, A 7, B 2 | Keep all three tuples. | Passed: sorting does not deduplicate. |
| Trace accuracy | A 1, B 2 | One comparison; append B then A; correct writeback. | Passed: eight recorded events. |
| Original/history preservation | Sort, render, navigate, replay repeatedly | Caller input and past snapshots unchanged. | Passed, including ten replay cycles and independent figures. |
| Exhaustive small inputs | All 1,093 bounded sequences | Match stable sorting reference. | All matched. |
| Merge trace/bound | Seeded lists up to 30 stops | Correct choices/prefixes/writebacks; comparison upper bound. | Passed; all 145 bound datasets passed. |
| Visualization | Divide/compare/merge/complete and growing prefix | Correct colors, outlines, split, buffer, and writeback. | Passed in figure tests and decoded browser PNGs. |
| PNG and literal labels | 24 frames, dollar signs, accents, HTML-like labels | Valid images and literal text. | Passed; no history mutation or markup execution. |
| Navigation | Previous/Next boundaries; Reset | Clamp/disable at limits and return to first step. | Passed; final ranking remains fixed. |
| Playback | Play/Pause/Replay and late timer ticks | Advance recorded events, pause reliably, stop at end. | Passed; replay does not rerun Merge Sort. |
| Speed/counter | 0.5× and 2×; backward navigation | Intervals 2/0.5 seconds; count follows current event. | Passed; invalid speeds rejected and pause preserved. |
| Changed input | Paste, deletion, sample, clear, rapid rank | Clear stale run; preserve newly processed matching input. | Passed after fixes, including deletion during playback. |
| Isolation/reload | Two sessions/tabs, clear one, reload playing run | Independent results; reload starts fresh and paused. | Passed in tests/browser/API. |
| Responsive layout | Narrow viewports, long charts, Enter on Next | No page-wide overflow; internal scrolling and keyboard control. | Passed in observed Edge layouts. |
| Fresh installation | Install only requirements; launch and call API | Tests pass; HTTP 200, correct ranking, PNG, next step. | Passed: 117 tests and launch/API checks. |

On **December 7, 2026**, the published GitHub application was downloaded into a fresh temporary folder. All **26 files** matched their local Git blob hashes, and all **117 tests passed** from that download using the existing verified Python environment. The public repository opened without authentication; its README, three embedded screenshots, and Mermaid diagram rendered successfully in headless Edge. During GitHub publication, changes after that tested download affected publication documentation and the public contribution record. The later Render startup change is verified separately below.

After the Render startup configuration was added on **December 7, 2026**, all **117 unit tests passed again**. A temporary Windows server with `RENDER=true` and a supplied `PORT` bound to `0.0.0.0` and returned HTTP 200. Its API passed ranking/stable ties, recommendation, PNG chart, Next, separate-session, and invalid-input clearing checks. A launch check also confirmed that normal local use keeps `127.0.0.1:7860`. The Blueprint parsed and explicitly selected the Free plan. These checks emulate the hosting configuration locally; they do not claim a successful Render deployment.

On **December 7, 2026**, Render deployed [commit `155af163`](https://github.com/SlowHax/CampusFlow_SmartShuttleDispatcher/commit/155af163c5747e3a901e081c6db88572ef4e1784) successfully on its **Free Python web service in Ohio**. The public HTTPS URL returned HTTP 200. **All 16 hosted headless Edge browser check groups passed**, covering ranking/recommendation, actual PNG phase colors, merge explanations, Previous/Next/Reset, Play/Pause/Replay, speed selection, comparison counts, stable ties, invalid/empty input, sample generation, clearing, a single zero-count stop, literal labels, independent sessions, 390-pixel scrolling/keyboard navigation, the 30-stop chart, and dark appearance. Additional live API checks passed for all-zero input, five invalid-input cases, separate sessions, and full 30-row output. No JavaScript errors occurred in the observed desktop session. Screenshots above were captured from this deployment.

The full unittest suite was run locally; these hosted checks exercise the actual deployed app over HTTPS. Playback includes network, queue, and rendering time, so the speed setting is not a timing guarantee. Other browsers and exhaustive accessibility/load testing remain unverified. See [AI_CONTRIBUTIONS.md](AI_CONTRIBUTIONS.md) for the contribution and verification record.

## Steps to Run Locally

Use **Python 3.12**; the verified version is **3.12.14**. Download/clone the project and open a terminal in the directory containing `app.py`. No API key, database, or external dataset is required.

### Windows

With Python 3.12 available as `python`:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe app.py
```

Open the printed address, normally `http://127.0.0.1:7860`. Keep the terminal running; stop it with **Ctrl+C**. `share=False` means this local address is not the required Render link.

### macOS/Linux

With Python 3.12 available as `python3`:

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python app.py
```

These equivalent instructions have not been executed on macOS/Linux.

### Run Tests and the Algorithm Example

On Windows:

```powershell
.\.venv\Scripts\python.exe -B -m unittest -v
.\.venv\Scripts\python.exe -B merge_sort.py
```

On macOS/Linux use `.venv/bin/python` instead. The first command runs **117 tests** and ends with `OK` on success. The second prints the four-stop example and **24 recorded steps**. Install `requirements.txt` before running the full suite, which includes Gradio/Matplotlib output checks. `-B` avoids bytecode-cache files.

### Existing Workspace and Troubleshooting

This workspace already has a local `.python/` runtime and `.venv/`; run `.\.venv\Scripts\python.exe app.py`. The system `python` shortcut points to the Microsoft Store, so use the explicit environment path. On another computer install Python and recreate the environment instead of copying those folders.

For missing imports, install requirements with the same interpreter that launches the app. If an earlier server is still running, use its printed address or stop it before restarting. Scroll inside charts/tables on narrow screens. Playback speed includes rendering overhead and is not an algorithm benchmark.

Local `.python/`, `.venv/`, `.gradio/`, `.matplotlib/`, and `__pycache__/` folders are ignored. Playwright was used for browser verification but is not a runtime requirement. The included unittest suite uses only the standard library and dependencies installed by `requirements.txt`.

## GitHub Repository and Render Link

- **GitHub repository:** [SlowHax/CampusFlow_SmartShuttleDispatcher](https://github.com/SlowHax/CampusFlow_SmartShuttleDispatcher). Published and verified on December 7, 2026.
- **Render deployment:** [CampusFlow — Smart Shuttle Dispatcher](https://campusflow-smart-shuttle-dispatcher.onrender.com). Live and verified on December 7, 2026.

The supplied template names Hugging Face, but the professor's PDF requires **Render**. Submit both working links through **onQ** after publication and deployment checks. [SUBMISSION.md](SUBMISSION.md) tracks the remaining steps; onQ submission has not been performed.

### Render Setup

The live service was created directly through Render using the settings below. The [.python-version](.python-version) file pins the runtime. The optional [Render Blueprint](render.yaml) is an alternative setup template; it does not manage the existing service. No database or persistent disk is required.

| Setting | Value |
| --- | --- |
| GitHub repository | `SlowHax/CampusFlow_SmartShuttleDispatcher` |
| Branch | `main` |
| Service type / runtime | Web Service / Python |
| Compute plan | Free |
| Region | Ohio |
| Automatic deployment | Enabled for commits to `main` |
| Python version | `3.12.14`, selected by `.python-version` |
| Build command | `pip install -r requirements.txt` |
| Start command | `python app.py` |
| Health check | Render default TCP readiness check; public `/` verified over HTTPS |
| Environment | `MPLBACKEND=Agg`, `GRADIO_ANALYTICS_ENABLED=False` |

`app.py` checks Render's `RENDER` environment variable. On Render it listens on `0.0.0.0`, allowing the hosting service to reach it, and reads the assigned `PORT`. Normal local use stays on `127.0.0.1` with default port 7860. Neither setting changes the sorting algorithm.

To reproduce this deployment in a new workspace, create a Web Service with the settings above, or use the Blueprint workflow with `render.yaml`. The Blueprint additionally enables HTTP health checks on `/` and uses Render's default region unless configured otherwise. Use the existing service for this submitted project. Its code comes from `main`; documentation-only commits can include `[skip render]` to avoid an unnecessary rebuild.

Free services can stop after 15 minutes without traffic and take about a minute to restart on the next visit. A restart loses session data, so enter or generate a new sample when needed. References: [Render web services](https://render.com/docs/web-services), [Python versions](https://render.com/docs/python-version), [Blueprint fields](https://render.com/docs/blueprint-spec), and [Free service behavior](https://render.com/docs/free).

## Rubric Evidence Guide

| Category | Marks | Evidence |
| --- | ---: | --- |
| Computational Thinking | 3 | [Four pillars and flowchart](#problem-breakdown--computational-thinking), problem, and assumptions. |
| Algorithm Implementation | 4 | [merge_sort.py](merge_sort.py), tie rule, event recording, and [complexity](#time-and-space-complexity). |
| Solving the Problem | 5 | [Input rules](#assumptions-and-preconditions), [worked example](#worked-example), ranking, recommendation. |
| GUI | 2 | [Usage](#using-the-gradio-interface), controls, session state, and [screenshots](#demo-screenshots). |
| Testing and Verification | 3 | [Expected/actual results](#testing-and-verification), unittest source, and screenshots. |
| Documentation | 3 | Setup, explanations, sources, author credit, and [links](#github-repository-and-render-link); GitHub and Render are published and verified. |
| **Total** | **20** | Evidence map only; the instructor determines the grade. |

## Author & AI Acknowledgment

**Author credit:**
 Mark Sabadosh

**My contributions and understanding:**

- **Project idea and purpose:** I chose CampusFlow — Smart Shuttle Dispatcher and the Shuttle Stop Crowd Ranking problem. I defined the goal of ranking campus stops by the number of people waiting and recommending where an additional shuttle should be sent. I requested both custom stop entry and editable generated samples so the application could demonstrate different situations.

- **Initial project setup and coding:** I created the project folder and initial Python and documentation files, and contributed to the beginning parts of the code. This provided the starting point for the later AI-assisted implementation. My role continued through selecting requirements, giving feedback, and directing the development process.

- **Algorithm, data, and tools:** I selected Merge Sort as the only sorting algorithm and a list of `(stop_name, crowd_count)` tuples as the data structure. I specified descending crowd counts and preservation of the original order when counts are equal. I also selected Gradio for the interface, Matplotlib for visualization, Python unittest for testing, GitHub for the repository, and Render for deployment.

- **Development direction and interface feedback:** I requested a phased workflow with explanations and approval before moving to the next phase. I specified input validation, recorded algorithm steps, a bar chart, Previous/Next/Reset controls, step explanations, a final ranking, and a shuttle recommendation. I requested blue for dividing, orange for merging, and green for completion. During development, I also asked for a more visually pleasing and easier-to-use interface and approved the later playback, speed, and comparison-counter features.

- **GitHub and Render setup:** I provided the existing GitHub repository, identified the correct account, connected my GitHub and Render accounts, and approved publication and deployment. These connections enabled Codex to carry out the uploads and deployment described in the AI assistance statement below.

- **Code review and understanding:** I have reviewed and understand the submitted code and can explain how its parts work together. This includes the recursive split and base case in Merge Sort, merging larger crowd counts first, and choosing the left stop when counts are equal to preserve stability. I understand how input validation checks names and counts before sorting, how real execution events become independent snapshots, and how the interface replays those snapshots while keeping each user's state separate. I can also explain the purpose of the tests, including checks for ties, empty and single-element lists, invalid inputs, and navigation behavior.

I remain responsible for the accuracy and integrity of my submission. The following acknowledgment and linked contribution record describe the AI assistance used throughout the project.

**AI assistance (Level 4):** I used OpenAI ChatGPT/Codex for brainstorming and computational thinking planning, generating and revising substantial portions of the application code, tests and documentation, debugging, GitHub publication, and Render deployment. This included end-to-end coding assistance. Codex implemented the completed Merge Sort algorithm and the later application features described in [AI_CONTRIBUTIONS.md](AI_CONTRIBUTIONS.md). The automated test runs and deployment checks recorded in this README were performed by Codex using development tools.

**Sources and project permission:** `Project Guidelines --F26.pdf` (six pages, including Level 4 permission on page 1, algorithm restrictions on page 3, and the rubric on pages 4–6), `Project_README_template.md`, and `Course Syllabus CISC121 002 Fall 2026.pdf` (page 8 assigns the project Level 4 and requires full disclosure and responsibility for accuracy and integrity). The guidelines and template were reviewed during development; the syllabus was reviewed on December 7, 2026. Course documents are referenced here, not redistributed in this repository.

See [AI_CONTRIBUTIONS.md](AI_CONTRIBUTIONS.md) for the detailed record of student contributions, AI assistance, and actual verification.
