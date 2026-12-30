from pathlib import Path
from mpf.tests.MpfGameTestCase import MpfGameTestCase

class test_player_system(MpfGameTestCase):
    """Exercise single-player and multi-player game behavior.

    The class checks one-player, general multi-player, two-player, three-player, and four-player game setup and progression."""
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

    def test_single_player_game(self):
        """Verify single player game. Ensure that Attract mode is running and game mode not Hit 'Start' button to start a game Ensure that Mode env_house_theme_selection is running Hit 'Start' button to select a theme Three ball loop"""
        self.get_options()
        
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

        # Hit 'Start' button to select a theme
        self.hit_and_release_switch("s_start_button")
        self.advance_time_and_run(1)
        self.assertModeNotRunning("env_house_theme_selection")
        self.assertModeRunning("base")

        # Three ball loop
        for i in range(3):
            self.assertBallNumber(i+1)
            self.release_switch_and_run("s_plunger_lane", 11)
            self.assertBallsOnPlayfield(1, playfield='playfield')
            self.drain_one_ball()
            self.advance_time_and_run(10)

        self.assertModeRunning("attract")
        self.assertModeNotRunning("game")
        self.assertGameIsNotRunning()

    def test_multi_player_game(self):
        """Verify multi player game. Ensure that Attract mode is running and game mode not Hit 'Start' button to start a game Ensure that Mode env_house_theme_selection is running Hit 'Start' button to select a theme Hit 'Start' button to add another player Player 1 - Ball 1 Player 2 - Ball 1 Ensure that Mode env_house_theme_selection is running Hit 'Start' button to select a theme Still two player game? Still Player 2 - Ball 1? Can still add players? Hit 'Start' button twice to add another two players Still Player 2 - Ball 1 Player 3 - Ball 1 Ensure that Mode env_house_theme_selection is running Hit 'Start' button to select a theme Still Player 3 - Ball 1? Player 4 - Ball 1 Ensure that Mode env_house_theme_selection is running Hit 'Start' button to select a theme Still Player 4 - Ball 1? Loop balls per player"""
        self.get_options()
        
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

        # Hit 'Start' button to select a theme
        self.hit_and_release_switch("s_start_button")
        self.advance_time_and_run(1)
        self.assertModeNotRunning("env_house_theme_selection")
        self.assertModeRunning("base")

        # Hit 'Start' button to add another player
        self.hit_and_release_switch("s_start_button")
        self.advance_time_and_run(1)
        self.assertEqual(2, self.machine.game.num_players)
        self.assertPlayerCount(2)
        self.advance_time_and_run(1)

        # Player 1 - Ball 1      
        self.assertPlayerNumber(1)
        self.assertBallNumber(1)
        self.release_switch_and_run("s_plunger_lane", 11)
        self.assertBallsOnPlayfield(1, playfield='playfield')
        self.drain_one_ball()
        self.advance_time_and_run(10)

        # Player 2 - Ball 1
        self.assertPlayerNumber(2)
        self.assertBallNumber(1)

        # Ensure that Mode env_house_theme_selection is running
        self.assertModeNotRunning("attract")
        self.assertModeRunning("game") 
        self.assertGameIsRunning()
        self.assertModeRunning("env_house_theme_selection")
        self.assertModeNotRunning("base")

        # Hit 'Start' button to select a theme
        self.hit_and_release_switch("s_start_button")
        self.advance_time_and_run(1)
        self.assertModeNotRunning("env_house_theme_selection")
        self.assertModeRunning("base")

        # Still two player game?
        self.assertPlayerCount(2)

        # Still Player 2 - Ball 1?
        self.assertPlayerNumber(2)
        self.assertBallNumber(1)

        # Can still add players?
        # Hit 'Start' button twice to add another two players
        self.hit_and_release_switch("s_start_button")
        self.advance_time_and_run(1)
        self.assertEqual(3, self.machine.game.num_players)
        self.assertPlayerCount(3)
        self.hit_and_release_switch("s_start_button")
        self.advance_time_and_run(1)
        self.assertEqual(4, self.machine.game.num_players)
        self.assertPlayerCount(4)
        self.advance_time_and_run(1)

        # Still Player 2 - Ball 1
        self.assertPlayerNumber(2)
        self.assertBallNumber(1)
        self.release_switch_and_run("s_plunger_lane", 11)
        self.assertBallsOnPlayfield(1, playfield='playfield')
        self.drain_one_ball()
        self.advance_time_and_run(10)

         # Player 3 - Ball 1
        self.assertPlayerNumber(3)
        self.assertBallNumber(1)

        # Ensure that Mode env_house_theme_selection is running
        self.assertModeNotRunning("attract")
        self.assertModeRunning("game") 
        self.assertGameIsRunning()
        self.assertModeRunning("env_house_theme_selection")
        self.assertModeNotRunning("base")

        # Hit 'Start' button to select a theme
        self.hit_and_release_switch("s_start_button")
        self.advance_time_and_run(1)
        self.assertModeNotRunning("env_house_theme_selection")
        self.assertModeRunning("base")

        # Still Player 3 - Ball 1?
        self.assertPlayerNumber(3)
        self.assertBallNumber(1)   
        self.release_switch_and_run("s_plunger_lane", 11)
        self.assertBallsOnPlayfield(1, playfield='playfield')
        self.drain_one_ball()
        self.advance_time_and_run(10)

         # Player 4 - Ball 1
        self.assertPlayerNumber(4)
        self.assertBallNumber(1)

        # Ensure that Mode env_house_theme_selection is running
        self.assertModeNotRunning("attract")
        self.assertModeRunning("game") 
        self.assertGameIsRunning()
        self.assertModeRunning("env_house_theme_selection")
        self.assertModeNotRunning("base")

        # Hit 'Start' button to select a theme
        self.hit_and_release_switch("s_start_button")
        self.advance_time_and_run(1)
        self.assertModeNotRunning("env_house_theme_selection")
        self.assertModeRunning("base")

        # Still Player 4 - Ball 1?
        self.assertPlayerNumber(4)
        self.assertBallNumber(1)    
        self.release_switch_and_run("s_plunger_lane", 11)
        self.assertBallsOnPlayfield(1, playfield='playfield')
        self.drain_one_ball()
        self.advance_time_and_run(10)

        # Loop balls per player
        for b in range(2):
            self.assertBallNumber(b+2)
            for p in range(4):
                self.assertPlayerNumber(p+1)
                self.release_switch_and_run("s_plunger_lane", 11)
                self.assertBallsOnPlayfield(1, playfield='playfield')
                self.drain_one_ball()
                self.advance_time_and_run(10)

        self.assertModeRunning("attract")
        self.assertModeNotRunning("game")
        self.assertGameIsNotRunning()

    def test_two_player_game(self):
        """Verify two player game. run the inherited options scenario."""
        self.get_options()

    def test_three_player_game(self):
        """Verify three player game. run the inherited options scenario."""
        self.get_options()

    def test_four_player_game(self):
        """Verify four player game. run the inherited options scenario."""
        self.get_options()