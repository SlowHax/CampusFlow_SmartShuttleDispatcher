"""Sorting, input, navigation, and visualization tests for CampusFlow."""

import io
import random
import unittest
from copy import deepcopy
from itertools import product
from unittest.mock import patch

from merge_sort import merge_sort
from app import (
    MAX_STOPS, MAX_NAME_LENGTH, MAX_CROWD_COUNT, MAX_INPUT_CHARACTERS,
    parse_stop_data, generate_sample_data,
    new_session_state, recommend_shuttle, rank_stops, clear_results,
    load_sample, clear_form,
    previous_step, next_step, reset_steps, current_step_details,
    create_step_chart, show_current_step,
    count_comparisons, toggle_playback, advance_playback,
    playback_interval, change_playback_speed,
    DIVIDING_COLOR, MERGING_COLOR, COMPLETED_COLOR, INACTIVE_COLOR,
    COMPARISON_OUTLINE,
)


def steps_with_event(steps, event):
    """Select events for assertions without relying on fixed step positions."""
    matching_steps = []
    index = 0
    while index < len(steps):
        if steps[index]["event"] == event:
            matching_steps.append(steps[index])
        index += 1
    return matching_steps


def crowd_count(stop):
    """Comparison key for Python's independent sorting oracle in tests only."""
    return stop[1]


class TestMergeSort(unittest.TestCase):
    def test_typical_campus_ranking(self):
        stops = [
            ("Victoria Hall", 35), ("ARC", 58),
            ("Stauffer Library", 12), ("Mitchell Hall", 46),
        ]
        ranked_stops, steps = merge_sort(stops)
        self.assertEqual(ranked_stops, [
            ("ARC", 58), ("Mitchell Hall", 46),
            ("Victoria Hall", 35), ("Stauffer Library", 12),
        ])
        self.assertEqual(steps[-1]["stops"], ranked_stops)

    def test_ties_across_halves_preserve_input_order(self):
        stops = [("A", 20), ("B", 5), ("C", 20), ("D", 5)]
        ranked_stops, _ = merge_sort(stops)
        self.assertEqual(ranked_stops, [
            ("A", 20), ("C", 20), ("B", 5), ("D", 5),
        ])

    def test_equal_counts_are_not_sorted_alphabetically(self):
        stops = [("Zebra", 9), ("Maple", 9), ("Apple", 9)]
        ranked_stops, _ = merge_sort(stops)
        self.assertEqual(ranked_stops, stops)

    def test_already_descending(self):
        stops = [("A", 30), ("B", 20), ("C", 10)]
        ranked_stops, _ = merge_sort(stops)
        self.assertEqual(ranked_stops, stops)

    def test_ascending(self):
        ranked_stops, _ = merge_sort([("A", 10), ("B", 20), ("C", 30)])
        self.assertEqual(ranked_stops, [("C", 30), ("B", 20), ("A", 10)])

    def test_odd_number_of_stops(self):
        ranked_stops, _ = merge_sort([("A", 3), ("B", 8), ("C", 1)])
        self.assertEqual(ranked_stops, [("B", 8), ("A", 3), ("C", 1)])

    def test_empty_list(self):
        stops = []
        ranked_stops, steps = merge_sort(stops)
        self.assertEqual(ranked_stops, [])
        self.assertIsNot(ranked_stops, stops)
        self.assertEqual(steps_with_event(steps, "compare"), [])
        self.assertEqual(steps[0]["event"], "base_case")
        self.assertEqual(steps[-1]["event"], "complete")

    def test_single_stop_needs_no_comparisons(self):
        stops = [("A", 7)]
        ranked_stops, steps = merge_sort(stops)
        self.assertEqual(ranked_stops, stops)
        self.assertIsNot(ranked_stops, stops)
        self.assertEqual(steps_with_event(steps, "compare"), [])
        self.assertEqual(steps_with_event(steps, "divide"), [])
        self.assertEqual(steps[-1]["event"], "complete")

    def test_all_zero_counts_keep_their_order(self):
        stops = [("A", 0), ("B", 0), ("C", 0)]
        ranked_stops, _ = merge_sort(stops)
        self.assertEqual(ranked_stops, stops)

    def test_zero_and_positive_counts(self):
        ranked_stops, _ = merge_sort([("A", 0), ("B", 2), ("C", 0)])
        self.assertEqual(ranked_stops, [("B", 2), ("A", 0), ("C", 0)])

    def test_duplicate_tuples_are_not_removed(self):
        stops = [("A", 7), ("A", 7), ("B", 2)]
        ranked_stops, _ = merge_sort(stops)
        self.assertEqual(ranked_stops, stops)
        self.assertEqual(len(ranked_stops), 3)

    def test_original_input_is_unchanged(self):
        stops = [("A", 1), ("B", 3), ("C", 2)]
        original_stops = stops.copy()
        ranked_stops, _ = merge_sort(stops)
        self.assertEqual(stops, original_stops)
        self.assertIsNot(ranked_stops, stops)
        ranked_stops[0] = ("Changed result", 99)
        self.assertEqual(stops, original_stops)

    def test_large_integer_counts(self):
        # Core sorting compares integers directly, without converting to floats.
        stops = [("A", 10 ** 30), ("B", 10 ** 30 + 1), ("C", 0)]
        ranked_stops, _ = merge_sort(stops)
        self.assertEqual(ranked_stops, [stops[1], stops[0], stops[2]])

    def test_seeded_cases_match_independent_reference(self):
        # The fixed seed makes failures reproducible. Built-in sorting is used
        # only here to validate our algorithm, as permitted by the guidelines.
        generator = random.Random(121)
        size = 0
        while size <= 30:
            stops = []
            index = 0
            while index < size:
                stops.append((f"Stop {index}", generator.randint(0, 7)))
                index += 1
            with self.subTest(size=size):
                ranked_stops, _ = merge_sort(stops)
                expected = sorted(stops, key=crowd_count, reverse=True)
                self.assertEqual(ranked_stops, expected)
            size += 1


