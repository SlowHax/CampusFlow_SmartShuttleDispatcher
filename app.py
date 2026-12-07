"""CampusFlow's input validation, recommendations, and Gradio interface."""

import os
import random
import textwrap

from merge_sort import merge_sort


# Small demonstration inputs keep recorded snapshots and charts manageable.
MAX_STOPS = 30
MAX_NAME_LENGTH = 60
MAX_CROWD_COUNT = 10000
MAX_INPUT_CHARACTERS = 10000

DIVIDING_COLOR = "#2563eb"
MERGING_COLOR = "#ea580c"
COMPLETED_COLOR = "#16a34a"
INACTIVE_COLOR = "#cbd5e1"
COMPARISON_OUTLINE = "#0f172a"
# PNG gives Gradio a browser-compatible image type for the Matplotlib chart.
CHART_FORMAT = "png"

# Styling uses our own component IDs/classes; Gradio still handles the layout.
APP_CSS = """
.gradio-container { width: 100% !important; min-width: 0 !important;
    max-width: 1320px !important; margin: 0 auto !important; box-sizing: border-box;
    padding: clamp(12px, 2vw, 28px) clamp(12px, 2vw, 24px) !important; }
.gradio-container .main { width: 100% !important; min-width: 0 !important; padding: 0 !important; }
#brand { display: flex; align-items: center; gap: 16px; margin-bottom: 22px; }
.brand-mark { background: #17365d; color: white; border-radius: 16px;
    width: 54px; height: 54px; display: grid; place-items: center;
    font-size: 22px; font-weight: 750; flex-shrink: 0; }
#brand h1 { font-size: 30px; line-height: 1.2; letter-spacing: -1px; margin: 0; }
#brand p { margin: 5px 0 0; color: var(--body-text-color-subdued); }
.campus-card { background: var(--block-background-fill); padding: 22px !important;
    border: 1px solid var(--border-color-primary) !important; border-radius: 18px !important;
    box-shadow: 0 5px 22px #0f172a06; gap: 14px !important; }
.section-heading h2 { font-size: 19px !important; letter-spacing: -0.4px; }
.section-heading p { color: var(--body-text-color-subdued); font-size: 14px; }
.campus-card .form { background: transparent !important; border: 0 !important; gap: 12px !important; }
.campus-card label > span { color: var(--body-text-color) !important; background: transparent !important; }
.readout { border: 0 !important; background: transparent !important; padding: 0 !important; }
.readout label > span { padding: 0 0 6px !important; font-size: 12px; font-weight: 600; }
.readout textarea { background: var(--background-fill-secondary) !important;
    border-color: transparent !important; line-height: 1.5 !important;
    border-radius: 8px !important; box-shadow: none !important; }
#step-display textarea { font-weight: 650; }
#counter-display textarea { font-weight: 700; font-variant-numeric: tabular-nums; }
#dispatch-note textarea { border-left: 3px solid #16a34a !important; }
#replay-progress { padding: 0; min-height: 8px; }
#replay-progress progress { display: block; width: 100%; height: 7px;
    border: none; border-radius: 8px; overflow: hidden; background: #e2e8f0; }
#replay-progress progress::-webkit-progress-bar { background: #e2e8f0; }
#replay-progress progress::-webkit-progress-value { background: #2563eb; }
#replay-progress progress::-moz-progress-bar { background: #2563eb; }
#player-controls { gap: 8px; }
#player-controls button { min-width: 0 !important; min-height: 42px; }
#sorting-chart { background: white; border-radius: 12px; max-height: 460px; overflow: auto !important; }
#sorting-chart .matplotlib { align-items: flex-start; overflow-x: auto; }
#sorting-chart img { width: 100%; min-width: 600px; }
#chart-placeholder { border: 1px dashed var(--border-color-primary); border-radius: 12px;
    padding: 60px 20px; text-align: center; background: var(--background-fill-secondary); }
#chart-placeholder h3 { margin: 0 0 8px; }
#chart-placeholder p { margin: 0; color: var(--body-text-color-subdued); }
.chart-legend { display: flex; flex-wrap: wrap; gap: 9px 18px; font-size: 12px;
    color: var(--body-text-color-subdued); }
.chart-legend span { display: inline-flex; align-items: center; gap: 6px; }
.legend-dot { width: 8px; height: 8px; border-radius: 50%; }
.legend-blue { background: #2563eb; } .legend-orange { background: #ea580c; }
.legend-green { background: #16a34a; } .legend-gray { background: #cbd5e1; }
#footer-note { color: var(--body-text-color-subdued); font-size: 12px; margin-top: 16px; }
button:focus-visible, input:focus-visible, textarea:focus-visible, summary:focus-visible {
    outline: 3px solid #2563eb !important; outline-offset: 3px; }
@media (max-width: 700px) {
    .gradio-container { padding: 18px 12px !important; }
    .campus-card { padding: 16px !important; }
    #brand h1 { font-size: 26px; }
    #player-controls { display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); }
    #player-controls button { font-size: 12px; padding: 8px 4px; }
}
"""

