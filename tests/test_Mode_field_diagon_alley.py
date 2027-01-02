from pathlib import Path
from mpf.tests.MpfGameTestCase import MpfGameTestCase

# TODO: Add tests for the following scenarios:
# - Ball drain during mode
# TODO: Remove test_full_one_ball() and split into multiple tests for each shot state transition and add tests for the following scenarios:
# * test_shot_states_at_start()
# * test_shot_states_alternating()

class test_mode_logic(MpfGameTestCase):
    """Exercise the field Diagon Alley mode scenarios.

    The class covers startup, the attract-to-game transition, inherited option scenarios, and the two-shot light progression for one ball."""
    def get_config_file(self):
        """Return the MPF configuration file used by this test class.

        The returned path selects the YAML machine configuration that MPF loads for the scenarios in this class."""
        return 'config.yaml'

    def get_machine_path(self):
        """Return the project path used to load the MPF machine.

        The path points to the project root so the test harness can find the machine configuration and its supporting files."""
        return str(Path(__file__).resolve().parents[1])

    def get_platform(self):
        """Return the virtual platform used by the tests.

        The virtual platform lets the tests post switch and event input without requiring physical pinball hardware."""
        return 'smart_virtual'
    
    def _start_game(self):
        """Start a game and bring the first ball onto the playfield."""

        # Start game and select a house_theme
        for i in range(2):
            self.hit_and_release_switch("s_start_button")
            self.advance_time_and_run(1)

        # Progress through skill_shot mode
        self.release_switch_and_run("s_plunger_lane", 15)

    def test_mode_start(self):
        """Verify that starting a game runs field_diagon_alley."""
        
        self._start_game()

        # Ensure that mode field_diagon_alley is running
        self.assertModeRunning("field_diagon_alley")

    def test_shot_states_at_start(self):
        """Verify that the shot states are correct for the two shots in field_diagon_alley."""
        
        self._start_game()

        # Ensure that shots are enabled with proper shot_states
        self.assertTrue(self.machine.shots["sh_light_diagon_alley"].enabled)
        self.assertTrue(self.machine.shots["sh_diagon_alley"].enabled)
        self.assertEqual("unlit", self.machine.shots["sh_light_diagon_alley"].state_name)
        self.assertEqual("lit", self.machine.shots["sh_diagon_alley"].state_name)

    def test_shot_states_alternating(self):
        """Verify that the two shots alternate their lit and unlit states."""

        self._start_game()

        # Mock the events for the two shots to verify that they are called when the shots are made.
        self.mock_event("sh_diagon_alley_lit_hit")
        self.mock_event("sh_light_diagon_alley_lit_hit")
        self.mock_event("sh_light_diagon_alley_unlit_hit")

        # Hitting sh_diagon_alley changes it to "unlit" and lights sh_light_diagon_alley.
        # Start the sequence shot with the spinner switch.
        self.hit_and_release_switch("s_spinner_diagon_alley")
        self.advance_time_and_run(1)

        # Complete the sequence with the VUK switch within the sequence timeout.
        self.hit_and_release_switch("s_vuk_diagon_alley")
        self.advance_time_and_run(1)

        # Assert that the event for sh_diagon_alley_lit_hit was called and that the shot states are updated correctly.
        self.assertEventCalled("sh_diagon_alley_lit_hit")
        self.assertEqual("lit", self.machine.shots["sh_light_diagon_alley"].state_name)
        self.assertEqual("unlit", self.machine.shots["sh_diagon_alley"].state_name)

        # Hitting sh_light_diagon_alley changes it to "unlit" and lights sh_diagon_alley.
        self.hit_and_release_switch("s_tar_light_diagon_alley")
        self.advance_time_and_run(1)

        # Assert that the event for sh_light_diagon_alley_lit_hit was called and that the shot states are updated correctly.
        self.assertEventCalled("sh_light_diagon_alley_lit_hit")
        self.assertEqual("unlit", self.machine.shots["sh_light_diagon_alley"].state_name)
        self.assertEqual("lit", self.machine.shots["sh_diagon_alley"].state_name)

        # Repeating the hit while sh_light_diagon_alley is "unlit" leaves both states unchanged.
        # Hit the same target switch again to exercise the unlit profile.
        self.hit_and_release_switch("s_tar_light_diagon_alley")
        self.advance_time_and_run(1)

        # Assert that the event for sh_light_diagon_alley_unlit_hit was called and that the shot states remain unchanged.
        self.assertEventCalled("sh_light_diagon_alley_unlit_hit")
        self.assertEqual("unlit", self.machine.shots["sh_light_diagon_alley"].state_name)
        self.assertEqual("lit", self.machine.shots["sh_diagon_alley"].state_name)

        # Reset the mock events to clear the call history.
        self.reset_mock_events()

    def test_ball_drain(self):
    
            self._start_game()

    def test_full_one_ball(self):

        self._start_game()

        # Ensure that shots are enabled with proper shot_states
        self.assertTrue(self.machine.shots["sh_light_diagon_alley"].enabled)
        self.assertTrue(self.machine.shots["sh_diagon_alley"].enabled)
        self.assertEqual("unlit", self.machine.shots["sh_light_diagon_alley"].state_name)
        self.assertEqual("lit", self.machine.shots["sh_diagon_alley"].state_name)

        # When shot sh_light_diagon_alley is made ensure that it stays "unlit" and that sh_diagon_alley stays "lit"
        self.mock_event("sh_light_diagon_alley_unlit_hit")
        self.hit_and_release_switch("s_tar_light_diagon_alley")
        self.advance_time_and_run(1)
        self.assertEventCalled("sh_light_diagon_alley_unlit_hit")
        self.assertEqual("unlit", self.machine.shots["sh_light_diagon_alley"].state_name)
        self.assertEqual("lit", self.machine.shots["sh_diagon_alley"].state_name)
        self.reset_mock_events()

        # When shot sh_diagon_alley is made ensure that it state change to "unlit" and that sh_light_diagon_alley state is advance to "lit"
        self.mock_event("sh_diagon_alley_lit_hit")
        self.hit_and_release_switch("s_spinner_diagon_alley")
        self.advance_time_and_run(1)
        self.hit_and_release_switch("s_vuk_diagon_alley")
        self.advance_time_and_run(1)
        self.assertEventCalled("sh_diagon_alley_lit_hit")
        self.assertEqual("lit", self.machine.shots["sh_light_diagon_alley"].state_name)
        self.assertEqual("unlit", self.machine.shots["sh_diagon_alley"].state_name)
        self.reset_mock_events()

        # When shot sh_diagon_alley is made ensure that it stays "unlit" and that sh_light_diagon_alley stays "lit"
        self.mock_event("sh_diagon_alley_unlit_hit")
        self.hit_and_release_switch("s_spinner_diagon_alley")
        self.advance_time_and_run(1)
        self.hit_and_release_switch("s_vuk_diagon_alley")
        self.advance_time_and_run(1)
        self.assertEventCalled("sh_diagon_alley_unlit_hit")
        self.assertEqual("lit", self.machine.shots["sh_light_diagon_alley"].state_name)
        self.assertEqual("unlit", self.machine.shots["sh_diagon_alley"].state_name)
        self.reset_mock_events()

        # When shot sh_light_diagon_alley is made ensure that it state changes to "unlit" and that sh_diagon_alley state is advance to "lit"
        self.mock_event("sh_light_diagon_alley_lit_hit")
        self.hit_and_release_switch("s_tar_light_diagon_alley")
        self.advance_time_and_run(1)
        self.assertEventCalled("sh_light_diagon_alley_lit_hit")
        self.assertEqual("unlit", self.machine.shots["sh_light_diagon_alley"].state_name)
        self.assertEqual("lit", self.machine.shots["sh_diagon_alley"].state_name)
        self.reset_mock_events()