class TestRecordedSteps(unittest.TestCase):
    def test_two_stop_trace_matches_hand_worked_merge(self):
        stops = [("A", 1), ("B", 2)]
        ranked_stops, steps = merge_sort(stops)
        comparisons = steps_with_event(steps, "compare")
        self.assertEqual(len(comparisons), 1)
        self.assertEqual(comparisons[0]["compared_indices"], (0, 1))
        self.assertEqual(comparisons[0]["stops"], stops)
        self.assertEqual(comparisons[0]["merged"], [])

        merges = steps_with_event(steps, "merge")
        self.assertEqual(len(merges), 2)
        self.assertEqual(merges[0]["merged"], [("B", 2)])
        self.assertEqual(merges[1]["merged"], [("B", 2), ("A", 1)])
        self.assertEqual(merges[0]["stops"], stops)
        self.assertEqual(merges[1]["stops"], stops)
        self.assertEqual(steps_with_event(steps, "merged")[0]["stops"], ranked_stops)
        self.assertEqual(steps[-1]["event"], "complete")

    def test_tied_merge_records_left_choice(self):
        _, steps = merge_sort([("Z", 5), ("A", 5)])
        merges = steps_with_event(steps, "merge")
        self.assertEqual(merges[0]["merged"], [("Z", 5)])
        self.assertEqual(merges[1]["merged"], [("Z", 5), ("A", 5)])

    def test_both_remainder_paths_need_no_extra_comparison(self):
        cases = [[("A", 1), ("B", 2)], [("A", 2), ("B", 1)]]
        case_index = 0
        while case_index < len(cases):
            with self.subTest(stops=cases[case_index]):
                _, steps = merge_sort(cases[case_index])
                self.assertEqual(len(steps_with_event(steps, "compare")), 1)
                self.assertEqual(len(steps_with_event(steps, "merge")), 2)
            case_index += 1

    def test_recursion_records_real_segments_and_depths(self):
        _, steps = merge_sort([("A", 3), ("B", 8), ("C", 1)])
        divisions = steps_with_event(steps, "divide")
        self.assertEqual(len(divisions), 2)
        self.assertEqual(
            (divisions[0]["start"], divisions[0]["middle"],
             divisions[0]["end"], divisions[0]["depth"]),
            (0, 1, 3, 0),
        )
        self.assertEqual(
            (divisions[1]["start"], divisions[1]["middle"],
             divisions[1]["end"], divisions[1]["depth"]),
            (1, 2, 3, 1),
        )
        self.assertEqual(len(steps_with_event(steps, "base_case")), 3)

    def test_trace_is_specific_to_actual_input(self):
        _, descending_steps = merge_sort([("A", 3), ("B", 2), ("C", 1)])
        _, mixed_steps = merge_sort([("A", 2), ("B", 1), ("C", 3)])
        # Descending: compare B/C, then A/B. Mixed: compare B/C, then A/C, A/B.
        self.assertEqual(len(steps_with_event(descending_steps, "compare")), 2)
        self.assertEqual(len(steps_with_event(mixed_steps, "compare")), 3)

    def test_snapshots_do_not_share_mutable_lists(self):
        stops = [("A", 1), ("B", 2)]
        ranked_stops, steps = merge_sort(stops)
        comparisons = steps_with_event(steps, "compare")
        merges = steps_with_event(steps, "merge")
        ranked_stops[0] = ("Changed result", 99)
        stops[0] = ("Changed input", 99)
        steps[0]["stops"][0] = ("Changed step", 99)
        merges[0]["merged"].append(("Changed merge", 99))

        self.assertEqual(comparisons[0]["stops"], [("A", 1), ("B", 2)])
        self.assertEqual(comparisons[0]["merged"], [])
        self.assertEqual(merges[1]["merged"], [("B", 2), ("A", 1)])
        self.assertEqual(steps[-1]["stops"], [("B", 2), ("A", 1)])

    def test_calls_have_independent_histories(self):
        first_ranking, first_steps = merge_sort([("A", 1), ("B", 2)])
        second_ranking, second_steps = merge_sort([("C", 8)])
        first_ranking.clear()
        first_steps[-1]["stops"].clear()
        first_steps.clear()
        self.assertEqual(second_ranking, [("C", 8)])
        self.assertEqual(second_steps[-1]["stops"], [("C", 8)])
        self.assertEqual(second_steps[-1]["event"], "complete")

    def test_every_snapshot_preserves_records_and_valid_indices(self):
        stops = [("A", 2), ("B", 5), ("C", 0), ("A", 2), ("D", 5)]
        ranked_stops, steps = merge_sort(stops)
        self.assertEqual(len(steps_with_event(steps, "complete")), 1)
        index = 0
        while index < len(steps):
            step = steps[index]
            with self.subTest(step=index, event=step["event"]):
                self.assertCountEqual(step["stops"], stops)
                self.assertGreaterEqual(step["start"], 0)
                self.assertLessEqual(step["start"], step["end"])
                self.assertLessEqual(step["end"], len(stops))
                self.assertGreaterEqual(step["depth"], 0)
                self.assertTrue(step["explanation"].strip())
                if step["middle"] is not None:
                    self.assertLess(step["start"], step["middle"])
                    self.assertLess(step["middle"], step["end"])
                if step["event"] == "compare":
                    left_index, right_index = step["compared_indices"]
                    self.assertGreaterEqual(left_index, step["start"])
                    self.assertLess(left_index, step["middle"])
                    self.assertGreaterEqual(right_index, step["middle"])
                    self.assertLess(right_index, step["end"])
            index += 1
        self.assertEqual(steps[-1]["stops"], ranked_stops)