STEP_LABELS = {
    "divide": "Dividing",
    "base_case": "Base case",
    "compare": "Comparing",
    "merge": "Building a merged group",
    "merged": "Merged group written back",
    "complete": "Sorting complete",
}


def parse_stop_data(input_text):
    """Convert lines of 'stop name, crowd count' into a list of tuples.

    Return records in input order, with surrounding whitespace removed.
    Raise ValueError with a helpful message if any line is invalid. No partial
    result is returned. The interface displays these error messages.
    """
    if input_text is None:
        raise ValueError("Enter at least one stop, for example: ARC, 58.")
    if not isinstance(input_text, str):
        raise ValueError("Enter stop data as text, one stop name and count per line.")
    if len(input_text) > MAX_INPUT_CHARACTERS:
        raise ValueError(
            f"Input is too long. Use at most {MAX_INPUT_CHARACTERS:,} characters."
        )

    lines = input_text.splitlines()
    stops = []
    line_index = 0

    while line_index < len(lines):
        line = lines[line_index].strip()
        line_number = line_index + 1
        line_index += 1

        # Blank lines are allowed, but still count toward displayed line numbers.
        if line == "":
            continue
        if len(stops) >= MAX_STOPS:
            raise ValueError(
                f"Line {line_number}: use at most {MAX_STOPS} stops per submission."
            )

        fields = line.split(",")
        if len(fields) != 2:
            raise ValueError(
                f"Line {line_number}: use exactly one comma between the stop "
                "name and crowd count, for example: ARC, 58."
            )

        stop_name = fields[0].strip()
        count_text = fields[1].strip()
        if stop_name == "":
            raise ValueError(f"Line {line_number}: the stop name cannot be empty.")
        if len(stop_name) > MAX_NAME_LENGTH:
            raise ValueError(
                f"Line {line_number}: stop names must be at most "
                f"{MAX_NAME_LENGTH} characters long."
            )
        if not stop_name.isprintable():
            raise ValueError(
                f"Line {line_number}: use visible characters and ordinary spaces "
                "in the stop name; remove embedded tabs or control characters."
            )

        crowd_count = _parse_crowd_count(count_text, line_number)

        # casefold() allows case-insensitive comparison, including Unicode names.
        normalized_name = stop_name.casefold()
        previous_index = 0
        while previous_index < len(stops):
            if stops[previous_index][0].casefold() == normalized_name:
                raise ValueError(
                    f"Line {line_number}: stop '{stop_name}' is repeated. "
                    "Use each stop name once, ignoring capitalization."
                )
            previous_index += 1

        # Keep the name's spelling and its count together as one tuple.
        stops.append((stop_name, crowd_count))

    if len(stops) == 0:
        raise ValueError("Enter at least one stop, for example: ARC, 58.")
    return stops


