from pathlib import Path
from mpf.tests.MpfGameTestCase import MpfGameTestCase

# TODO: Comments?

class test_house_theme_selection(MpfGameTestCase):
    """Exercise house-theme selection and player-variable scenarios.

    The class checks carousel player variables and the Gryffindor, Hufflepuff, Ravenclaw, and Slytherin selection paths."""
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

    def test_carousel_player_vars(self):
        """Verify carousel player vars. Ensure that Attract mode is running and game mode not Hit 'Start' button to start a game Ensure that Mode env_house_theme_selection is running Loop through themes with flipper buttons Should start with gryffindor Go right to hufflepuff Go right to ravenclaw Go right to slthiryn Go right to get back at gryffindor Go left to slthiryn Go left to ravenclaw Go left to hufflepuff Go left to get back at gryffindor Go 2x right to select ravenclaw theme Hit 'Start' button to select ravenclaw End game"""
        # Ensure that Attract mode is running and game mode not
        self.assertModeRunning("attract")
        self.assertModeNotRunning("game")
        self.assertGameIsNotRunning()
        
        # Hit 'Start' button to start a game
        self.hit_and_release_switch("s_start_button")
        self.advance_time_and_run(1)
        self.assertEqual(1, self.machine.game.num_players)
        self.assertPlayerCount(1)
        self.advance_time_and_run(1)

        # Ensure that Mode env_house_theme_selection is running
        self.assertModeNotRunning("attract")
        self.assertModeRunning("game") 
        self.assertGameIsRunning()
        self.assertModeRunning("env_house_theme_selection")
        self.assertModeNotRunning("base")

        # Loop through themes with flipper buttons
        # Should start with gryffindor
        self.assertPlayerVarEqual("gryffindor","house_theme_name")
        self.assertPlayerVarEqual("Gryffindor","house_theme_title")
        self.assertPlayerVarEqual("logo_gryffindor","house_theme_logo")
        self.assertPlayerVarEqual("gryffindor_led","house_theme_led")
        
        # Go right to hufflepuff
        self.hit_and_release_switch("s_fl_right_a")
        self.advance_time_and_run(1)
        self.assertPlayerVarEqual("hufflepuff","house_theme_name")
        self.assertPlayerVarEqual("Hufflepuff","house_theme_title")
        self.assertPlayerVarEqual("logo_hufflepuff","house_theme_logo")
        self.assertPlayerVarEqual("hufflepuff_led","house_theme_led")

        # Go right to ravenclaw
        self.hit_and_release_switch("s_fl_right_a")
        self.advance_time_and_run(1)
        self.assertPlayerVarEqual("ravenclaw","house_theme_name")
        self.assertPlayerVarEqual("Ravenclaw","house_theme_title")
        self.assertPlayerVarEqual("logo_ravenclaw","house_theme_logo")
        self.assertPlayerVarEqual("ravenclaw_led","house_theme_led")
        
        # Go right to slthiryn
        self.hit_and_release_switch("s_fl_right_a")
        self.advance_time_and_run(1)
        self.assertPlayerVarEqual("slytherin","house_theme_name")
        self.assertPlayerVarEqual("Slytherin","house_theme_title")
        self.assertPlayerVarEqual("logo_slytherin","house_theme_logo")
        self.assertPlayerVarEqual("slytherin_led","house_theme_led")

        # Go right to get back at gryffindor
        self.hit_and_release_switch("s_fl_right_a")
        self.advance_time_and_run(1)
        self.assertPlayerVarEqual("gryffindor","house_theme_name")
        self.assertPlayerVarEqual("Gryffindor","house_theme_title")
        self.assertPlayerVarEqual("logo_gryffindor","house_theme_logo")
        self.assertPlayerVarEqual("gryffindor_led","house_theme_led")

        # Go left to slthiryn
        self.hit_and_release_switch("s_fl_left_a")
        self.advance_time_and_run(1)
        self.assertPlayerVarEqual("slytherin","house_theme_name")
        self.assertPlayerVarEqual("Slytherin","house_theme_title")
        self.assertPlayerVarEqual("logo_slytherin","house_theme_logo")
        self.assertPlayerVarEqual("slytherin_led","house_theme_led")

        # Go left to ravenclaw
        self.hit_and_release_switch("s_fl_left_a")
        self.advance_time_and_run(1)
        self.assertPlayerVarEqual("ravenclaw","house_theme_name")
        self.assertPlayerVarEqual("Ravenclaw","house_theme_title")
        self.assertPlayerVarEqual("logo_ravenclaw","house_theme_logo")
        self.assertPlayerVarEqual("ravenclaw_led","house_theme_led")

        # Go left to hufflepuff
        self.hit_and_release_switch("s_fl_left_a")
        self.advance_time_and_run(1)
        self.assertPlayerVarEqual("hufflepuff","house_theme_name")
        self.assertPlayerVarEqual("Hufflepuff","house_theme_title")
        self.assertPlayerVarEqual("logo_hufflepuff","house_theme_logo")
        self.assertPlayerVarEqual("hufflepuff_led","house_theme_led")

        # Go left to get back at gryffindor
        self.hit_and_release_switch("s_fl_left_a")
        self.advance_time_and_run(1)
        self.assertPlayerVarEqual("gryffindor","house_theme_name")
        self.assertPlayerVarEqual("Gryffindor","house_theme_title")
        self.assertPlayerVarEqual("logo_gryffindor","house_theme_logo")
        self.assertPlayerVarEqual("gryffindor_led","house_theme_led")

        # Go 2x right to select ravenclaw theme
        self.hit_and_release_switch("s_fl_right_a")
        self.hit_and_release_switch("s_fl_right_a")
        self.advance_time_and_run(1)

        # Hit 'Start' button to select ravenclaw
        self.hit_and_release_switch("s_start_button")
        self.advance_time_and_run(1)
        self.assertModeNotRunning("env_house_theme_selection")
        self.assertModeRunning("base")
        self.assertPlayerVarEqual("ravenclaw","house_theme_name")
        self.assertPlayerVarEqual("Ravenclaw","house_theme_title")
        self.assertPlayerVarEqual("logo_ravenclaw","house_theme_logo")
        self.assertPlayerVarEqual("ravenclaw_led","house_theme_led")

        # End game
        self.stop_game()
        self.assertModeRunning("attract")
        self.assertModeNotRunning("game")
        self.assertGameIsNotRunning()

    def test_second_player_select(self):
        """Verify second player select. Ensure that Attract mode is running and game mode not Hit 'Start' button to start a game Ensure that Mode env_house_theme_selection is running Loop through themes with flipper buttons Should start with gryffindor Go right to hufflepuff Go right to ravenclaw Go right to slthiryn Go right to get back at gryffindor Go left to slthiryn Go left to ravenclaw Go left to hufflepuff Go left to get back at gryffindor Hit 'Start' button to select gryffindor End game"""

        # Hit 'Start' button to start a game
        self.hit_and_release_switch("s_start_button")
        self.advance_time_and_run(1)
        self.assertEqual(1, self.machine.game.num_players)
        self.assertPlayerCount(1)
        self.advance_time_and_run(1)

        # Player 1 - Ball 1
        self.assertPlayerNumber(1)
        self.assertBallNumber(1)    

        # Ensure that Mode env_house_theme_selection is running
        self.assertModeNotRunning("attract")
        self.assertModeRunning("game") 
        self.assertGameIsRunning()
        self.assertModeRunning("env_house_theme_selection")
        self.assertModeNotRunning("base")

        # Go right to hufflepuff
        self.hit_and_release_switch("s_fl_right_a")
        self.advance_time_and_run(1)
        self.assertPlayerVarEqual("hufflepuff","house_theme_name")
        self.assertPlayerVarEqual("Hufflepuff","house_theme_title")
        self.assertPlayerVarEqual("logo_hufflepuff","house_theme_logo")
        self.assertPlayerVarEqual("hufflepuff_led","house_theme_led")

        # Hit 'Start' button to select Hufflepuff
        self.hit_and_release_switch("s_start_button")
        self.advance_time_and_run(1)
        self.assertModeNotRunning("env_house_theme_selection")
        self.assertModeRunning("base")

        # Check that the player variables are set to Hufflepuff
        self.assertPlayerVarEqual("hufflepuff","house_theme_name")
        self.assertPlayerVarEqual("Hufflepuff","house_theme_title")
        self.assertPlayerVarEqual("logo_hufflepuff","house_theme_logo")
        self.assertPlayerVarEqual("hufflepuff_led","house_theme_led")

        # Progress through skill_shot mode
        self.release_switch_and_run("s_plunger_lane", 15)

        # Hit 'Start' button to add a second player
        self.hit_and_release_switch("s_start_button")
        self.advance_time_and_run(1)
        self.assertEqual(2, self.machine.game.num_players)
        self.assertPlayerCount(2)
        self.advance_time_and_run(1)

        # Drain the ball to end first player's turn, second player's turn starts. Release a new ball from plunger lane to progress to the skill_shot mode.
        self.drain_one_ball()
        self.advance_time_and_run(1)
        self.release_switch_and_run("s_plunger_lane", 15)

        # Player 2 - Ball 1
        self.assertPlayerNumber(2)
        self.assertBallNumber(1)   

        # Ensure that Mode env_house_theme_selection is running
        self.assertModeNotRunning("attract")
        self.assertModeRunning("game") 
        self.assertGameIsRunning()
        self.assertModeRunning("env_house_theme_selection")
        self.assertModeNotRunning("base")

        # Go left to Slytherin
        self.hit_and_release_switch("s_fl_left_a")
        self.advance_time_and_run(1)
        self.assertPlayerVarEqual("slytherin","house_theme_name")
        self.assertPlayerVarEqual("Slytherin","house_theme_title")
        self.assertPlayerVarEqual("logo_slytherin","house_theme_logo")
        self.assertPlayerVarEqual("slytherin_led","house_theme_led")

        # Hit 'Start' button to select Slytherin
        self.hit_and_release_switch("s_start_button")
        self.advance_time_and_run(1)
        self.assertModeNotRunning("env_house_theme_selection")
        self.assertModeRunning("base")

        # Check that the player variables are set to Slytherin
        self.assertPlayerVarEqual("slytherin","house_theme_name")
        self.assertPlayerVarEqual("Slytherin","house_theme_title")
        self.assertPlayerVarEqual("logo_slytherin","house_theme_logo")
        self.assertPlayerVarEqual("slytherin_led","house_theme_led")

    def test_select_gryffindor(self):
        """Verify select gryffindor. run the inherited options scenario."""

        # Hit 'Start' button to start a game
        self.hit_and_release_switch("s_start_button")
        self.advance_time_and_run(1)
        self.assertEqual(1, self.machine.game.num_players)
        self.assertPlayerCount(1)
        self.advance_time_and_run(1)

        # Player 1 - Ball 1
        self.assertPlayerNumber(1)
        self.assertBallNumber(1)    

        # Ensure that Mode env_house_theme_selection is running
        self.assertModeNotRunning("attract")
        self.assertModeRunning("game") 
        self.assertGameIsRunning()
        self.assertModeRunning("env_house_theme_selection")
        self.assertModeNotRunning("base")

        # Slide Gryffindor
        self.assertPlayerVarEqual("gryffindor","house_theme_name")
        self.assertPlayerVarEqual("Gryffindor","house_theme_title")
        self.assertPlayerVarEqual("logo_gryffindor","house_theme_logo")
        self.assertPlayerVarEqual("gryffindor_led","house_theme_led")

        # Hit 'Start' button to select Gryffindor
        self.hit_and_release_switch("s_start_button")
        self.advance_time_and_run(1)
        self.assertModeNotRunning("env_house_theme_selection")
        self.assertModeRunning("base")

        # Check that the player variables are set to Gryffindor
        self.assertPlayerVarEqual("gryffindor","house_theme_name")
        self.assertPlayerVarEqual("Gryffindor","house_theme_title")
        self.assertPlayerVarEqual("logo_gryffindor","house_theme_logo")
        self.assertPlayerVarEqual("gryffindor_led","house_theme_led")

    def test_select_hufflepuff(self):
        """Verify select hufflepuff. run the inherited options scenario."""

        # Hit 'Start' button to start a game
        self.hit_and_release_switch("s_start_button")
        self.advance_time_and_run(1)
        self.assertEqual(1, self.machine.game.num_players)
        self.assertPlayerCount(1)
        self.advance_time_and_run(1)

        # Player 1 - Ball 1
        self.assertPlayerNumber(1)
        self.assertBallNumber(1)    

        # Ensure that Mode env_house_theme_selection is running
        self.assertModeNotRunning("attract")
        self.assertModeRunning("game") 
        self.assertGameIsRunning()
        self.assertModeRunning("env_house_theme_selection")
        self.assertModeNotRunning("base")

        # Slide Hufflepuff
        self.hit_and_release_switch("s_fl_right_a")
        self.advance_time_and_run(1)
        self.assertPlayerVarEqual("hufflepuff","house_theme_name")
        self.assertPlayerVarEqual("Hufflepuff","house_theme_title")
        self.assertPlayerVarEqual("logo_hufflepuff","house_theme_logo")
        self.assertPlayerVarEqual("hufflepuff_led","house_theme_led")

        # Hit 'Start' button to select Hufflepuff
        self.hit_and_release_switch("s_start_button")
        self.advance_time_and_run(1)
        self.assertModeNotRunning("env_house_theme_selection")
        self.assertModeRunning("base")

        # Check that the player variables are set to Hufflepuff
        self.assertPlayerVarEqual("hufflepuff","house_theme_name")
        self.assertPlayerVarEqual("Hufflepuff","house_theme_title")
        self.assertPlayerVarEqual("logo_hufflepuff","house_theme_logo")
        self.assertPlayerVarEqual("hufflepuff_led","house_theme_led")

    def test_select_ravenclaw(self):
        """Verify select ravenclaw. run the inherited options scenario."""

        # Hit 'Start' button to start a game
        self.hit_and_release_switch("s_start_button")
        self.advance_time_and_run(1)
        self.assertEqual(1, self.machine.game.num_players)
        self.assertPlayerCount(1)
        self.advance_time_and_run(1)

        # Player 1 - Ball 1
        self.assertPlayerNumber(1)
        self.assertBallNumber(1)    

        # Ensure that Mode env_house_theme_selection is running
        self.assertModeNotRunning("attract")
        self.assertModeRunning("game") 
        self.assertGameIsRunning()
        self.assertModeRunning("env_house_theme_selection")
        self.assertModeNotRunning("base")

        # Go right to Hufflepuff
        self.hit_and_release_switch("s_fl_right_a")
        self.advance_time_and_run(1)
        # Go right to Ravenclaw
        self.hit_and_release_switch("s_fl_right_a")
        self.advance_time_and_run(1)
        self.assertPlayerVarEqual("ravenclaw","house_theme_name")
        self.assertPlayerVarEqual("Ravenclaw","house_theme_title")
        self.assertPlayerVarEqual("logo_ravenclaw","house_theme_logo")
        self.assertPlayerVarEqual("ravenclaw_led","house_theme_led")

        # Hit 'Start' button to select Ravenclaw
        self.hit_and_release_switch("s_start_button")
        self.advance_time_and_run(1)
        self.assertModeNotRunning("env_house_theme_selection")
        self.assertModeRunning("base")

        # Check that the player variables are set to Ravenclaw
        self.assertPlayerVarEqual("ravenclaw","house_theme_name")
        self.assertPlayerVarEqual("Ravenclaw","house_theme_title")
        self.assertPlayerVarEqual("logo_ravenclaw","house_theme_logo")
        self.assertPlayerVarEqual("ravenclaw_led","house_theme_led")

    def test_select_slytherin(self):
        """Verify select slytherin. run the inherited options scenario."""

        # Hit 'Start' button to start a game
        self.hit_and_release_switch("s_start_button")
        self.advance_time_and_run(1)
        self.assertEqual(1, self.machine.game.num_players)
        self.assertPlayerCount(1)
        self.advance_time_and_run(1)

        # Player 1 - Ball 1
        self.assertPlayerNumber(1)
        self.assertBallNumber(1)    

        # Ensure that Mode env_house_theme_selection is running
        self.assertModeNotRunning("attract")
        self.assertModeRunning("game") 
        self.assertGameIsRunning()
        self.assertModeRunning("env_house_theme_selection")
        self.assertModeNotRunning("base")

        # Go right to Hufflepuff
        self.hit_and_release_switch("s_fl_right_a")
        self.advance_time_and_run(1)
        # Go right to Ravenclaw
        self.hit_and_release_switch("s_fl_right_a")
        self.advance_time_and_run(1)
        # Go right to Slytherin
        self.hit_and_release_switch("s_fl_right_a")
        self.advance_time_and_run(1)
        self.assertPlayerVarEqual("slytherin","house_theme_name")
        self.assertPlayerVarEqual("Slytherin","house_theme_title")
        self.assertPlayerVarEqual("logo_slytherin","house_theme_logo")
        self.assertPlayerVarEqual("slytherin_led","house_theme_led")

        # Hit 'Start' button to select Slytherin
        self.hit_and_release_switch("s_start_button")
        self.advance_time_and_run(1)
        self.assertModeNotRunning("env_house_theme_selection")
        self.assertModeRunning("base")

        # Check that the player variables are set to Slytherin
        self.assertPlayerVarEqual("slytherin","house_theme_name")
        self.assertPlayerVarEqual("Slytherin","house_theme_title")
        self.assertPlayerVarEqual("logo_slytherin","house_theme_logo")
        self.assertPlayerVarEqual("slytherin_led","house_theme_led")