class TestInputParsing(unittest.TestCase):
    def test_custom_input_becomes_tuples_in_original_order(self):
        input_text = "Victoria Hall, 35\nARC, 58\nStauffer Library, 12"
        self.assertEqual(parse_stop_data(input_text), [
            ("Victoria Hall", 35), ("ARC", 58), ("Stauffer Library", 12),
        ])

    def test_whitespace_blank_lines_and_windows_line_endings(self):
        input_text = "\r\n  ARC  ,  58  \r\n \t\r\n\tVictoria Hall, 35\t\r\n"
        self.assertEqual(parse_stop_data(input_text), [("ARC", 58), ("Victoria Hall", 35)])

    def test_zero_and_maximum_crowd_are_accepted(self):
        self.assertEqual(
            parse_stop_data(f"Empty stop, 0\nBusy stop, {MAX_CROWD_COUNT}"),
            [("Empty stop", 0), ("Busy stop", MAX_CROWD_COUNT)],
        )

    def test_leading_zeros_are_accepted_even_for_long_digit_strings(self):
        self.assertEqual(parse_stop_data("ARC, 00007\nLibrary, 000"), [
            ("ARC", 7), ("Library", 0),
        ])
        self.assertEqual(parse_stop_data("ARC, " + "0" * 5000 + "7"), [("ARC", 7)])

    def test_empty_and_missing_input_get_helpful_message(self):
        empty_inputs = [None, "", " ", "\n\r\n\t "]
        index = 0
        while index < len(empty_inputs):
            with self.subTest(input_text=empty_inputs[index]):
                with self.assertRaisesRegex(ValueError, "Enter at least one stop"):
                    parse_stop_data(empty_inputs[index])
            index += 1

    def test_non_text_input_is_rejected(self):
        invalid_inputs = [5, 2.5, True, [], {}, b"ARC, 7"]
        index = 0
        while index < len(invalid_inputs):
            with self.subTest(input_value=invalid_inputs[index]):
                with self.assertRaisesRegex(ValueError, "as text"):
                    parse_stop_data(invalid_inputs[index])
            index += 1

    def test_invalid_counts_are_rejected_with_line_number(self):
        invalid_counts = [
            "-1", "-0", "+3", "2.5", "3.0", "abc", "NaN", "inf",
            "infinity", "1e2", "1_000", "0x10", "True", "", "1 2",
            "\u0663", "\uff13", "\u00b2",
        ]
        index = 0
        while index < len(invalid_counts):
            with self.subTest(count=invalid_counts[index]):
                with self.assertRaisesRegex(ValueError, r"^Line 2:.*digits 0-9"):
                    parse_stop_data("Valid stop, 7\nARC, " + invalid_counts[index])
            index += 1

    def test_missing_names_are_rejected(self):
        with self.assertRaisesRegex(ValueError, r"^Line 1:.*name cannot be empty"):
            parse_stop_data("   , 7")

    def test_wrong_number_of_fields_is_rejected(self):
        invalid_lines = ["ARC", "ARC 7", "ARC; 7", "ARC, 7, extra", "ARC,,7", "ARC, 1,000"]
        index = 0
        while index < len(invalid_lines):
            with self.subTest(line=invalid_lines[index]):
                with self.assertRaisesRegex(ValueError, r"^Line 1:.*exactly one comma"):
                    parse_stop_data(invalid_lines[index])
            index += 1

    def test_duplicate_names_ignore_case_and_surrounding_spaces(self):
        duplicates = ["ARC", "arc", "  ArC  "]
        index = 0
        while index < len(duplicates):
            with self.subTest(name=duplicates[index]):
                with self.assertRaisesRegex(ValueError, r"^Line 2:.*is repeated"):
                    parse_stop_data("ARC, 7\n" + duplicates[index] + ", 9")
            index += 1

    def test_duplicate_line_number_includes_blank_lines(self):
        with self.assertRaisesRegex(ValueError, r"^Line 4:.*is repeated"):
            parse_stop_data("\nARC, 7\n\narc, 9")

    def test_non_ascii_names_and_punctuation_are_preserved(self):
        self.assertEqual(parse_stop_data("Biblioth\u00e8que, 12\nQueen's - West, 7"), [
            ("Biblioth\u00e8que", 12), ("Queen's - West", 7),
        ])

    def test_unicode_name_case_is_handled_consistently(self):
        with self.assertRaisesRegex(ValueError, r"^Line 2:.*is repeated"):
            parse_stop_data("Stra\u00dfe, 2\nSTRASSE, 3")

    def test_control_characters_inside_names_are_rejected(self):
        invalid_names = ["AR\x00C", "AR\tC", "AR\x7fC", "AR\u200bC"]
        index = 0
        while index < len(invalid_names):
            with self.subTest(name=invalid_names[index]):
                with self.assertRaisesRegex(ValueError, r"^Line 1:.*visible characters"):
                    parse_stop_data(invalid_names[index] + ", 7")
            index += 1

    def test_name_length_boundary(self):
        valid_name = "A" * MAX_NAME_LENGTH
        self.assertEqual(parse_stop_data(valid_name + ", 7"), [(valid_name, 7)])
        with self.assertRaisesRegex(ValueError, r"^Line 1:.*characters long"):
            parse_stop_data(valid_name + "A, 7")

    def test_counts_above_limit_and_huge_integers_are_rejected(self):
        invalid_counts = [str(MAX_CROWD_COUNT + 1), "999999", "9" * 5000]
        index = 0
        while index < len(invalid_counts):
            with self.subTest(case=index):
                with self.assertRaisesRegex(ValueError, r"^Line 1:.*must not exceed"):
                    parse_stop_data("ARC, " + invalid_counts[index])
            index += 1

    def test_stop_count_boundary(self):
        lines = []
        index = 0
        while index < MAX_STOPS:
            lines.append(f"Stop {index}, {index}")
            index += 1
        parsed_stops = parse_stop_data("\n".join(lines))
        self.assertEqual(len(parsed_stops), MAX_STOPS)
        self.assertEqual(parsed_stops[-1], (f"Stop {MAX_STOPS - 1}", MAX_STOPS - 1))
        with self.assertRaisesRegex(ValueError, r"^Line 31:.*at most 30 stops"):
            parse_stop_data("\n".join(lines) + "\nExtra stop, 1")

    def test_total_input_length_boundary(self):
        valid_text = "ARC, 7"
        padded_text = valid_text + " " * (MAX_INPUT_CHARACTERS - len(valid_text))
        self.assertEqual(parse_stop_data(padded_text), [("ARC", 7)])
        with self.assertRaisesRegex(ValueError, "Input is too long"):
            parse_stop_data(padded_text + " ")

    def test_invalid_submission_raises_instead_of_returning_partial_data(self):
        with self.assertRaisesRegex(ValueError, r"^Line 3:"):
            parse_stop_data("ARC, 7\n\nInvalid stop, -2\nLibrary, 9")
        # A failed submission does not retain records for the next call.
        self.assertEqual(parse_stop_data("ARC, 9"), [("ARC", 9)])

    def test_calls_return_independent_lists(self):
        first_stops = parse_stop_data("ARC, 7")
        second_stops = parse_stop_data("ARC, 7")
        first_stops.clear()
        self.assertEqual(second_stops, [("ARC", 7)])

    def test_parsed_data_sorts_stably_without_changing_input(self):
        parsed_stops = parse_stop_data("Z stop, 20\nLow stop, 5\nA stop, 20")
        original_stops = parsed_stops.copy()
        ranked_stops, steps = merge_sort(parsed_stops)
        self.assertEqual(ranked_stops, [("Z stop", 20), ("A stop", 20), ("Low stop", 5)])
        self.assertEqual(parsed_stops, original_stops)
        self.assertEqual(steps[0]["stops"], original_stops)
        self.assertEqual(steps[-1]["stops"], ranked_stops)

    def test_single_zero_count_stop_can_be_parsed_and_sorted(self):
        parsed_stops = parse_stop_data("ARC, 0")
        ranked_stops, steps = merge_sort(parsed_stops)
        self.assertEqual(ranked_stops, [("ARC", 0)])
        self.assertEqual(steps_with_event(steps, "compare"), [])


class TestSampleData(unittest.TestCase):
    def test_generated_samples_follow_the_custom_input_rules(self):
        # Check properties, not exact random values or a promise of different runs.
        attempt = 0
        expected_names = ["Victoria Hall", "ARC", "Stauffer Library", "Mitchell Hall"]
        while attempt < 5:
            sample_text = generate_sample_data()
            self.assertIsInstance(sample_text, str)
            parsed_stops = parse_stop_data(sample_text)
            self.assertEqual(len(parsed_stops), 4)
            index = 0
            while index < len(parsed_stops):
                name, count = parsed_stops[index]
                self.assertEqual(name, expected_names[index])
                self.assertGreaterEqual(count, 0)
                self.assertLessEqual(count, 100)
                index += 1
            ranked_stops, _ = merge_sort(parsed_stops)
            self.assertEqual(ranked_stops, sorted(parsed_stops, key=crowd_count, reverse=True))
            attempt += 1


class TestRecommendations(unittest.TestCase):
    def test_empty_ranking_has_no_destination(self):
        self.assertEqual(
            recommend_shuttle([]),
            "No recommendation is available until stops have been ranked.",
        )

    def test_highest_crowd_is_recommended(self):
        self.assertEqual(
            recommend_shuttle([("ARC", 58), ("Library", 12)]),
            "Send an additional shuttle to ARC. Reported crowd: 58.",
        )

    def test_top_tie_explains_original_input_order(self):
        _, _, recommendation, _ = rank_stops("Z stop, 20\nLow stop, 5\nA stop, 20")
        self.assertTrue(recommendation.startswith("Send an additional shuttle to Z stop."))
        self.assertIn("shared by Z stop, A stop", recommendation)
        self.assertIn("Z stop was entered first", recommendation)
        self.assertNotIn("Low stop", recommendation)

    def test_all_zero_crowds_do_not_request_an_extra_shuttle(self):
        _, _, recommendation, _ = rank_stops("ARC, 0\nLibrary, 0")
        self.assertTrue(recommendation.startswith("No additional shuttle is needed"))

    def test_single_stop_recommendation_depends_on_count(self):
        _, _, positive_recommendation, _ = rank_stops("ARC, 1")
        _, _, zero_recommendation, _ = rank_stops("ARC, 0")
        self.assertEqual(positive_recommendation, "Send an additional shuttle to ARC. Reported crowd: 1.")
        self.assertTrue(zero_recommendation.startswith("No additional shuttle is needed"))