def _parse_crowd_count(count_text, line_number):
    """Check the count's format and range before converting it to an integer."""
    if not count_text.isascii() or not count_text.isdigit():
        raise ValueError(
            f"Line {line_number}: crowd count must be a whole number from 0 to "
            f"{MAX_CROWD_COUNT:,}, using digits 0-9 only."
        )

    # Leading zeros are allowed. Remove them before checking the number's size.
    significant_digits = count_text.lstrip("0")
    if significant_digits == "":
        return 0

    # Check length first, so int() never receives thousands of significant digits.
    if len(significant_digits) > len(str(MAX_CROWD_COUNT)):
        raise ValueError(
            f"Line {line_number}: crowd count must not exceed {MAX_CROWD_COUNT:,}."
        )
    crowd_count = int(significant_digits)
    if crowd_count > MAX_CROWD_COUNT:
        raise ValueError(
            f"Line {line_number}: crowd count must not exceed {MAX_CROWD_COUNT:,}."
        )
    return crowd_count


def generate_sample_data():
    """Return editable sample text with four illustrative campus stop names."""
    sample_names = ["Victoria Hall", "ARC", "Stauffer Library", "Mitchell Hall"]
    sample_lines = []
    index = 0
    while index < len(sample_names):
        crowd_count = random.randint(0, 100)
        sample_lines.append(f"{sample_names[index]}, {crowd_count}")
        index += 1
    return "\n".join(sample_lines)


def new_session_state():
    """Create fresh lists for one user's current ranking and recorded history."""
    return {
        "ranked_stops": [], "steps": [], "step_index": 0,
        "input_text": None, "status": "", "playing": False,
        "comparison_counts": [],
    }


def recommend_shuttle(ranked_stops):
    """Explain a recommendation from an already sorted, valid list of stops."""
    if len(ranked_stops) == 0:
        return "No recommendation is available until stops have been ranked."

    busiest_name, largest_crowd = ranked_stops[0]
    if largest_crowd == 0:
        return (
            "No additional shuttle is needed based on these counts. "
            "All stops have zero people waiting."
        )

    recommendation = (
        f"Send an additional shuttle to {busiest_name}. "
        f"Reported crowd: {largest_crowd}."
    )
    tied_names = [busiest_name]
    index = 1
    while index < len(ranked_stops) and ranked_stops[index][1] == largest_crowd:
        tied_names.append(ranked_stops[index][0])
        index += 1

    if len(tied_names) > 1:
        recommendation += (
            f" The highest count is shared by {', '.join(tied_names)}. "
            f"{busiest_name} was entered first, so the original input order "
            "breaks the tie."
        )
    return recommendation


def rank_stops(input_text):
    """Validate and sort; return state, table rows, recommendation, and status."""
    session = new_session_state()
    session["input_text"] = input_text
    try:
        stops = parse_stop_data(input_text)
    except ValueError as error:
        # Return empty results as well as the error, clearing any previous run.
        session["status"] = f"Please check your input. {error}"
        return _session_outputs(session)

    ranked_stops, steps = merge_sort(stops)
    session["ranked_stops"] = ranked_stops
    session["steps"] = steps
    session["comparison_counts"] = count_comparisons(steps)

    if len(ranked_stops) == 1:
        status = "Ranked 1 stop. No crowd comparison was needed."
    else:
        status = (
            f"Ranked {len(ranked_stops)} stops from largest to smallest crowd. "
            "Stops with equal counts keep their input order."
        )
    session["status"] = status
    return _session_outputs(session)


def _session_outputs(session):
    """Prepare display values from stored results, without sorting them again."""
    ranked_stops = session["ranked_stops"]
    ranking_rows = []
    index = 0
    while index < len(ranked_stops):
        name, count = ranked_stops[index]
        ranking_rows.append([index + 1, name, count])
        index += 1
    recommendation = ""
    if len(ranked_stops) > 0:
        recommendation = recommend_shuttle(ranked_stops)
    return session, ranking_rows, recommendation, session["status"]


def clear_results(input_text, session):
    """Clear changed input, but preserve results for an already processed edit."""
    # An edit event can arrive after Rank stops has processed that same text.
    if input_text == session["input_text"]:
        return _session_outputs(session)
    session = new_session_state()
    session["input_text"] = input_text
    session["status"] = "Input changed. Select Rank stops to update the results."
    return _session_outputs(session)


