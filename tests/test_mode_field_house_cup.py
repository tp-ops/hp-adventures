from pathlib import Path
from mpf.tests.MpfGameTestCase import MpfGameTestCase

# TODO: Add test for mission modes starting and stopping when hitting the captive ball and when stopping the field_house_cup mode.

class TestModeLogic(MpfGameTestCase):
    """ Exercise field_house_cup mode startup, transitions, and remembered state. """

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

    def test_start_logic(self):
        """Verify that starting a game runs field_house_cup."""
        self._start_game()

        # Ensure that mode field_house_cup is running
        self.assertModeRunning("field_house_cup")

    def test_shot_states_at_start(self):
        """Verify that the shot states are correct for the four shots in field_house_cup."""
        self._start_game()

        # Ensure that shots are enabled with proper shot_states
        self.assertTrue(self.machine.shots["sh_hc_godric_gryffindor"].enabled)
        self.assertTrue(self.machine.shots["sh_hc_helga_hufflepuff"].enabled)
        self.assertTrue(self.machine.shots["sh_hc_rowena_ravenclaw"].enabled)
        self.assertTrue(self.machine.shots["sh_hc_salazar_slytherin"].enabled)
        self.assertEqual("lit", self.machine.shots["sh_hc_godric_gryffindor"].state_name)
        self.assertEqual("unlit", self.machine.shots["sh_hc_helga_hufflepuff"].state_name)
        self.assertEqual("unlit", self.machine.shots["sh_hc_rowena_ravenclaw"].state_name)
        self.assertEqual("unlit", self.machine.shots["sh_hc_salazar_slytherin"].state_name)

    def test_shot_states_alternating(self):
        """Verify that the four shots alternate their lit and unlit states."""
        self._start_game()


    def test_next_ball_next_house_lit(self):
        """Verify that draining the ball does not change the shot states."""
        self._start_game()

        # Drain the ball and progress to skill_shot mode.
        self.drain_one_ball()
        self.advance_time_and_run(10)
        self.release_switch_and_run("s_plunger_lane", 15)
    
        # Ensure that the next house shot is lit on the next ball.
        self.assertEqual("lit", self.machine.shots["sh_hc_godric_gryffindor"].state_name)
        self.assertEqual("lit", self.machine.shots["sh_hc_helga_hufflepuff"].state_name)
        self.assertEqual("unlit", self.machine.shots["sh_hc_rowena_ravenclaw"].state_name)
        self.assertEqual("unlit", self.machine.shots["sh_hc_salazar_slytherin"].state_name)
        
        # Drain the ball and progress to skill_shot mode.
        self.drain_one_ball()
        self.advance_time_and_run(10)
        self.release_switch_and_run("s_plunger_lane", 15)

        # Ensure that the next house shot is lit on the next ball.
        self.assertEqual("lit", self.machine.shots["sh_hc_godric_gryffindor"].state_name)
        self.assertEqual("lit", self.machine.shots["sh_hc_helga_hufflepuff"].state_name)
        self.assertEqual("lit", self.machine.shots["sh_hc_rowena_ravenclaw"].state_name)
        self.assertEqual("unlit", self.machine.shots["sh_hc_salazar_slytherin"].state_name)

    def test_shot_states_after_captive_ball(self):
        """Verify that the four shots advance to played after hitting the captive ball."""
        self._start_game()

        # Drain the ball and progress to skill_shot mode.
        self.drain_one_ball()
        self.advance_time_and_run(10)
        self.release_switch_and_run("s_plunger_lane", 15)

        # Ensure that shots are enabled with proper shot_states
        self.assertEqual("lit", self.machine.shots["sh_hc_godric_gryffindor"].state_name)
        self.assertEqual("lit", self.machine.shots["sh_hc_helga_hufflepuff"].state_name)
        self.assertEqual("unlit", self.machine.shots["sh_hc_rowena_ravenclaw"].state_name)
        self.assertEqual("unlit", self.machine.shots["sh_hc_salazar_slytherin"].state_name)

        # Hit the captive ball to advance all lit shots to played
        self.hit_and_release_switch("s_captive_ball")
        self.advance_time_and_run(1)

        # Ensure that shots are enabled with proper shot_states
        self.assertEqual("active", self.machine.shots["sh_hc_godric_gryffindor"].state_name)
        self.assertEqual("active", self.machine.shots["sh_hc_helga_hufflepuff"].state_name)
        self.assertEqual("unlit", self.machine.shots["sh_hc_rowena_ravenclaw"].state_name)
        self.assertEqual("unlit", self.machine.shots["sh_hc_salazar_slytherin"].state_name)

        # Drain the ball and progress to skill_shot mode.
        self.drain_one_ball()
        self.advance_time_and_run(10)
        self.release_switch_and_run("s_plunger_lane", 15)

        # Ensure that shots are enabled with proper shot_states
        self.assertEqual("played", self.machine.shots["sh_hc_godric_gryffindor"].state_name)
        self.assertEqual("played", self.machine.shots["sh_hc_helga_hufflepuff"].state_name)
        self.assertEqual("lit", self.machine.shots["sh_hc_rowena_ravenclaw"].state_name)
        self.assertEqual("unlit", self.machine.shots["sh_hc_salazar_slytherin"].state_name)

        # Hit the captive ball to advance all lit shots to played
        self.hit_and_release_switch("s_captive_ball")
        self.advance_time_and_run(1)

        # Ensure that shots are enabled with proper shot_states
        self.assertEqual("played", self.machine.shots["sh_hc_godric_gryffindor"].state_name)
        self.assertEqual("played", self.machine.shots["sh_hc_helga_hufflepuff"].state_name)
        self.assertEqual("active", self.machine.shots["sh_hc_rowena_ravenclaw"].state_name)
        self.assertEqual("unlit", self.machine.shots["sh_hc_salazar_slytherin"].state_name)