class TestInterfaceCallbacks(unittest.TestCase):
    def test_rank_returns_table_recommendation_and_actual_history(self):
        session, rows, recommendation, status = rank_stops("Library, 12\nARC, 58")
        self.assertEqual(rows, [[1, "ARC", 58], [2, "Library", 12]])
        self.assertEqual(session["ranked_stops"], [("ARC", 58), ("Library", 12)])
        self.assertEqual(session["steps"][0]["stops"], [("Library", 12), ("ARC", 58)])
        self.assertEqual(session["steps"][-1]["stops"], session["ranked_stops"])
        self.assertEqual(session["step_index"], 0)
        self.assertEqual(recommendation, "Send an additional shuttle to ARC. Reported crowd: 58.")
        self.assertTrue(status.startswith("Ranked 2 stops"))

    def test_invalid_input_returns_error_and_empty_results(self):
        previous_session, _, _, _ = rank_stops("ARC, 58")
        session, rows, recommendation, status = rank_stops("ARC, -1")
        self.assertEqual(session["ranked_stops"], [])
        self.assertEqual(session["steps"], [])
        self.assertEqual(session["input_text"], "ARC, -1")
        self.assertEqual(rows, [])
        self.assertEqual(recommendation, "")
        self.assertIn("Line 1:", status)
        self.assertIn("digits 0-9", status)
        self.assertEqual(previous_session["ranked_stops"], [("ARC", 58)])

    def test_empty_submission_has_no_old_results(self):
        session, rows, recommendation, status = rank_stops(" \n\t")
        self.assertEqual(session["ranked_stops"], [])
        self.assertEqual(session["steps"], [])
        self.assertEqual(rows, [])
        self.assertEqual(recommendation, "")
        self.assertIn("Enter at least one stop", status)

    def test_sessions_do_not_share_nested_history(self):
        first_session, first_rows, _, _ = rank_stops("ARC, 7\nLibrary, 9")
        second_session, second_rows, _, _ = rank_stops("Gym, 2")
        first_session["steps"][0]["stops"].clear()
        first_session["ranked_stops"].clear()
        first_rows[0][1] = "Changed row"
        self.assertEqual(second_session["ranked_stops"], [("Gym", 2)])
        self.assertEqual(second_session["steps"][0]["stops"], [("Gym", 2)])
        self.assertEqual(second_rows, [[1, "Gym", 2]])

    def test_editing_input_clears_results_and_history(self):
        previous_session, _, _, _ = rank_stops("ARC, 7")
        session, rows, recommendation, status = clear_results("ARC, 8", previous_session)
        self.assertEqual(session["ranked_stops"], [])
        self.assertEqual(session["steps"], [])
        self.assertEqual(session["step_index"], 0)
        self.assertEqual(rows, [])
        self.assertEqual(recommendation, "")
        self.assertIn("Input changed", status)

    def test_delayed_edit_does_not_erase_matching_ranked_results(self):
        ranked_outputs = rank_stops("ARC, 7")
        delayed_outputs = clear_results("ARC, 7", ranked_outputs[0])
        self.assertEqual(delayed_outputs, ranked_outputs)

    def test_delayed_edit_preserves_matching_validation_message(self):
        error_outputs = rank_stops("ARC, -1")
        delayed_outputs = clear_results("ARC, -1", error_outputs[0])
        self.assertEqual(delayed_outputs, error_outputs)

    def test_sample_callback_returns_editable_data_and_clears_results(self):
        text, session, rows, recommendation, status = load_sample()
        self.assertEqual(len(parse_stop_data(text)), 4)
        self.assertEqual(session["input_text"], text)
        self.assertEqual(session["status"], status)
        self.assertEqual(session["steps"], [])
        self.assertFalse(session["playing"])
        self.assertEqual(rows, [])
        self.assertEqual(recommendation, "")
        self.assertIn("Sample loaded", status)

    def test_clear_callback_returns_blank_input_and_fresh_state(self):
        text, session, rows, recommendation, status = clear_form()
        self.assertEqual(text, "")
        self.assertEqual(session["input_text"], "")
        self.assertEqual(session["status"], status)
        self.assertEqual(session["steps"], [])
        self.assertFalse(session["playing"])
        self.assertEqual(rows, [])
        self.assertEqual(recommendation, "")
        session["steps"].append("modified")
        self.assertEqual(clear_form()[1]["steps"], [])

    def test_stop_names_stay_plain_text_in_callback_outputs(self):
        _, rows, recommendation, _ = rank_stops("<b>ARC</b>, 5")
        self.assertEqual(rows, [[1, "<b>ARC</b>", 5]])
        self.assertEqual(recommendation, "Send an additional shuttle to <b>ARC</b>. Reported crowd: 5.")

    def test_maximum_size_submission_reaches_the_interface_results(self):
        text_lines = []
        index = 0
        while index < MAX_STOPS:
            text_lines.append(f"Stop {index}, {index}")
            index += 1
        session, rows, recommendation, status = rank_stops("\n".join(text_lines))
        self.assertEqual(len(rows), MAX_STOPS)
        self.assertEqual(rows[0], [1, "Stop 29", 29])
        self.assertEqual(rows[-1], [30, "Stop 0", 0])
        self.assertEqual(session["steps"][-1]["event"], "complete")
        self.assertIn("Stop 29", recommendation)
        self.assertTrue(status.startswith("Ranked 30 stops"))