def load_sample():
    """Load editable sample text and remove results from any earlier input."""
    sample_text = generate_sample_data()
    session = new_session_state()
    # Remember programmatic edits so the textbox change event preserves this message.
    session["input_text"] = sample_text
    session["status"] = "Sample loaded. Edit it if you wish, then select Rank stops."
    return (sample_text,) + _session_outputs(session)


def clear_form():
    """Clear input and results, with fresh state for the next run."""
    session = new_session_state()
    session["input_text"] = ""
    session["status"] = "Enter stop data or generate a sample, then select Rank stops."
    return ("",) + _session_outputs(session)


def _move_step(session, direction):
    """Move the replay index without changing or recomputing recorded steps."""
    updated_session = session.copy()
    last_index = len(session["steps"]) - 1
    new_index = session["step_index"] + direction
    if last_index < 0 or new_index < 0:
        new_index = 0
    elif new_index > last_index:
        new_index = last_index
    updated_session["step_index"] = new_index
    return updated_session


def previous_step(session):
    """Move backward by one recorded event, stopping at the first event."""
    updated_session = _move_step(session, -1)
    updated_session["playing"] = False
    return updated_session


def next_step(session):
    """Move forward by one recorded event, stopping at the last event."""
    updated_session = _move_step(session, 1)
    updated_session["playing"] = False
    return updated_session


def reset_steps(session):
    """Replay the current run from its first event; keep the final results."""
    updated_session = session.copy()
    updated_session["step_index"] = 0
    updated_session["playing"] = False
    return updated_session


def count_comparisons(steps):
    """Save the cumulative number of real count comparisons at each event."""
    comparison_counts = []
    total = 0
    index = 0
    while index < len(steps):
        if steps[index]["event"] == "compare":
            total += 1
        comparison_counts.append(total)
        index += 1
    return comparison_counts


def toggle_playback(session):
    """Play/pause the saved run, or restart it when Replay is selected."""
    updated_session = session.copy()
    if len(session["steps"]) <= 1:
        updated_session["playing"] = False
    elif session["playing"]:
        updated_session["playing"] = False
    else:
        if session["step_index"] >= len(session["steps"]) - 1:
            updated_session["step_index"] = 0
        updated_session["playing"] = True
    return updated_session


def advance_playback(session):
    """Advance one event on a timer tick; ignore late ticks after pausing."""
    if not session["playing"]:
        return session
    updated_session = _move_step(session, 1)
    if updated_session["step_index"] >= len(session["steps"]) - 1:
        updated_session["playing"] = False
    return updated_session


def playback_interval(speed):
    """Convert a validated speed multiplier to seconds between timer ticks."""
    if type(speed) != int and type(speed) != float:
        raise ValueError("Playback speed must be a number from 0.5 to 2.")
    # This comparison also rejects NaN and infinite values.
    if not 0.5 <= speed <= 2:
        raise ValueError("Playback speed must be a number from 0.5 to 2.")
    return 1.0 / speed


def change_playback_speed(speed):
    """Change the session's timer interval without starting or pausing it."""
    import gradio as gr

    return gr.Timer(value=playback_interval(speed))


def current_step_details(session):
    """Describe one saved event and whether each navigation button can be used."""
    steps = session["steps"]
    if len(steps) == 0:
        return {
            "step": None, "index": 0, "label": "No sorting steps yet",
            "explanation": "Enter valid stop data and select Rank stops to record a run.",
            "merged_text": "", "can_previous": False,
            "can_next": False, "can_reset": False,
        }

    index = session["step_index"]
    # Defensive bounds also make direct callback calls safe at either endpoint.
    if index < 0:
        index = 0
    elif index >= len(steps):
        index = len(steps) - 1
    step = steps[index]
    explanation = step["explanation"]
    if len(step["stops"]) > 0:
        explanation += (
            f" Active positions: {step['start'] + 1} to {step['end']}. "
            f"Recursion depth: {step['depth']}."
        )

    merged_lines = []
    merged_index = 0
    while merged_index < len(step["merged"]):
        name, count = step["merged"][merged_index]
        merged_lines.append(f"{merged_index + 1}. {name}: {count}")
        merged_index += 1
    if len(merged_lines) > 0:
        merged_text = "\n".join(merged_lines)
    elif step["event"] == "compare":
        merged_text = "The merged group is empty. The next choice starts it."
    elif step["event"] == "complete":
        merged_text = "All groups have been merged."
    else:
        merged_text = "No merge is being built at this step."

    return {
        "step": step, "index": index,
        "label": f"Step {index + 1} of {len(steps)}: {STEP_LABELS[step['event']]}",
        "explanation": explanation,
        "merged_text": merged_text,
        "can_previous": index > 0,
        "can_next": index < len(steps) - 1,
        "can_reset": index > 0 or session["playing"],
    }


