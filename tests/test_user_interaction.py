import unittest
from unittest.mock import patch

from gd.session import GDSession
from gd.agents import _build_prompt, _response_quality_issue
from gd.floor import pick_next_speaker


class UserInteractionTests(unittest.TestCase):

    def setUp(self):

        self.session = GDSession(
            topic="Impact of AI on Employment",
            mode="join",
            rounds=3,
            student_name="Student",
            participant_count=4
        )

        self.agent = self.session.agent("rohan")

        self.argument = (
            "AI can replace repetitive tasks, "
            "but employee training can reduce job losses."
        )

    def prepare_discussion(self):

        self.session.phase = "discussion"
        self.session.round = 0
        self.session.agents_left = 0

    # Test 1: Store human contributions

    def test_student_contribution_saved(self):

        self.prepare_discussion()

        self.session.student_turn(self.argument)

        self.assertEqual(
            len(self.session.student_contributions),
            1
        )

        self.assertEqual(
            self.session.student_contributions[0]["text"],
            self.argument
        )

    # Test 2: Track pending human argument

    def test_pending_student_argument(self):

        self.prepare_discussion()

        self.session.student_turn(self.argument)

        self.assertIsNotNone(
            self.session.pending_student_argument
        )

        self.assertEqual(
            self.session.pending_student_argument["text"],
            self.argument
        )

    # Test 3: Include pending argument in AI prompt

    def test_pending_argument_in_prompt(self):

        self.prepare_discussion()

        self.session.student_turn(self.argument)

        system, user = _build_prompt(
            self.session,
            self.agent,
            "reply"
        )

        self.assertIn(
            "PENDING HUMAN ARGUMENT",
            user
        )

        self.assertIn(self.argument, user)

    # Test 4: Prioritize the addressed AI participant

    def test_addressed_agent_priority(self):

        self.prepare_discussion()

        self.session.student_turn(
            "Priya, what do you think about employee training?"
        )

        selected = pick_next_speaker(self.session)

        self.assertEqual(selected, "priya")

    # Test 5: Successful AI reply clears pending argument

    def test_successful_reply_clears_pending(self):

        self.prepare_discussion()

        self.session.student_turn(self.argument)

        with patch(
            "gd.session.generate_turn",
            return_value=(
                "Employee training can help workers adapt to automation.",
                "gemini: test-model"
            )
        ):

            self.session._agent_speaks(
                "rohan",
                "reply"
            )

        self.assertIsNone(
            self.session.pending_student_argument
        )

    # Test 6: Demo response preserves pending argument

    def test_demo_preserves_pending_argument(self):

        self.prepare_discussion()

        self.session.student_turn(self.argument)

        with patch(
            "gd.session.generate_turn",
            return_value=(
                "Both sides have important points.",
                "demo"
            )
        ):

            self.session._agent_speaks(
                "rohan",
                "reply"
            )

        self.assertIsNotNone(
            self.session.pending_student_argument
        )

    # Test 7: Passing clears pending argument

    def test_student_pass(self):

        self.prepare_discussion()

        self.session.student_turn(self.argument)

        self.session.agents_left = 0

        self.session.student_turn("")

        self.assertIsNone(
            self.session.pending_student_argument
        )

        self.assertEqual(
            len(self.session.student_contributions),
            1
        )

    # Test 8: Previous student contributions are remembered

    def test_student_memory(self):

        self.prepare_discussion()

        self.session.student_turn(self.argument)

        self.session.agents_left = 0

        second_argument = (
            "Educational institutions should update their curriculum."
        )

        self.session.student_turn(second_argument)

        system, user = _build_prompt(
            self.session,
            self.agent,
            "reply"
        )

        self.assertIn(self.argument, user)

        self.assertIn(second_argument, user)

        self.assertEqual(
            len(self.session.student_contributions),
            2
        )

    # Test 9: Conclusion prompt includes human contribution

    def test_conclusion_includes_student(self):

        self.prepare_discussion()

        self.session.student_turn(self.argument)

        system, user = _build_prompt(
            self.session,
            self.agent,
            "conclude"
        )

        self.assertIn(self.argument, user)

        self.assertIn(
            "human participant",
            system
        )

    # Test 10: Reject repeated arguments

    def test_repeated_response_rejected(self):

        response = (
            "AI improves productivity by automating repetitive tasks."
        )

        self.session._add(
            "rohan",
            "Rohan",
            response,
            "opening",
            "gemini: test-model"
        )

        issue = _response_quality_issue(
            self.session,
            self.agent,
            "reply",
            response
        )

        self.assertEqual(
            issue,
            "Repeated previous argument"
        )

    # Test 11: Reject generic agreement

    def test_generic_response_rejected(self):

        self.prepare_discussion()

        self.session.student_turn(self.argument)

        issue = _response_quality_issue(
            self.session,
            self.agent,
            "reply",
            "I completely agree with your point."
        )

        self.assertEqual(
            issue,
            "Generic response without reasoning"
        )

    # Test 12: Accept a fresh argument

    def test_fresh_response_accepted(self):

        self.prepare_discussion()

        self.session.student_turn(self.argument)

        issue = _response_quality_issue(
            self.session,
            self.agent,
            "reply",
            "Training can help employees move into emerging technical roles."
        )

        self.assertIsNone(issue)

    # Test 13: Direct question returns floor to student

    def test_direct_question_returns_floor(self):

        self.prepare_discussion()

        self.session.student_turn(self.argument)

        with patch(
            "gd.session.generate_turn",
            return_value=(
                "Student, how should companies train displaced workers?",
                "gemini: test-model"
            )
        ):

            self.session.step()

        self.assertTrue(
            self.session.waiting_for_student()
        )

        self.assertEqual(
            self.session.agents_left,
            0
        )

    # Test 14: Final-round question allows additional answer

    def test_final_question_allows_answer(self):

        self.prepare_discussion()

        self.session.round = self.session.rounds - 1

        self.session.student_turn(self.argument)

        with patch(
            "gd.session.generate_turn",
            return_value=(
                "Student, who should pay for employee training?",
                "gemini: test-model"
            )
        ):

            self.session.step()

        self.assertTrue(
            self.session.awaiting_final_answer
        )

        self.assertTrue(
            self.session.waiting_for_student()
        )

        self.session.student_turn(
            "Companies and governments should share the training costs."
        )

        self.assertFalse(
            self.session.awaiting_final_answer
        )

        self.assertEqual(
            self.session.phase,
            "conclusion"
        )

        self.assertEqual(
            self.session.round,
            self.session.rounds
        )

    # Test 15: Dynamic progress calculation

    def test_dynamic_progress(self):

        self.assertEqual(
            self.session.progress(),
            0
        )

        self.prepare_discussion()

        self.assertEqual(
            self.session.progress(),
            20
        )

        self.session.round = 1

        self.assertEqual(
            self.session.progress(),
            43
        )

        self.session.phase = "conclusion"

        self.assertEqual(
            self.session.progress(),
            90
        )

        self.session.phase = "done"

        self.assertEqual(
            self.session.progress(),
            100
        )

    # Test 16: Watch mode does not require human input

    def test_watch_mode_unaffected(self):

        session = GDSession(
            topic="Impact of AI on Employment",
            mode="watch",
            rounds=3
        )

        self.assertFalse(
            session.waiting_for_student()
        )

        self.assertEqual(
            session.student_contributions,
            []
        )

        self.assertIsNone(
            session.pending_student_argument
        )


if __name__ == "__main__":
    unittest.main()