class TestStepNavigation(unittest.TestCase):
    def test_no_history_has_no_available_navigation(self):
        session = new_session_state()
        details = current_step_details(session)
        self.assertIsNone(details["step"])
        self.assertEqual(details["label"], "No sorting steps yet")
        self.assertFalse(details["can_previous"])
        self.assertFalse(details["can_next"])
        self.assertFalse(details["can_reset"])
        self.assertEqual(previous_step(session)["step_index"], 0)
        self.assertEqual(next_step(session)["step_index"], 0)
        self.assertEqual(reset_steps(session)["step_index"], 0)

    def test_new_run_starts_at_its_actual_first_event(self):
        session = rank_stops("A, 1\nB, 2")[0]
        details = current_step_details(session)
        self.assertEqual(details["label"], "Step 1 of 8: Dividing")
        self.assertIs(details["step"], session["steps"][0])
        self.assertFalse(details["can_previous"])
        self.assertTrue(details["can_next"])
        self.assertFalse(details["can_reset"])

    def test_next_and_previous_replay_existing_history(self):
        session = rank_stops("A, 1\nB, 2")[0]
        original_history = deepcopy(session["steps"])
        moved = next_step(session)
        self.assertEqual(moved["step_index"], 1)
        self.assertEqual(session["step_index"], 0)
        self.assertIs(moved["steps"], session["steps"])
        self.assertIs(current_step_details(moved)["step"], session["steps"][1])
        returned = previous_step(moved)
        self.assertEqual(returned["step_index"], 0)
        self.assertEqual(session["steps"], original_history)

    def test_navigation_stays_at_both_boundaries(self):
        session = rank_stops("A, 1\nB, 2")[0]
        self.assertEqual(previous_step(session)["step_index"], 0)
        index = 0
        while index < len(session["steps"]) + 3:
            session = next_step(session)
            index += 1
        self.assertEqual(session["step_index"], len(session["steps"]) - 1)
        details = current_step_details(session)
        self.assertEqual(details["step"]["event"], "complete")
        self.assertFalse(details["can_next"])
        self.assertTrue(details["can_previous"])
        self.assertTrue(details["can_reset"])

    def test_reset_keeps_input_ranking_and_history(self):
        session = rank_stops("A, 1\nB, 2")[0]
        session = next_step(next_step(session))
        reset_session = reset_steps(session)
        self.assertEqual(reset_session["step_index"], 0)
        self.assertEqual(session["step_index"], 2)
        self.assertEqual(reset_session["input_text"], "A, 1\nB, 2")
        self.assertEqual(reset_session["ranked_stops"], [("B", 2), ("A", 1)])
        self.assertIs(reset_session["steps"], session["steps"])

    def test_single_stop_replays_base_case_then_completion(self):
        session = rank_stops("ARC, 0")[0]
        self.assertEqual(current_step_details(session)["label"], "Step 1 of 2: Base case")
        session = next_step(session)
        self.assertEqual(current_step_details(session)["label"], "Step 2 of 2: Sorting complete")
        self.assertFalse(current_step_details(session)["can_next"])

    def test_single_saved_event_disables_all_navigation(self):
        session = rank_stops("ARC, 7")[0]
        session["steps"] = [session["steps"][-1]]
        details = current_step_details(session)
        self.assertFalse(details["can_previous"])
        self.assertFalse(details["can_next"])
        self.assertFalse(details["can_reset"])
        self.assertEqual(next_step(session)["step_index"], 0)

    def test_navigation_is_specific_to_each_session(self):
        first = rank_stops("A, 1\nB, 2")[0]
        second = rank_stops("C, 3\nD, 4")[0]
        first = next_step(next_step(first))
        self.assertEqual(first["step_index"], 2)
        self.assertEqual(second["step_index"], 0)
        self.assertEqual(second["steps"][0]["stops"], [("C", 3), ("D", 4)])

    def test_replacement_run_starts_from_its_own_first_step(self):
        previous = next_step(rank_stops("A, 1\nB, 2")[0])
        replacement = rank_stops("C, 3")[0]
        self.assertEqual(previous["step_index"], 1)
        self.assertEqual(replacement["step_index"], 0)
        self.assertEqual(current_step_details(replacement)["step"]["stops"], [("C", 3)])

    def test_explanation_and_merge_prefix_match_the_recorded_event(self):
        session = rank_stops("A, 1\nB, 2")[0]
        while current_step_details(session)["step"]["event"] != "merge":
            session = next_step(session)
        details = current_step_details(session)
        self.assertEqual(details["merged_text"], "1. B: 2")
        self.assertIn(details["step"]["explanation"], details["explanation"])
        self.assertIn("Recursion depth: 0", details["explanation"])
        self.assertEqual(details["step"]["stops"], [("A", 1), ("B", 2)])

    def test_edit_clear_sample_and_validation_error_remove_visualization(self):
        session = next_step(rank_stops("A, 1\nB, 2")[0])
        cleared_sessions = [
            clear_results("A, -1", session)[0], rank_stops("A, -1")[0],
            clear_form()[1], load_sample()[1],
        ]
        index = 0
        while index < len(cleared_sessions):
            details = current_step_details(cleared_sessions[index])
            self.assertIsNone(details["step"])
            self.assertEqual(details["merged_text"], "")
            index += 1

    def test_delayed_matching_edit_preserves_navigation_position(self):
        session = next_step(rank_stops("A, 1\nB, 2")[0])
        same_session = clear_results("A, 1\nB, 2", session)[0]
        self.assertEqual(same_session["step_index"], 1)
        self.assertIs(same_session["steps"], session["steps"])