def create_step_chart(step):
    """Draw exactly one recorded snapshot using a fresh Matplotlib Figure."""
    # Direct Figure creation avoids pyplot's shared list of open figures.
    from matplotlib.figure import Figure
    from matplotlib.ticker import MaxNLocator

    stops = step["stops"]
    chart_height = max(3.0, len(stops) * 0.62 + 1.4)
    figure = Figure(figsize=(6.8, chart_height), layout="constrained")
    axes = figure.subplots()
    if len(stops) == 0:
        axes.text(0.5, 0.5, "No stops to display.", ha="center", va="center")
        axes.set_axis_off()
        return figure

    if step["event"] == "complete":
        active_color = COMPLETED_COLOR
    elif step["event"] == "divide" or step["event"] == "base_case":
        active_color = DIVIDING_COLOR
    else:
        active_color = MERGING_COLOR

    positions = []
    labels = []
    counts = []
    colors = []
    outlines = []
    line_widths = []
    largest_count = 0
    index = 0
    while index < len(stops):
        name, count = stops[index]
        positions.append(index)
        labels.append(textwrap.fill(f"{index + 1}. {name}", width=28))
        counts.append(count)
        if count > largest_count:
            largest_count = count

        if step["start"] <= index < step["end"]:
            colors.append(active_color)
        else:
            colors.append(INACTIVE_COLOR)
        compared_indices = step["compared_indices"]
        if len(compared_indices) == 2 and (
            index == compared_indices[0] or index == compared_indices[1]
        ):
            outlines.append(COMPARISON_OUTLINE)
            line_widths.append(2.5)
        else:
            outlines.append("white")
            line_widths.append(0.8)
        index += 1

    axes.barh(
        positions, counts, color=colors, edgecolor=outlines,
        linewidth=line_widths, height=0.64, zorder=3,
    )
    # Never interpret custom names containing dollar signs as math expressions.
    axes.set_yticks(positions, labels=labels, fontsize=12, parse_math=False)
    axes.set_ylim(len(stops) - 0.5, -0.5)
    axis_limit = max(1, largest_count * 1.18)
    axes.set_xlim(0, axis_limit)
    axes.set_xlabel("People waiting")
    axes.xaxis.set_major_locator(MaxNLocator(integer=True))
    axes.grid(axis="x", color="#e2e8f0", zorder=0)
    axes.set_title(STEP_LABELS[step["event"]], fontsize=14, pad=12)
    axes.spines["top"].set_visible(False)
    axes.spines["right"].set_visible(False)
    axes.spines["left"].set_color("#cbd5e1")
    axes.spines["bottom"].set_color("#cbd5e1")
    axes.tick_params(colors="#334155")

    if step["middle"] is not None:
        axes.axhline(step["middle"] - 0.5, color="#64748b", linestyle="--", linewidth=1.2)

    index = 0
    while index < len(stops):
        axes.text(
            counts[index] + axis_limit * 0.015, index, str(counts[index]),
            va="center", fontsize=11,
        )
        # Zero-length bars need a visible marker to show their phase color.
        if counts[index] == 0:
            axes.scatter(
                0, index, color=colors[index], edgecolor=outlines[index],
                linewidth=line_widths[index], s=65, clip_on=False, zorder=4,
            )
        index += 1
    return figure


