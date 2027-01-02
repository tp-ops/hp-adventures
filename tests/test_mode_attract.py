from pathlib import Path
from mpf.tests.MpfGameTestCase import MpfGameTestCase

# TODO: Add _start_game() method to start a game and bring the first ball onto the playfield
# TODO: Split this test into multiple tests for each attract-mode scenario and add tests for the following scenarios:
# - Start a game and verify attract stops and game starts
# - Stop a game and verify attract starts and game stops

class test_mode_attract(MpfGameTestCase):
    """Cover the attract-mode scenario.

    The test starts with attract running and game stopped, enters game and the house-theme selection mode, starts a ball through the plunger, then stops the game and verifies attract returns."""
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

    def test_mode_attract(self):
        """Verify attract mode returns after a started game is stopped.

        The test begins with attract running and game stopped, calls start_game to enter game and env_house_theme_selection, starts a ball through the plunger, stops the game, and verifies attract returns while game, theme selection, and base modes are stopped."""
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

        # Start
        self.hit_and_release_switch("s_start_button")
        self.advance_time_and_run(1)
        self.release_switch_and_run("s_plunger_lane", 11)
        self.assertBallsOnPlayfield(1, playfield='playfield')
        self.advance_time_and_run(15)

        self.stop_game()
        self.advance_time_and_run(1)

        self.assertModeRunning("attract")
        self.assertModeNotRunning("game")
        self.assertModeNotRunning("env_house_theme_selection")
        self.assertModeNotRunning("base")
        self.assertGameIsNotRunning()