class TestStepCharts(unittest.TestCase):
    def test_gui_serializes_chart_with_browser_compatible_png_type(self):
        import base64
        import gradio as gr
        from app import CHART_FORMAT

        plot = gr.Plot(format=CHART_FORMAT)
        session = rank_stops("A, 1\nB, 2")[0]
        payload = plot.postprocess(create_step_chart(session["steps"][0]))
        prefix, encoded_image = payload.plot.split(",", 1)
        self.assertEqual(prefix, "data:image/png;base64")
        self.assertTrue(base64.b64decode(encoded_image).startswith(b"\x89PNG\r\n\x1a\n"))

    def assert_bar_colors(self, figure, expected_colors):
        from matplotlib.colors import to_rgba

        bars = figure.axes[0].patches
        self.assertEqual(len(bars), len(expected_colors))
        index = 0
        while index < len(bars):
            self.assertEqual(bars[index].get_facecolor(), to_rgba(expected_colors[index]))
            index += 1

    def test_dividing_chart_uses_unsorted_snapshot_and_blue(self):
        session = rank_stops("A, 1\nB, 3\nC, 2")[0]
        figure = create_step_chart(session["steps"][0])
        axes = figure.axes[0]
        self.assertEqual([bar.get_width() for bar in axes.patches], [1, 3, 2])
        self.assertEqual([label.get_text() for label in axes.get_yticklabels()], ["1. A", "2. B", "3. C"])
        self.assertTrue(axes.yaxis_inverted())
        self.assert_bar_colors(figure, [DIVIDING_COLOR] * 3)

    def test_inactive_stops_are_gray_and_split_line_matches_midpoint(self):
        session = rank_stops("A, 1\nB, 2\nC, 3\nD, 4")[0]
        step = steps_with_event(session["steps"], "divide")[1]
        figure = create_step_chart(step)
        self.assert_bar_colors(figure, [DIVIDING_COLOR, DIVIDING_COLOR, INACTIVE_COLOR, INACTIVE_COLOR])
        self.assertEqual(list(figure.axes[0].lines[0].get_ydata()), [0.5, 0.5])

    def test_comparison_has_orange_bars_and_dark_outlines(self):
        from matplotlib.colors import to_rgba

        session = rank_stops("A, 1\nB, 2\nC, 3\nD, 4")[0]
        step = steps_with_event(session["steps"], "compare")[0]
        figure = create_step_chart(step)
        self.assert_bar_colors(figure, [MERGING_COLOR, MERGING_COLOR, INACTIVE_COLOR, INACTIVE_COLOR])
        bars = figure.axes[0].patches
        self.assertEqual(bars[0].get_edgecolor(), to_rgba(COMPARISON_OUTLINE))
        self.assertEqual(bars[1].get_edgecolor(), to_rgba(COMPARISON_OUTLINE))
        self.assertGreater(bars[0].get_linewidth(), bars[2].get_linewidth())

    def test_merge_appends_do_not_prematurely_change_main_chart(self):
        session = rank_stops("A, 1\nB, 2")[0]
        merge_step = steps_with_event(session["steps"], "merge")[0]
        writeback_step = steps_with_event(session["steps"], "merged")[0]
        merge_figure = create_step_chart(merge_step)
        writeback_figure = create_step_chart(writeback_step)
        self.assertEqual([bar.get_width() for bar in merge_figure.axes[0].patches], [1, 2])
        self.assertEqual([bar.get_width() for bar in writeback_figure.axes[0].patches], [2, 1])
        self.assert_bar_colors(merge_figure, [MERGING_COLOR, MERGING_COLOR])
        self.assert_bar_colors(writeback_figure, [MERGING_COLOR, MERGING_COLOR])

    def test_completed_chart_is_green_and_matches_final_ranking(self):
        session = rank_stops("A, 1\nB, 3\nC, 2")[0]
        figure = create_step_chart(session["steps"][-1])
        axes = figure.axes[0]
        self.assertEqual([bar.get_width() for bar in axes.patches], [3, 2, 1])
        self.assertEqual([label.get_text() for label in axes.get_yticklabels()], ["1. B", "2. C", "3. A"])
        self.assert_bar_colors(figure, [COMPLETED_COLOR] * 3)

    def test_zero_crowds_have_markers_labels_and_nonzero_axis_range(self):
        session = rank_stops("A, 0\nB, 0")[0]
        figure = create_step_chart(session["steps"][-1])
        axes = figure.axes[0]
        self.assertEqual([bar.get_width() for bar in axes.patches], [0, 0])
        self.assertEqual(len(axes.collections), 2)
        self.assertEqual([text.get_text() for text in axes.texts], ["0", "0"])
        self.assertGreater(axes.get_xlim()[1], 0)
        self.assert_bar_colors(figure, [COMPLETED_COLOR, COMPLETED_COLOR])

    def test_empty_algorithm_snapshot_renders_without_error(self):
        _, steps = merge_sort([])
        figure = create_step_chart(steps[-1])
        self.assertEqual(len(figure.axes[0].patches), 0)
        self.assertEqual(figure.axes[0].texts[0].get_text(), "No stops to display.")
        figure.savefig(io.BytesIO(), format="svg")

    def test_custom_names_are_literal_and_long_names_wrap(self):
        name = r"$\not_a_math_command$"
        long_name = "A" * MAX_NAME_LENGTH
        session = rank_stops(f"{name}, 2\n{long_name}, 1")[0]
        figure = create_step_chart(session["steps"][0])
        labels = figure.axes[0].get_yticklabels()
        self.assertEqual(labels[0].get_text(), "1. " + name)
        self.assertFalse(labels[0].get_parse_math())
        self.assertIn("\n", labels[1].get_text())
        figure.savefig(io.BytesIO(), format="svg")

    def test_maximum_stop_count_renders_and_history_is_unchanged(self):
        lines = []
        index = 0
        while index < MAX_STOPS:
            lines.append(f"Stop {index}, {index}")
            index += 1
        session = rank_stops("\n".join(lines))[0]
        history_before = deepcopy(session["steps"])
        figure = create_step_chart(session["steps"][-1])
        self.assertEqual(len(figure.axes[0].patches), MAX_STOPS)
        figure.savefig(io.BytesIO(), format="svg")
        self.assertEqual(session["steps"], history_before)

    def test_figures_are_independent_and_do_not_accumulate_in_pyplot(self):
        from matplotlib import pyplot

        session = rank_stops("A, 1\nB, 2")[0]
        open_figures = pyplot.get_fignums()
        first = create_step_chart(session["steps"][0])
        second = create_step_chart(session["steps"][-1])
        self.assertIsNot(first, second)
        first.axes[0].patches[0].set_width(999)
        self.assertEqual(second.axes[0].patches[0].get_width(), 2)
        self.assertEqual(session["steps"][0]["stops"], [("A", 1), ("B", 2)])
        self.assertEqual(pyplot.get_fignums(), open_figures)

    def test_view_updates_chart_and_button_availability(self):
        empty_view = show_current_step(new_session_state())
        self.assertIsNone(empty_view[0].value)
        self.assertFalse(empty_view[0].visible)
        self.assertEqual(empty_view[1], "No sorting steps yet")
        self.assertFalse(empty_view[4].interactive)
        self.assertFalse(empty_view[5].interactive)
        self.assertFalse(empty_view[6].interactive)
        session = rank_stops("A, 1\nB, 2")[0]
        first_view = show_current_step(session)
        self.assertIsNotNone(first_view[0].value)
        self.assertTrue(first_view[0].visible)
        self.assertFalse(first_view[4].interactive)
        self.assertTrue(first_view[5].interactive)
        session["step_index"] = len(session["steps"]) - 1
        final_view = show_current_step(session)
        self.assertTrue(final_view[4].interactive)
        self.assertFalse(final_view[5].interactive)
        self.assertTrue(final_view[6].interactive)