def show_current_step(session):
    """Render session history and update the chart's labels and button states."""
    import gradio as gr

    details = current_step_details(session)
    figure = None
    comparison_text = "0 / 0"
    play_label = "Play"
    progress_value = 0
    step_count = len(session["steps"])
    if details["step"] is not None:
        figure = create_step_chart(details["step"])
        counts = session["comparison_counts"]
        comparison_text = f"{counts[details['index']]} / {counts[-1]}"
        progress_value = details["index"] + 1
        if session["playing"]:
            play_label = "Pause"
        elif details["index"] == step_count - 1:
            play_label = "Replay"
    progress_html = (
        f'<progress value="{progress_value}" max="{max(1, step_count)}" '
        'aria-label="Sorting replay progress"></progress>'
    )
    return (
        gr.Plot(value=figure, visible=figure is not None),
        details["label"], details["explanation"], details["merged_text"],
        gr.Button(interactive=details["can_previous"]),
        gr.Button(interactive=details["can_next"]),
        gr.Button(interactive=details["can_reset"]),
        gr.Button(value=play_label, interactive=step_count > 1),
        gr.Timer(active=session["playing"]), comparison_text, progress_html,
        gr.HTML(visible=figure is None),
    )


def build_app():
    """Construct the GUI without launching a server when this module is imported."""
    import gradio as gr

    with gr.Blocks(title="CampusFlow — Smart Shuttle Dispatcher", analytics_enabled=False) as demo:
        session_state = gr.State(value=new_session_state)
        playback_timer = gr.Timer(value=1.0, active=False)

        # This HTML contains only fixed labels; user-entered names stay in text boxes.
        gr.HTML(
            '<div id="brand"><div class="brand-mark" aria-hidden="true">CF</div>'
            '<div><h1>CampusFlow</h1><p>Smart Shuttle Dispatcher'
            ' · See the crowd. Find the priority.</p></div></div>'
        )
        with gr.Row(equal_height=False):
            with gr.Column(scale=4, min_width=300):
                with gr.Column(elem_classes="campus-card"):
                    gr.Markdown(
                        "## 1. Add your stops\nEnter crowd estimates or try a sample.",
                        elem_classes="section-heading",
                    )
                    stop_input = gr.Textbox(
                        label="Stop names and crowd counts",
                        placeholder="Victoria Hall, 35\nARC, 58\nStauffer Library, 12\nMitchell Hall, 46",
                        lines=5, max_lines=8, max_length=MAX_INPUT_CHARACTERS,
                        info="One stop name, count per line. Use each name once.",
                    )
                    with gr.Row():
                        sample_button = gr.Button("Generate sample", size="sm", min_width=100)
                        clear_button = gr.Button("Clear data", size="sm", min_width=80)
                    rank_button = gr.Button("Rank stops", variant="primary")
                    status = gr.Textbox(
                        label="Status", interactive=False, lines=2, max_lines=4,
                        value="Enter stop data or generate a sample, then select Rank stops.",
                        elem_classes="readout",
                    )
                    with gr.Accordion("Input guide", open=False):
                        gr.Markdown(
                            f"**Up to {MAX_STOPS} stops** · Names up to {MAX_NAME_LENGTH} characters · "
                            f"Whole-number counts **0–{MAX_CROWD_COUNT:,}**.\n\n"
                            "Blank lines are fine. Equal crowds keep their original input order. "
                            "Editing the input clears the previous run."
                        )
                with gr.Column(elem_classes="campus-card"):
                    gr.Markdown(
                        "## Dispatch priority\nYour final result stays here during replay.",
                        elem_classes="section-heading",
                    )
                    recommendation = gr.Textbox(
                        label="Shuttle recommendation", interactive=False, lines=2, max_lines=6,
                        placeholder="Rank your stops to see where an extra shuttle can help.",
                        elem_id="dispatch-note", elem_classes="readout",
                    )
                    ranking_table = gr.Dataframe(
                        value=[], headers=["Rank", "Shuttle stop", "People waiting"],
                        datatype=["number", "str", "number"], type="array",
                        row_count=0, column_count=3, interactive=False,
                        label="Final ranked list", max_height=260,
                    )
            with gr.Column(scale=7, min_width=320, elem_classes="campus-card"):
                gr.Markdown(
                    "## 2. Explore the sort\nPlay the recorded run or move one step at a time.",
                    elem_classes="section-heading",
                )
                with gr.Row():
                    current_step = gr.Textbox(
                        label="Current step", value="No sorting steps yet", interactive=False,
                        scale=3, min_width=180, elem_id="step-display", elem_classes="readout",
                    )
                    comparison_counter = gr.Textbox(
                        label="Comparisons", value="0 / 0", interactive=False,
                        scale=1, min_width=125, elem_id="counter-display", elem_classes="readout",
                    )
                replay_progress = gr.HTML(
                    '<progress value="0" max="1" aria-label="Sorting replay progress"></progress>',
                    elem_id="replay-progress",
                )
                with gr.Row(elem_id="player-controls"):
                    previous_button = gr.Button("Previous", interactive=False, min_width=65)
                    play_button = gr.Button("Play", interactive=False, variant="primary", min_width=65)
                    next_button = gr.Button("Next", interactive=False, min_width=65)
                    reset_button = gr.Button("Reset", interactive=False, min_width=65)
                speed_control = gr.Slider(
                    minimum=0.5, maximum=2, value=1, step=0.5,
                    label="Playback speed (×)", info="0.5× slower · 1× normal · 2× faster",
                )
                chart_placeholder = gr.HTML(
                    "<h3>Your sorting journey starts here</h3>"
                    "<p>Add stops, then select <strong>Rank stops</strong>.<br>"
                    "Watch Merge Sort turn crowd counts into a dispatch priority.</p>",
                    elem_id="chart-placeholder",
                )
                sorting_chart = gr.Plot(
                    label="Current stop order", show_label=False, visible=False,
                    format=CHART_FORMAT, elem_id="sorting-chart",
                )
                gr.HTML(
                    '<div class="chart-legend">'
                    '<span><i class="legend-dot legend-blue"></i>Dividing</span>'
                    '<span><i class="legend-dot legend-orange"></i>Merging</span>'
                    '<span><i class="legend-dot legend-green"></i>Complete</span>'
                    '<span><i class="legend-dot legend-gray"></i>Outside active group</span></div>'
                )
                step_explanation = gr.Textbox(
                    label="What is happening?", interactive=False, lines=2, max_lines=5,
                    value="Enter valid stop data and select Rank stops to record a run.",
                    elem_classes="readout",
                )
                merged_group = gr.Textbox(
                    label="Merged group so far", interactive=False, lines=2, max_lines=4,
                    elem_classes="readout",
                )
                with gr.Accordion("How to read the animation", open=False):
                    gr.Markdown(
                        "Blue includes dividing and single-stop base cases; orange includes "
                        "comparisons and merging. Dark outlines mark compared stops; the dashed "
                        "line separates the two halves. Zero crowds appear as dots.\n\n"
                        "The growing merged group is written back to the chart when its merge "
                        "finishes. The counter shows crowd comparisons through the current step "
                        "and the total for the run. Moving backward rewinds the counter.\n\n"
                        "**Reset** returns to the first step. Manual steps pause playback. "
                        "The final ranking stays fixed. On narrow screens, scroll inside the "
                        "chart to read every label."
                    )

        gr.Markdown(
            "Illustrative crowd estimates · No live tracking · "
            "Travel time, capacity, and schedules are not included.",
            elem_id="footer-note",
        )

        result_outputs = [session_state, ranking_table, recommendation, status]
        # One pending tick at a time avoids building a backlog during slow rendering.
        tick_event = playback_timer.tick(
            advance_playback, inputs=session_state, outputs=session_state,
            api_name="advance_playback", trigger_mode="once",
            concurrency_id="form", concurrency_limit=1, show_progress="hidden",
        )
        # change also catches paste, deletion, and other edits without keypresses.
        # The matching-text guard in clear_results preserves programmatic updates.
        input_changed = stop_input.change(
            clear_results, inputs=[stop_input, session_state], outputs=result_outputs,
            trigger_mode="always_last", api_name="clear_results",
            concurrency_id="form", concurrency_limit=1, show_progress="hidden",
            cancels=[tick_event],
        )
        rank_button.click(
            rank_stops, inputs=stop_input, outputs=result_outputs,
            api_name="rank_stops", concurrency_id="form", concurrency_limit=1,
            cancels=[input_changed, tick_event], show_progress="hidden",
        )
        sample_button.click(
            load_sample, outputs=[stop_input] + result_outputs,
            api_name="load_sample", concurrency_id="form", concurrency_limit=1,
            cancels=[input_changed, tick_event], show_progress="hidden",
        )
        clear_button.click(
            clear_form, outputs=[stop_input] + result_outputs,
            api_name="clear_form", concurrency_id="form", concurrency_limit=1,
            cancels=[input_changed, tick_event], show_progress="hidden",
        )
        previous_button.click(
            previous_step, inputs=session_state, outputs=session_state,
            api_name="previous_step", concurrency_id="form", concurrency_limit=1,
            cancels=[tick_event], show_progress="hidden",
        )
        next_button.click(
            next_step, inputs=session_state, outputs=session_state,
            api_name="next_step", concurrency_id="form", concurrency_limit=1,
            cancels=[tick_event], show_progress="hidden",
        )
        reset_button.click(
            reset_steps, inputs=session_state, outputs=session_state,
            api_name="reset_steps", concurrency_id="form", concurrency_limit=1,
            cancels=[tick_event], show_progress="hidden",
        )
        play_button.click(
            toggle_playback, inputs=session_state, outputs=session_state,
            api_name="toggle_playback", concurrency_id="form", concurrency_limit=1,
            cancels=[tick_event], show_progress="hidden",
        )
        speed_control.input(
            change_playback_speed, inputs=speed_control, outputs=playback_timer,
            api_name="change_playback_speed", concurrency_id="form", concurrency_limit=1,
            show_progress="hidden", trigger_mode="always_last",
        )
        session_state.change(
            show_current_step, inputs=session_state,
            outputs=[sorting_chart, current_step, step_explanation, merged_group,
                     previous_button, next_button, reset_button, play_button,
                     playback_timer, comparison_counter, replay_progress, chart_placeholder],
            api_name="show_current_step", concurrency_id="form", concurrency_limit=1,
            show_progress="hidden",
        )

    demo.queue(default_concurrency_limit=1)
    return demo


