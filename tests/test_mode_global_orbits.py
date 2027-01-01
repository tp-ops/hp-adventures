from pathlib import Path
from mpf.tests.MpfGameTestCase import MpfGameTestCase

# TODO: Comments?

class test_global_orbits(MpfGameTestCase):
    """Exercise global-orbit option startup, transitions, and remembered state.

    The class checks option-one/two/three startup, option-one transitions, stopping other modes, remembered state-machine state, and previous-mode variables."""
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

    def _restart_global(self):
        """Stop and restart the global mode without changing orbit state."""

        self.post_event("stop_mode_global")
        self.advance_time_and_run(1)
        self.post_event("start_mode_global")
        self.advance_time_and_run(1)

    def _assert_option(self, option):
        """Assert that one orbit option is active and the others are stopped."""
        option_names = {
            "option1": "field_orbits_option1",
            "option2": "field_orbits_option2",
            "option3": "field_orbits_option3",
        }
        self.assertEqual(option, self.machine.state_machines["sm_orbits_option"].state)
        for state_name, mode_name in option_names.items():
            if state_name == option:
                self.assertModeRunning(mode_name)
            else:
                self.assertModeNotRunning(mode_name)

    def test_start_mode_option1(self):
        """Verify that the default option-one mode starts on game startup."""
        self._start_game()

        self.assertModeRunning("global")
        self._assert_option("option1")
    
    def test_start_mode_option2(self):
        """Verify that option-two starts from remembered state on global restart."""
        self._start_game()
        self.post_event("ce_change_field_orbits_to_option2")
        self.advance_time_and_run(1)
        self._assert_option("option2")

        self._restart_global()

        self.assertModeRunning("global")
        self._assert_option("option2")
    
    def test_start_mode_option3(self):
        """Verify that option-three starts from remembered state on global restart."""
        self._start_game()
        self.post_event("ce_change_field_orbits_to_option3")
        self.advance_time_and_run(1)
        self._assert_option("option3")

        self._restart_global()

        self.assertModeRunning("global")
        self._assert_option("option3")

    def test_mode_transistions(self):
        """Verify option-one transitions to option-two and option-three."""
        self._start_game()
        self._assert_option("option1")

        self.post_event("ce_change_field_orbits_to_option2")
        self.advance_time_and_run(1)
        self._assert_option("option2")

        self.post_event("ce_change_field_orbits_to_option1")
        self.advance_time_and_run(1)
        self._assert_option("option1")

        self.post_event("ce_change_field_orbits_to_option3")
        self.advance_time_and_run(1)
        self._assert_option("option3")

    def test_stop_other_modes(self):
        """Verify that changing options stops every other orbit mode."""
        self._start_game()
        self._assert_option("option1")

        self.post_event("ce_change_field_orbits_to_option2")
        self.advance_time_and_run(1)
        self.assertModeNotRunning("field_orbits_option1")
        self.assertModeRunning("field_orbits_option2")
        self.assertModeNotRunning("field_orbits_option3")

        self.post_event("ce_change_field_orbits_to_option3")
        self.advance_time_and_run(1)
        self.assertModeNotRunning("field_orbits_option1")
        self.assertModeNotRunning("field_orbits_option2")
        self.assertModeRunning("field_orbits_option3")

        self.post_event("ce_change_field_orbits_to_option1")
        self.advance_time_and_run(1)
        self.assertModeRunning("field_orbits_option1")
        self.assertModeNotRunning("field_orbits_option2")
        self.assertModeNotRunning("field_orbits_option3")

    def test_state_machine_remember_state(self):
        """Verify that the state machine remembers option-two and option-three."""
        self._start_game()

        self.post_event("ce_change_field_orbits_to_option2")
        self.advance_time_and_run(1)
        self._restart_global()
        self.assertEqual("option2", self.machine.state_machines["sm_orbits_option"].state)
        self._assert_option("option2")

        self.post_event("ce_change_field_orbits_to_option3")
        self.advance_time_and_run(1)
        self._restart_global()
        self.assertEqual("option3", self.machine.state_machines["sm_orbits_option"].state)
        self._assert_option("option3")

    def test_var_prev_mode(self):
        """Verify that the previous option variable records option-one/two."""
        self._start_game()
        self.assertEqual(
            "option1",
            self.machine.game.player["var_prev_orbit_mode"],
        )

        self.post_event("ce_change_field_orbits_to_option2")
        self.advance_time_and_run(1)
        self.assertEqual(
            "option2",
            self.machine.game.player["var_prev_orbit_mode"],
        )

        self.post_event("ce_change_field_orbits_to_option3")
        self.advance_time_and_run(1)
        self.assertEqual(
            "option2",
            self.machine.game.player["var_prev_orbit_mode"],
        )

        self.post_event("ce_change_field_orbits_to_option1")
        self.advance_time_and_run(1)
        self.assertEqual(
            "option1",
            self.machine.game.player["var_prev_orbit_mode"],
        )