class TestPlayback(unittest.TestCase):
    def test_counter_matches_hand_traced_comparison_events(self):
        session = rank_stops("A, 1\nB, 2")[0]
        self.assertEqual(session["comparison_counts"], [0, 0, 0, 1, 1, 1, 1, 1])
        self.assertEqual(count_comparisons([]), [])
        self.assertEqual(rank_stops("ARC, 0")[0]["comparison_counts"], [0, 0])

    def test_four_stop_example_has_five_comparisons(self):
        session = rank_stops("Victoria Hall, 35\nARC, 58\nStauffer Library, 12\nMitchell Hall, 46")[0]
        self.assertEqual(session["comparison_counts"][-1], 5)
        self.assertEqual(len(session["comparison_counts"]), len(session["steps"]))

    def test_play_then_pause_keeps_current_step_and_history(self):
        session = rank_stops("A, 1\nB, 2")[0]
        playing = toggle_playback(session)
        self.assertTrue(playing["playing"])
        self.assertFalse(session["playing"])
        self.assertEqual(playing["step_index"], 0)
        self.assertIs(playing["steps"], session["steps"])
        paused = toggle_playback(playing)
        self.assertFalse(paused["playing"])
        self.assertEqual(paused["step_index"], 0)

    def test_tick_moves_exactly_one_saved_event(self):
        playing = toggle_playback(rank_stops("A, 1\nB, 2")[0])
        history_before = deepcopy(playing["steps"])
        advanced = advance_playback(playing)
        self.assertEqual(advanced["step_index"], 1)
        self.assertTrue(advanced["playing"])
        self.assertEqual(playing["step_index"], 0)
        self.assertEqual(advanced["steps"], history_before)
        self.assertEqual(advanced["ranked_stops"], [("B", 2), ("A", 1)])

    def test_late_tick_after_pause_cannot_move_the_step(self):
        session = advance_playback(toggle_playback(rank_stops("A, 1\nB, 2")[0]))
        paused = toggle_playback(session)
        self.assertIs(advance_playback(paused), paused)
        self.assertEqual(paused["step_index"], 1)

    def test_playback_stops_at_completion_without_wrapping(self):
        session = toggle_playback(rank_stops("A, 1\nB, 2")[0])
        while session["playing"]:
            session = advance_playback(session)
        self.assertEqual(session["step_index"], 7)
        self.assertEqual(session["steps"][7]["event"], "complete")
        self.assertEqual(advance_playback(session)["step_index"], 7)

    def test_replay_restarts_finished_run_without_sorting_again(self):
        session = rank_stops("A, 1\nB, 2")[0]
        session["step_index"] = len(session["steps"]) - 1
        replay = toggle_playback(session)
        self.assertEqual(replay["step_index"], 0)
        self.assertTrue(replay["playing"])
        self.assertIs(replay["steps"], session["steps"])
        self.assertEqual(session["step_index"], 7)

    def test_manual_navigation_and_reset_pause_playback(self):
        session = advance_playback(toggle_playback(rank_stops("A, 1\nB, 2")[0]))
        for action, expected_index in [(previous_step, 0), (next_step, 2), (reset_steps, 0)]:
            with self.subTest(action=action.__name__):
                moved = action(session)
                self.assertFalse(moved["playing"])
                self.assertEqual(moved["step_index"], expected_index)
                self.assertEqual(advance_playback(moved)["step_index"], expected_index)

    def test_no_history_or_single_event_cannot_start_playback(self):
        self.assertFalse(toggle_playback(new_session_state())["playing"])
        session = rank_stops("ARC, 0")[0]
        session["steps"] = session["steps"][:1]
        self.assertFalse(toggle_playback(session)["playing"])

    def test_single_stop_plays_to_completion_without_comparisons(self):
        session = toggle_playback(rank_stops("ARC, 0")[0])
        session = advance_playback(session)
        self.assertFalse(session["playing"])
        self.assertEqual(session["step_index"], 1)
        self.assertEqual(show_current_step(session)[9], "0 / 0")

    def test_edits_samples_errors_and_new_runs_stop_playback(self):
        playing = toggle_playback(rank_stops("A, 1\nB, 2")[0])
        replacements = [
            clear_results("A, -1", playing)[0], load_sample()[1], clear_form()[1],
            rank_stops("A, -1")[0], rank_stops("C, 3")[0],
        ]
        for session in replacements:
            self.assertFalse(session["playing"])
            self.assertEqual(session["step_index"], 0)
            self.assertIs(advance_playback(session), session)
        self.assertTrue(playing["playing"])

    def test_delayed_matching_edit_preserves_playback(self):
        playing = toggle_playback(rank_stops("A, 1\nB, 2")[0])
        self.assertIs(clear_results("A, 1\nB, 2", playing)[0], playing)
        self.assertTrue(playing["playing"])

    def test_playback_is_independent_between_sessions(self):
        first = toggle_playback(rank_stops("A, 1\nB, 2")[0])
        second = rank_stops("C, 3\nD, 4")[0]
        first = advance_playback(first)
        self.assertEqual(first["step_index"], 1)
        self.assertEqual(second["step_index"], 0)
        self.assertFalse(second["playing"])

    def test_speed_multiplier_sets_the_expected_interval(self):
        self.assertEqual(playback_interval(0.5), 2.0)
        self.assertEqual(playback_interval(1), 1.0)
        self.assertAlmostEqual(playback_interval(1.5), 2 / 3)
        self.assertEqual(playback_interval(2), 0.5)

    def test_invalid_speeds_are_rejected(self):
        for speed in [None, "fast", "1", True, False, 0, -1, 0.49, 2.01, float("nan"), float("inf")]:
            with self.subTest(speed=speed):
                with self.assertRaises(ValueError):
                    playback_interval(speed)

    def test_speed_update_leaves_timer_active_setting_unchanged(self):
        timer_update = change_playback_speed(2)
        self.assertEqual(timer_update.value, 0.5)
        self.assertNotIn("active", timer_update.constructor_args)

    def test_counter_rewinds_and_resets_with_replay_position(self):
        session = rank_stops("A, 1\nB, 2")[0]
        session["step_index"] = 3
        self.assertEqual(show_current_step(session)[9], "1 / 1")
        self.assertEqual(show_current_step(previous_step(session))[9], "0 / 1")
        self.assertEqual(show_current_step(reset_steps(session))[9], "0 / 1")

    def test_play_button_timer_and_empty_view_stay_consistent(self):
        empty = show_current_step(new_session_state())
        self.assertFalse(empty[7].interactive)
        self.assertFalse(empty[8].active)
        self.assertTrue(empty[11].visible)
        session = rank_stops("A, 1\nB, 2")[0]
        playing = show_current_step(toggle_playback(session))
        self.assertEqual(playing[7].value, "Pause")
        self.assertTrue(playing[8].active)
        self.assertTrue(playing[6].interactive)
        self.assertFalse(playing[11].visible)
        session["step_index"] = len(session["steps"]) - 1
        complete = show_current_step(session)
        self.assertEqual(complete[7].value, "Replay")
        self.assertFalse(complete[8].active)
        self.assertIn('value="8" max="8"', complete[10])