def create_theme():
    """Use system fonts and a calm blue/slate palette with clear contrast."""
    import gradio as gr

    return gr.themes.Soft(
        primary_hue="blue", secondary_hue="slate", neutral_hue="slate",
        font=["Segoe UI", "Arial", "sans-serif"],
        font_mono=["Consolas", "monospace"],
    ).set(
        body_background_fill="#f3f6fa",
        body_text_color_subdued="#52647b",
        body_text_color_subdued_dark="#aebdd0",
        block_background_fill="#ffffff",
        block_label_background_fill="transparent",
        block_label_text_color="*neutral_600",
        button_primary_background_fill="#17365d",
        button_primary_background_fill_hover="#224b7d",
        button_primary_text_color="#ffffff",
        button_primary_background_fill_dark="#2563eb",
        button_primary_text_color_dark="#ffffff",
        button_secondary_background_fill="*neutral_100",
        button_secondary_text_color="*neutral_800",
        block_shadow="none",
    )


if __name__ == "__main__":
    # Render needs to accept web requests on its assigned port.
    # A normal local launch stays on this computer's loopback address.
    server_name = "127.0.0.1"
    if os.environ.get("RENDER") == "true":
        server_name = "0.0.0.0"
    server_port = int(os.environ.get("PORT", "7860"))

    app = build_app()
    app.launch(
        server_name=server_name, server_port=server_port,
        share=False, inbrowser=False, theme=create_theme(), css=APP_CSS,
        footer_links=["gradio"],
    )

