from pathlib import Path
from mpf.tests.MpfGameTestCase import MpfGameTestCase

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
        """Start a game and bring the first ball onto the playfield.

        The helper hits and releases the start button twice, advances one second after each press, releases the plunger lane and runs eleven seconds, asserts one ball is on the playfield, and advances fifteen seconds."""
        self.hit_and_release_switch("s_start_button")
        self.advance_time_and_run(1)
        self.hit_and_release_switch("s_start_button")
        self.advance_time_and_run(1)
        self.release_switch_and_run("s_plunger_lane", 11)
        self.assertBallsOnPlayfield(1, playfield='playfield')
        self.advance_time_and_run(15)

    def test_mode_start(self):
        """Verify that starting a game runs field_diagon_alley.

        The test starts the game, advances through the initial modes, and asserts that field_diagon_alley is running."""
        # Starting a game
        self._start_game()

        # Ensure that mode field_diagon_alley is running
        self.assertModeRunning("field_diagon_alley")

    def test_lit_light(self):
        """Verify that stopping a started game returns the machine to attract.

        The test starts with attract running and game stopped, starts a game and verifies game plus env_house_theme_selection run, stops the game, and verifies attract runs again while game, theme selection, and base are stopped."""
        self.assertModeRunning("attract")
        self.assertModeNotRunning("game")
        self.assertGameIsNotRunning()
        

        self.start_game()
        self.advance_time_and_run(1)

        self.assertModeNotRunning("attract")
        self.assertModeRunning("game") 
        self.assertModeRunning("env_house_theme_selection")
        self.assertModeNotRunning("base")
        self.assertGameIsRunning()

        self.stop_game()
        self.advance_time_and_run(1)

        self.assertModeRunning("attract")
        self.assertModeNotRunning("game")
        self.assertModeNotRunning("env_house_theme_selection")
        self.assertModeNotRunning("base")
        self.assertGameIsNotRunning()

    def test_complete_shot(self):
        """Run the inherited options scenario for the complete-shot case.

        The test delegates to get_options(), which executes the inherited complete-shot option scenario."""
        self.get_options()

    def test_relit_light(self):
        """Run the inherited options scenario for the relit-light case.

        The test delegates to get_options(), which executes the inherited relit-light option scenario."""
        self.get_options()

    def test_full_one_ball(self):
        """Verify the two-shot light progression for one ball.

        The test starts the game, checks that field_diagon_alley runs and both shots are enabled with light unlit and diagonal alley lit, then makes the target and VUK shots to verify each light state changes or remains unchanged according to the shot sequence."""
        # Starting a game
        self._start_game()

        # Ensure that mode field_diagon_alley is running
        self.assertModeRunning("field_diagon_alley")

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