class TestComprehensiveVerification(unittest.TestCase):
    def test_programmatic_sample_change_preserves_its_status_and_empty_history(self):
        outputs = load_sample()
        text, session = outputs[:2]
        self.assertEqual(clear_results(text, session), outputs[1:])
        self.assertIn("Sample loaded", session["status"])

    def test_programmatic_clear_change_preserves_its_status_and_empty_history(self):
        outputs = clear_form()
        text, session = outputs[:2]
        self.assertEqual(clear_results(text, session), outputs[1:])
        self.assertEqual(session["steps"], [])
        self.assertIn("Enter stop data", session["status"])

    def test_every_small_three_value_input_matches_stable_reference(self):
        # product() generates test inputs, not sorted results. This checks all
        # 1 + 3 + 9 + ... + 729 = 1,093 lists, including many tied counts.
        checked = 0
        for size in range(7):
            for counts in product([0, 1, 2], repeat=size):
                stops = [(f"Stop {index}", counts[index]) for index in range(size)]
                original = stops.copy()
                with self.subTest(counts=counts):
                    ranking, steps = merge_sort(stops)
                    self.assertEqual(ranking, sorted(original, key=crowd_count, reverse=True))
                    self.assertEqual(stops, original)
                    self.assertEqual(steps[-1]["stops"], ranking)
                    self.assertEqual(len(steps_with_event(steps, "complete")), 1)
                checked += 1
        self.assertEqual(checked, 1093)

    def test_seeded_histories_match_independent_merge_prefixes_and_writebacks(self):
        generator = random.Random(7121)
        for size in range(1, MAX_STOPS + 1):
            stops = [(f"Stop {index}", generator.randint(0, 5)) for index in range(size)]
            _, steps = merge_sort(stops)
            previous_snapshot = stops
            for index, step in enumerate(steps):
                with self.subTest(size=size, step=index, event=step["event"]):
                    self.assertCountEqual(step["stops"], stops)
                    start, end = step["start"], step["end"]
                    expected_group = sorted(stops[start:end], key=crowd_count, reverse=True)
                    if step["event"] == "merge":
                        self.assertEqual(step["merged"], expected_group[:len(step["merged"])])
                    if step["event"] == "merged":
                        self.assertEqual(step["stops"][start:end], expected_group)
                        self.assertEqual(step["merged"], expected_group)
                        self.assertEqual(step["stops"][:start], previous_snapshot[:start])
                        self.assertEqual(step["stops"][end:], previous_snapshot[end:])
                    else:
                        self.assertEqual(step["stops"], previous_snapshot)
                    previous_snapshot = step["stops"]

    def test_each_recorded_comparison_is_followed_by_the_correct_choice(self):
        generator = random.Random(7122)
        for size in range(2, MAX_STOPS + 1):
            stops = [(f"Stop {index}", generator.randint(0, 3)) for index in range(size)]
            _, steps = merge_sort(stops)
            for index, step in enumerate(steps):
                if step["event"] != "compare":
                    continue
                with self.subTest(size=size, step=index):
                    left_index, right_index = step["compared_indices"]
                    self.assertTrue(step["start"] <= left_index < step["middle"])
                    self.assertTrue(step["middle"] <= right_index < step["end"])
                    left = step["stops"][left_index]
                    right = step["stops"][right_index]
                    expected_choice = left if left[1] >= right[1] else right
                    following = steps[index + 1]
                    self.assertEqual(following["event"], "merge")
                    self.assertEqual(following["merged"], step["merged"] + [expected_choice])
                    self.assertEqual(following["stops"], step["stops"])

    def test_recursion_counts_cover_every_leaf_and_merge(self):
        for size in range(1, MAX_STOPS + 1):
            stops = [(f"Stop {index}", index % 4) for index in range(size)]
            _, steps = merge_sort(stops)
            with self.subTest(size=size):
                self.assertEqual(len(steps_with_event(steps, "base_case")), size)
                self.assertEqual(len(steps_with_event(steps, "divide")), size - 1)
                self.assertEqual(len(steps_with_event(steps, "merged")), size - 1)
                self.assertEqual(steps[-1]["depth"], 0)

    def test_comparisons_never_exceed_merge_sort_worst_case_bound(self):
        generator = random.Random(7123)
        for size in range(2, MAX_STOPS + 1):
            # Smallest power of two at least size gives ceil(log2(size)).
            power, levels = 1, 0
            while power < size:
                power *= 2
                levels += 1
            upper_bound = size * levels - power + 1
            for attempt in range(5):
                stops = [(f"Stop {index}", generator.randint(0, 10000)) for index in range(size)]
                _, steps = merge_sort(stops)
                with self.subTest(size=size, attempt=attempt):
                    self.assertLessEqual(len(steps_with_event(steps, "compare")), upper_bound)

    def test_all_limits_can_be_used_together_in_one_valid_submission(self):
        names = [f"Stop {index:02d} " + "x" * 52 for index in range(MAX_STOPS)]
        self.assertTrue(all(len(name) == MAX_NAME_LENGTH for name in names))
        input_text = "\n".join(f"{name}, {MAX_CROWD_COUNT}" for name in names)
        input_text += " " * (MAX_INPUT_CHARACTERS - len(input_text))
        session, rows, recommendation, _ = rank_stops(input_text)
        self.assertEqual(len(rows), MAX_STOPS)
        self.assertEqual([row[1] for row in rows], names)
        self.assertEqual(rows[-1][2], MAX_CROWD_COUNT)
        self.assertIn(f"Send an additional shuttle to {names[0]}", recommendation)
        self.assertEqual(session["steps"][-1]["stops"], session["ranked_stops"])

    def test_invalid_last_record_never_leaks_a_partial_ranking(self):
        valid_lines = [f"Stop {index}, {index}" for index in range(MAX_STOPS - 1)]
        invalid_lines = ["Broken, -1", "Broken, NaN", "Stop 0, 5", "Missing separator"]
        for invalid_line in invalid_lines:
            with self.subTest(last_line=invalid_line):
                session, rows, recommendation, status = rank_stops("\n".join(valid_lines + [invalid_line]))
                self.assertEqual(rows, [])
                self.assertEqual(recommendation, "")
                self.assertEqual(session["steps"], [])
                self.assertEqual(session["comparison_counts"], [])
                self.assertFalse(session["playing"])
                self.assertIn("Line 30:", status)

    def test_visible_special_names_survive_parsing_sorting_and_png_output(self):
        names = ["Queen's & West <Gate>", r"$\not_a_math_command$", "Bibliothèque", 'Stop "B"']
        session = rank_stops("\n".join(f"{name}, 3" for name in names))[0]
        self.assertEqual([stop[0] for stop in session["ranked_stops"]], names)
        figure = create_step_chart(session["steps"][-1])
        buffer = io.BytesIO()
        figure.savefig(buffer, format="png")
        self.assertTrue(buffer.getvalue().startswith(b"\x89PNG"))

    def test_manual_and_automatic_replay_never_call_the_sort_again(self):
        session = rank_stops("A, 1\nB, 2\nC, 2")[0]
        saved_history = deepcopy(session["steps"])
        with patch("app.merge_sort", side_effect=AssertionError("Replay must not sort again")):
            session = toggle_playback(session)
            while session["playing"]:
                session = advance_playback(session)
            session = previous_step(session)
            session = next_step(session)
            session = reset_steps(session)
            show_current_step(session)
        self.assertEqual(session["steps"], saved_history)
        self.assertEqual(session["ranked_stops"], [("B", 2), ("C", 2), ("A", 1)])

    def test_repeated_playback_cycles_preserve_history_and_comparison_totals(self):
        session = rank_stops("A, 0\nB, 7\nC, 7\nD, 2\nE, 0")[0]
        original = deepcopy(session)
        for cycle in range(10):
            session = toggle_playback(session)
            while session["playing"]:
                session = advance_playback(session)
            with self.subTest(cycle=cycle):
                self.assertEqual(session["step_index"], len(session["steps"]) - 1)
                self.assertEqual(session["steps"], original["steps"])
                self.assertEqual(session["comparison_counts"], original["comparison_counts"])
                self.assertEqual(session["ranked_stops"], original["ranked_stops"])

    def test_interleaved_session_actions_never_change_the_other_session(self):
        first = rank_stops("A, 1\nB, 4")[0]
        second = rank_stops("C, 5\nD, 3\nE, 5")[0]
        first_before = deepcopy(first)
        second = advance_playback(toggle_playback(second))
        self.assertEqual(first, first_before)
        second_before = deepcopy(second)
        first = advance_playback(toggle_playback(first))
        first = reset_steps(first)
        first = clear_results("A, -1", first)[0]
        self.assertEqual(second, second_before)
        self.assertEqual(second["ranked_stops"], [("C", 5), ("E", 5), ("D", 3)])

    def test_every_frame_of_a_real_run_serializes_to_png_without_mutating_history(self):
        import base64
        import gradio as gr
        from PIL import Image
        from matplotlib import pyplot
        from app import CHART_FORMAT

        session = rank_stops("Victoria Hall, 35\nARC, 58\nStauffer Library, 12\nMitchell Hall, 46")[0]
        original = deepcopy(session["steps"])
        open_figures = pyplot.get_fignums()
        plot = gr.Plot(format=CHART_FORMAT)
        for index in range(len(session["steps"])):
            session["step_index"] = index
            with self.subTest(step=index):
                figure = create_step_chart(session["steps"][index])
                # Use the same output format as the GUI's receiving Plot.
                encoded_plot = plot.postprocess(figure).plot
                self.assertTrue(encoded_plot.startswith("data:image/png;base64,"))
                self.assertEqual(len(figure.axes[0].patches), 4)
                image_bytes = base64.b64decode(encoded_plot.split(",", 1)[1])
                with Image.open(io.BytesIO(image_bytes)) as image:
                    self.assertEqual(image.format, "PNG")
                    image.verify()
        self.assertEqual(session["steps"], original)
        self.assertEqual(pyplot.get_fignums(), open_figures)


if __name__ == "__main__":
    unittest.main()
