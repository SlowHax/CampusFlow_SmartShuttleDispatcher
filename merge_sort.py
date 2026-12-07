"""Stable, descending Merge Sort for CampusFlow shuttle stop tuples.

This module records real algorithm steps without depending on the interface.
The input is assumed to be a list of (name, non-negative integer count) tuples.
The input parser in app.py validates user entries before calling this algorithm.
"""


def merge_sort(stops):
    """Return (ranked_stops, steps) without changing the input list.

    Equal counts keep their input order. Empty lists and repeated tuples are
    supported. Each call creates its own working list and step history.

    A step's start index is included and its end index is excluded, just like
    a Python slice. The middle index divides the two halves when applicable.
    Compared indices refer to the full list in that step's 'stops' snapshot.
    The 'merged' list shows the growing group before it is written back.

    Core sorting takes O(n log n) time and O(n) auxiliary space. Keeping full
    snapshots at each event adds up to O(n squared log n) time and space.
    """
    working_stops = stops.copy()
    steps = []

    _sort_segment(working_stops, 0, len(working_stops), 0, steps)

    if len(working_stops) == 0:
        explanation = "Sorting is complete. There are no stops to rank."
    else:
        explanation = (
            "Sorting is complete. Stops are ranked from largest to smallest "
            "crowd, with tied stops kept in their original order."
        )

    _record_step(
        working_stops, steps, "complete", 0, len(working_stops), 0,
        explanation,
    )
    return working_stops, steps


def _sort_segment(working_stops, start, end, depth, steps):
    """Sort one segment, then let the calling function continue its merge."""
    # Zero or one stop is already sorted, so recursion stops here.
    if end - start <= 1:
        if start == end:
            explanation = "This group is empty. No comparison is needed."
        else:
            explanation = (
                f"{working_stops[start][0]} is the only stop in this group. "
                "No comparison is needed."
            )
        _record_step(
            working_stops, steps, "base_case", start, end, depth,
            explanation,
        )
        return

    middle = (start + end) // 2
    _record_step(
        working_stops, steps, "divide", start, end, depth,
        f"Divide this group of {end - start} stops into "
        f"{middle - start} stops on the left and {end - middle} on the right.",
        middle=middle,
    )

    _sort_segment(working_stops, start, middle, depth + 1, steps)
    _sort_segment(working_stops, middle, end, depth + 1, steps)

    # Both halves are now sorted. Read from them without overwriting them.
    left_index = start
    right_index = middle
    merged_stops = []

    while left_index < middle and right_index < end:
        left_stop = working_stops[left_index]
        right_stop = working_stops[right_index]
        _record_step(
            working_stops, steps, "compare", start, end, depth,
            f"Compare {left_stop[0]} ({left_stop[1]}) with "
            f"{right_stop[0]} ({right_stop[1]}). The larger crowd goes next; "
            "on a tie, choose the left stop.",
            middle=middle,
            compared_indices=(left_index, right_index),
            merged_stops=merged_stops,
        )

        # >= is essential: selecting the left stop on a tie makes this stable.
        if left_stop[1] >= right_stop[1]:
            chosen_stop = left_stop
            left_index += 1
            if left_stop[1] == right_stop[1]:
                explanation = (
                    f"Both crowds are {left_stop[1]}. Choose {left_stop[0]} "
                    "from the left half to preserve the original order."
                )
            else:
                explanation = (
                    f"Choose {left_stop[0]}: its crowd of {left_stop[1]} "
                    f"is larger than {right_stop[1]}."
                )
        else:
            chosen_stop = right_stop
            right_index += 1
            explanation = (
                f"Choose {right_stop[0]}: its crowd of {right_stop[1]} "
                f"is larger than {left_stop[1]}."
            )

        merged_stops.append(chosen_stop)
        _record_step(
            working_stops, steps, "merge", start, end, depth,
            explanation, middle=middle, merged_stops=merged_stops,
        )

    # Once a half is exhausted, its partner's remaining stops need no comparison.
    while left_index < middle:
        chosen_stop = working_stops[left_index]
        merged_stops.append(chosen_stop)
        left_index += 1
        _record_step(
            working_stops, steps, "merge", start, end, depth,
            f"Append {chosen_stop[0]} ({chosen_stop[1]}) from the left half. "
            "The right half has no unused stops, so no comparison is needed.",
            middle=middle, merged_stops=merged_stops,
        )

    while right_index < end:
        chosen_stop = working_stops[right_index]
        merged_stops.append(chosen_stop)
        right_index += 1
        _record_step(
            working_stops, steps, "merge", start, end, depth,
            f"Append {chosen_stop[0]} ({chosen_stop[1]}) from the right half. "
            "The left half has no unused stops, so no comparison is needed.",
            middle=middle, merged_stops=merged_stops,
        )

    # Write back only after the entire group is built. Earlier snapshots stay intact.
    working_stops[start:end] = merged_stops
    _record_step(
        working_stops, steps, "merged", start, end, depth,
        f"This group of {end - start} stops has been merged into descending "
        "order. Return to the calling group.",
        middle=middle, merged_stops=merged_stops,
    )


def _record_step(
    working_stops, steps, event, start, end, depth, explanation,
    middle=None, compared_indices=(), merged_stops=None,
):
    """Save independent list snapshots and simple data for the future chart."""
    if merged_stops is None:
        merged_snapshot = []
    else:
        merged_snapshot = merged_stops.copy()

    # Tuples contain only immutable names/counts, so shallow list copies suffice.
    steps.append({
        "event": event,
        "stops": working_stops.copy(),
        "start": start,
        "end": end,
        "middle": middle,
        "depth": depth,
        "compared_indices": compared_indices,
        "merged": merged_snapshot,
        "explanation": explanation,
    })


if __name__ == "__main__":
    # This small example runs only when this file is launched directly.
    sample_stops = [
        ("Victoria Hall", 35),
        ("ARC", 58),
        ("Stauffer Library", 12),
        ("Mitchell Hall", 46),
    ]
    ranked_stops, recorded_steps = merge_sort(sample_stops)
    print("Original stops:", sample_stops)
    print("Ranked stops:", ranked_stops)
    print("Recorded steps:", len(recorded_steps))
