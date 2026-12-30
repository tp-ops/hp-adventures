from pathlib import Path
from mpf.tests.MpfGameTestCase import MpfGameTestCase

class test_mode_logic(MpfGameTestCase):
    """Exercise field-orbits option-two sequences and lane behavior.

    The class checks option-two startup, long left sequences, short right/center sequences, timeout handling, lane disabling, and diverter behavior."""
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

    def test_mode_start_logic(self):
        """Verify mode start logic. Mock events Starting a game Transition manually to mode option2 Ensure that enable_events for diverter and lane shots are fired Ensure that diverters and lane shots are enabled"""
        # Mock events
        self.mock_event("enable_div_castle")
        self.mock_event("enable_div_forest")
        self.mock_event("enable_sh_orbit_lane_left_opt2")
        self.mock_event("enable_sh_orbit_lane_right_opt2")
        self.mock_event("enable_sh_orbit_lane_center_opt2")

        # Starting a game
        self._start_game()

        # Transition manually to mode option2
        self.post_event("ce_change_field_orbits_to_option2")
        self.advance_time_and_run(1)
        self.assertModeRunning("field_orbits_option2")
        self.assertModeNotRunning("field_orbits_option1")
        self.assertModeNotRunning("field_orbits_option3")

        # Ensure that enable_events for diverter and lane shots are fired
        self.assertEventCalled("enable_div_castle")
        self.assertEventCalled("enable_div_forest")
        self.assertEventCalled("enable_sh_orbit_lane_left_opt2")
        self.assertEventCalled("enable_sh_orbit_lane_right_opt2")
        self.assertEventCalled("enable_sh_orbit_lane_center_opt2")
        self.reset_mock_events()

        # Ensure that diverters and lane shots are enabled
        self.assertEqual(True, self.machine.diverters.div_castle.enabled)
        self.assertEqual(True, self.machine.diverters.div_forest.enabled)
        self.assertEqual(False, self.machine.diverters.div_castle.active)
        self.assertEqual(False, self.machine.diverters.div_forest.active)  
        self.assertTrue(self.machine.shots["sh_orbit_lane_left_opt2"].enabled)
        self.assertTrue(self.machine.shots["sh_orbit_lane_right_opt2"].enabled)
        self.assertTrue(self.machine.shots["sh_orbit_lane_center_opt2"].enabled)

    def test_orbit_left_long_hit(self):
        """Verify orbit left long hit. Starting a game Transition manually to mode option2 Hit s_orbit_left switch (left orbit lane) and advance for 2 seconds (sequence time-out is 3 seconds) Hit s_orbit_right switch to complete orbit_left_long sequence before sequence time-out is reached"""
        # Starting a game
        self._start_game()

        # Transition manually to mode option2
        self.post_event("ce_change_field_orbits_to_option2")
        self.advance_time_and_run(1)

        # Hit s_orbit_left switch (left orbit lane) and advance for 2 seconds (sequence time-out is 3 seconds)
        self.hit_and_release_switch("s_orbit_left")
        self.advance_time_and_run(2)
  
        # Hit s_orbit_right switch to complete orbit_left_long sequence before sequence time-out is reached
        self.mock_event("sq_shot_orbit_left_long_opt2_hit")
        self.hit_and_release_switch("s_orbit_right")
        self.advance_time_and_run(0.1)
        self.assertEventCalled("sq_shot_orbit_left_long_opt2_hit")
        self.reset_mock_events()
    
    def test_orbit_left_long_hit_lanes(self):
        """Verify orbit left long hit lanes. Starting a game Transition manually to mode option2 Hit s_orbit_left switch (left orbit lane) and advance for 2 seconds (sequence time-out is 3 seconds) Other lanes shots will be disabled Hit s_orbit_right switch to complete orbit_left_long sequence before sequence time-out is reached Check lane shots states, should all be enabled again"""
        # Starting a game
        self._start_game()

        # Transition manually to mode option2
        self.post_event("ce_change_field_orbits_to_option2")
        self.advance_time_and_run(1)
        
        # Hit s_orbit_left switch (left orbit lane) and advance for 2 seconds (sequence time-out is 3 seconds)
        self.hit_and_release_switch("s_orbit_left")
        self.advance_time_and_run(2)
        
        # Other lanes shots will be disabled
        self.assertTrue(self.machine.shots["sh_orbit_lane_left_opt2"].enabled)
        self.assertFalse(self.machine.shots["sh_orbit_lane_right_opt2"].enabled)
        self.assertFalse(self.machine.shots["sh_orbit_lane_center_opt2"].enabled)

        # Hit s_orbit_right switch to complete orbit_left_long sequence before sequence time-out is reached
        self.hit_and_release_switch("s_orbit_right")
        self.advance_time_and_run(0.1)

        # Check lane shots states, should all be enabled again
        self.assertTrue(self.machine.shots["sh_orbit_lane_left_opt2"].enabled)
        self.assertTrue(self.machine.shots["sh_orbit_lane_right_opt2"].enabled)
        self.assertTrue(self.machine.shots["sh_orbit_lane_center_opt2"].enabled)

    def test_orbit_left_long_hit_diverters(self):
        """Verify orbit left long hit diverters. Starting a game Transition manually to mode option2 Hit s_orbit_left switch (left orbit lane) and advance for 1 second (sequence time-out is 3 seconds) Diverter forest still deactive and diverter castle will be active Advance for another second and diverter should be disactivated (2 seconds after lane shot is hit) Check diverter state Hit s_orbit_right switch to complete orbit_left_long sequence before sequence time-out is reached Check diverter states"""
        self.mock_event("mode_field_orbits_option2_started")

        # Starting a game
        self._start_game()

        # Transition manually to mode option2
        self.post_event("ce_change_field_orbits_to_option2")
        self.advance_time_and_run(1)
        
        # Hit s_orbit_left switch (left orbit lane) and advance for 1 second (sequence time-out is 3 seconds)
        self.mock_event("activate_div_castle")
        self.hit_and_release_switch("s_orbit_left")
        self.advance_time_and_run(1)
        self.assertEventCalled("activate_div_castle")
        self.reset_mock_events()
  
        # Diverter forest still deactive and diverter castle will be active
        self.assertEqual(True, self.machine.diverters.div_castle.enabled)
        self.assertEqual(True, self.machine.diverters.div_forest.enabled)
        self.assertEqual(True, self.machine.diverters.div_castle.active)
        self.assertEqual(False, self.machine.diverters.div_forest.active)

        # Advance for another second and diverter should be disactivated (2 seconds after lane shot is hit)
        self.mock_event("deactivate_div_castle")
        self.advance_time_and_run(1)
        self.assertEventCalled("deactivate_div_castle")
        self.reset_mock_events()

        # Check diverter state
        self.assertEqual(True, self.machine.diverters.div_castle.enabled)
        self.assertEqual(True, self.machine.diverters.div_forest.enabled)
        self.assertEqual(False, self.machine.diverters.div_castle.active)
        self.assertEqual(False, self.machine.diverters.div_forest.active)
  
        # Hit s_orbit_right switch to complete orbit_left_long sequence before sequence time-out is reached
        self.hit_and_release_switch("s_orbit_right")
        self.advance_time_and_run(0.1)

        # Check diverter states
        self.assertEqual(True, self.machine.diverters.div_castle.enabled)
        self.assertEqual(True, self.machine.diverters.div_forest.enabled)
        self.assertEqual(False, self.machine.diverters.div_castle.active)
        self.assertEqual(False, self.machine.diverters.div_forest.active)

    def test_orbit_left_long_timeout(self):
        """Verify orbit left long timeout. Starting a game Transition manually to mode option2 Hit s_orbit_left switch (left orbit lane) and advance for 2 seconds (sequence time-out is 3 seconds) Advance for another two seconds to test sequence time-out (3 seconds after lane shot is hit)"""
        # Starting a game
        self._start_game()

        # Transition manually to mode option2
        self.post_event("ce_change_field_orbits_to_option2")
        self.advance_time_and_run(1)

        # Hit s_orbit_left switch (left orbit lane) and advance for 2 seconds (sequence time-out is 3 seconds)
        self.hit_and_release_switch("s_orbit_left")
        self.advance_time_and_run(2)

        # Advance for another two seconds to test sequence time-out (3 seconds after lane shot is hit)
        self.mock_event("sq_shot_orbit_left_long_opt2_timeout")
        self.advance_time_and_run(2)
        self.assertEventCalled("sq_shot_orbit_left_long_opt2_timeout")
        self.reset_mock_events()

    def test_orbit_left_long_timeout_lanes(self):
        """Verify orbit left long timeout lanes. Starting a game Transition manually to mode option2 Hit s_orbit_left switch (left orbit lane) and advance for 1 second (sequence time-out is 3 seconds) Other lanes shots will be disabled Advance for another 3 seconds to test sequence time-out (3 seconds after lane shot is hit) Check lane shots states, should all be enabled again"""
        # Starting a game
        self._start_game()

        # Transition manually to mode option2
        self.post_event("ce_change_field_orbits_to_option2")
        self.advance_time_and_run(1)

        # Hit s_orbit_left switch (left orbit lane) and advance for 1 second (sequence time-out is 3 seconds)
        self.hit_and_release_switch("s_orbit_left")
        self.advance_time_and_run(1)
        
        # Other lanes shots will be disabled
        self.assertTrue(self.machine.shots["sh_orbit_lane_left_opt2"].enabled)
        self.assertFalse(self.machine.shots["sh_orbit_lane_right_opt2"].enabled)
        self.assertFalse(self.machine.shots["sh_orbit_lane_center_opt2"].enabled)

        # Advance for another 3 seconds to test sequence time-out (3 seconds after lane shot is hit)
        self.advance_time_and_run(3)

        # Check lane shots states, should all be enabled again
        self.assertTrue(self.machine.shots["sh_orbit_lane_left_opt2"].enabled)
        self.assertTrue(self.machine.shots["sh_orbit_lane_right_opt2"].enabled)
        self.assertTrue(self.machine.shots["sh_orbit_lane_center_opt2"].enabled)

    def test_orbit_left_long_timeout_diverters(self):
        """Verify orbit left long timeout diverters. Starting a game Transition manually to mode option2 Hit s_orbit_left switch (left orbit lane) and advance for 1 second (sequence time-out is 3 seconds) Diverter forest still deactive and diverter castle will be active Advance for another second and diverter should be disactivated (2 seconds after lane shot is hit) Check diverter state Advance for another two seconds to test sequence time-out (3 seconds after lane shot is hit) Check diverter states"""
        # Starting a game
        self._start_game()

        # Transition manually to mode option2
        self.post_event("ce_change_field_orbits_to_option2")
        self.advance_time_and_run(1)

        # Hit s_orbit_left switch (left orbit lane) and advance for 1 second (sequence time-out is 3 seconds)
        self.mock_event("activate_div_castle")
        self.hit_and_release_switch("s_orbit_left")
        self.advance_time_and_run(1)
        self.assertEventCalled("activate_div_castle")
        self.reset_mock_events()

        # Diverter forest still deactive and diverter castle will be active
        self.assertEqual(True, self.machine.diverters.div_castle.enabled)
        self.assertEqual(True, self.machine.diverters.div_forest.enabled)
        self.assertEqual(True, self.machine.diverters.div_castle.active)
        self.assertEqual(False, self.machine.diverters.div_forest.active)

        # Advance for another second and diverter should be disactivated (2 seconds after lane shot is hit)
        self.mock_event("deactivate_div_castle")
        self.advance_time_and_run(1)
        self.assertEventCalled("deactivate_div_castle")
        self.reset_mock_events()

        # Check diverter state
        self.assertEqual(True, self.machine.diverters.div_castle.enabled)
        self.assertEqual(True, self.machine.diverters.div_forest.enabled)
        self.assertEqual(False, self.machine.diverters.div_castle.active)
        self.assertEqual(False, self.machine.diverters.div_forest.active)

        # Advance for another two seconds to test sequence time-out (3 seconds after lane shot is hit)
        self.advance_time_and_run(2)
        
        # Check diverter states
        self.assertEqual(True, self.machine.diverters.div_castle.enabled)
        self.assertEqual(True, self.machine.diverters.div_forest.enabled)
        self.assertEqual(False, self.machine.diverters.div_castle.active)
        self.assertEqual(False, self.machine.diverters.div_forest.active)


    def test_orbit_right_short_hit(self):
        """Verify orbit right short hit. Starting a game Transition manually to mode option2 Hit s_orbit_right switch (right orbit lane) and advance for 2 seconds (sequence time-out is 3 seconds) Hit s_orbit_left switch to complete right_orbit_big sequence before sequence time-out is reached"""
        # Starting a game
        self._start_game()

        # Transition manually to mode option2
        self.post_event("ce_change_field_orbits_to_option2")
        self.advance_time_and_run(1)
        
        # Hit s_orbit_right switch (right orbit lane) and advance for 2 seconds (sequence time-out is 3 seconds)
        self.hit_and_release_switch("s_orbit_right")
        self.advance_time_and_run(2)

        # Hit s_orbit_left switch to complete right_orbit_big sequence before sequence time-out is reached
        self.mock_event("sq_shot_orbit_right_short_opt2_hit")
        self.hit_and_release_switch("s_spinner_short_orbit")
        self.advance_time_and_run(0.1)
        self.assertEventCalled("sq_shot_orbit_right_short_opt2_hit")
        self.reset_mock_events()

    def test_orbit_right_short_hit_lanes(self):
        """Verify orbit right short hit lanes. Starting a game Transition manually to mode option2 Hit s_orbit_right switch (right orbit lane) and advance for 1 second (sequence time-out is 3 seconds) Other lanes shots will be disabled Advance for another second and diverter should be disactivated (2 seconds after lane shot is hit) Hit s_orbit_left switch to complete right_orbit_big sequence before sequence time-out is reached Check lane shots states, should all be enabled again"""
        # Starting a game
        self._start_game()

        # Transition manually to mode option2
        self.post_event("ce_change_field_orbits_to_option2")
        self.advance_time_and_run(1)
        
        # Hit s_orbit_right switch (right orbit lane) and advance for 1 second (sequence time-out is 3 seconds)
        self.hit_and_release_switch("s_orbit_right")
        self.advance_time_and_run(1)
        
        # Other lanes shots will be disabled
        self.assertFalse(self.machine.shots["sh_orbit_lane_left_opt2"].enabled)
        self.assertTrue(self.machine.shots["sh_orbit_lane_right_opt2"].enabled)
        self.assertFalse(self.machine.shots["sh_orbit_lane_center_opt2"].enabled)

        # Advance for another second and diverter should be disactivated (2 seconds after lane shot is hit)
        self.advance_time_and_run(1)
  
        # Hit s_orbit_left switch to complete right_orbit_big sequence before sequence time-out is reached
        self.hit_and_release_switch("s_spinner_short_orbit")
        self.advance_time_and_run(0.1)

        # Check lane shots states, should all be enabled again
        self.assertTrue(self.machine.shots["sh_orbit_lane_left_opt2"].enabled)
        self.assertTrue(self.machine.shots["sh_orbit_lane_right_opt2"].enabled)
        self.assertTrue(self.machine.shots["sh_orbit_lane_center_opt2"].enabled)

    def test_orbit_right_short_hit_diverters(self):
        """Verify orbit right short hit diverters. Starting a game Transition manually to mode option2 Hit s_orbit_right switch (right orbit lane) and advance for 1 second (sequence time-out is 3 seconds) Diverter forest still deactive Advance for another second and diverter should be disactivated (2 seconds after lane shot is hit) Check diverter state Hit s_spinner_short_orbit switch to complete right_orbit_big sequence before sequence time-out is reached Check diverter states"""
        # Starting a game
        self._start_game()

        # Transition manually to mode option2
        self.post_event("ce_change_field_orbits_to_option2")
        self.advance_time_and_run(1)
        
        # Hit s_orbit_right switch (right orbit lane) and advance for 1 second (sequence time-out is 3 seconds)
        self.mock_event("activate_div_castle")
        self.hit_and_release_switch("s_orbit_right")
        self.advance_time_and_run(1)
        self.assertEventNotCalled("activate_div_castle")
        self.reset_mock_events()

        # Diverter forest still deactive
        self.assertEqual(True, self.machine.diverters.div_castle.enabled)
        self.assertEqual(True, self.machine.diverters.div_forest.enabled)
        self.assertEqual(False, self.machine.diverters.div_castle.active)
        self.assertEqual(False, self.machine.diverters.div_forest.active)

        # Advance for another second and diverter should be disactivated (2 seconds after lane shot is hit)
        self.mock_event("deactivate_div_castle")
        self.advance_time_and_run(1)
        self.assertEventNotCalled("deactivate_div_castle")
        self.reset_mock_events()

        # Check diverter state
        self.assertEqual(True, self.machine.diverters.div_castle.enabled)
        self.assertEqual(True, self.machine.diverters.div_forest.enabled)
        self.assertEqual(False, self.machine.diverters.div_castle.active)
        self.assertEqual(False, self.machine.diverters.div_forest.active)
  
        # Hit s_spinner_short_orbit switch to complete right_orbit_big sequence before sequence time-out is reached
        self.hit_and_release_switch("s_spinner_short_orbit")
        self.advance_time_and_run(0.1)

        # Check diverter states
        self.assertEqual(True, self.machine.diverters.div_castle.enabled)
        self.assertEqual(True, self.machine.diverters.div_forest.enabled)
        self.assertEqual(False, self.machine.diverters.div_castle.active)
        self.assertEqual(False, self.machine.diverters.div_forest.active)

    def test_orbit_right_short_timeout(self):
        """Verify orbit right short timeout. Starting a game Transition manually to mode option2 Hit s_orbit_right switch (right orbit lane) and advance for 2 seconds (sequence time-out is 3 seconds) Advance for another two seconds to test sequence time-out (3 seconds after lane shot is hit)"""
        # Starting a game
        self._start_game()

        # Transition manually to mode option2
        self.post_event("ce_change_field_orbits_to_option2")
        self.advance_time_and_run(1)

        # Hit s_orbit_right switch (right orbit lane) and advance for 2 seconds (sequence time-out is 3 seconds)
        self.hit_and_release_switch("s_orbit_right")
        self.advance_time_and_run(2)

        # Advance for another two seconds to test sequence time-out (3 seconds after lane shot is hit)
        self.mock_event("sq_shot_orbit_right_short_opt2_timeout")
        self.advance_time_and_run(2)
        self.assertEventCalled("sq_shot_orbit_right_short_opt2_timeout")
        self.reset_mock_events()

    def test_orbit_right_short_timeout_lanes(self):
        """Verify orbit right short timeout lanes. Starting a game Transition manually to mode option2 Hit s_orbit_right switch (right orbit lane) and advance for 1 second (sequence time-out is 3 seconds) Other lanes shots will be disabled Advance for another 3 seconds to test sequence time-out (3 seconds after lane shot is hit) Check lane shots states, should all be enabled again"""
        # Starting a game
        self._start_game()

        # Transition manually to mode option2
        self.post_event("ce_change_field_orbits_to_option2")
        self.advance_time_and_run(1)

        # Hit s_orbit_right switch (right orbit lane) and advance for 1 second (sequence time-out is 3 seconds)
        self.hit_and_release_switch("s_orbit_right")
        self.advance_time_and_run(1)

        # Other lanes shots will be disabled
        self.assertFalse(self.machine.shots["sh_orbit_lane_left_opt2"].enabled)
        self.assertTrue(self.machine.shots["sh_orbit_lane_right_opt2"].enabled)
        self.assertFalse(self.machine.shots["sh_orbit_lane_center_opt2"].enabled)

        # Advance for another 3 seconds to test sequence time-out (3 seconds after lane shot is hit)
        self.advance_time_and_run(3)

        # Check lane shots states, should all be enabled again
        self.assertTrue(self.machine.shots["sh_orbit_lane_left_opt2"].enabled)
        self.assertTrue(self.machine.shots["sh_orbit_lane_right_opt2"].enabled)
        self.assertTrue(self.machine.shots["sh_orbit_lane_center_opt2"].enabled)

    def test_orbit_right_short_timeout_diverters(self):
        """Verify orbit right short timeout diverters. Starting a game Transition manually to mode option2 Hit s_orbit_right switch (right orbit lane) and advance for 1 second (sequence time-out is 3 seconds) Diverter forest still deactive and diverter castle will be deactive Advance for another second and diverter should be disactivated (2 seconds after lane shot is hit) Check diverter state Advance for another two seconds to test sequence time-out (3 seconds after lane shot is hit) Check diverter states"""
        # Starting a game
        self._start_game()

        # Transition manually to mode option2
        self.post_event("ce_change_field_orbits_to_option2")
        self.advance_time_and_run(1)
        
        # Hit s_orbit_right switch (right orbit lane) and advance for 1 second (sequence time-out is 3 seconds)
        self.hit_and_release_switch("s_orbit_right")
        self.advance_time_and_run(1)

        # Diverter forest still deactive and diverter castle will be deactive
        self.assertEqual(True, self.machine.diverters.div_castle.enabled)
        self.assertEqual(True, self.machine.diverters.div_forest.enabled)
        self.assertEqual(False, self.machine.diverters.div_castle.active)
        self.assertEqual(False, self.machine.diverters.div_forest.active)

        # Advance for another second and diverter should be disactivated (2 seconds after lane shot is hit)
        self.advance_time_and_run(1)

        # Check diverter state
        self.assertEqual(True, self.machine.diverters.div_castle.enabled)
        self.assertEqual(True, self.machine.diverters.div_forest.enabled)
        self.assertEqual(False, self.machine.diverters.div_castle.active)
        self.assertEqual(False, self.machine.diverters.div_forest.active)

        # Advance for another two seconds to test sequence time-out (3 seconds after lane shot is hit)
        self.advance_time_and_run(2)

        # Check diverter states
        self.assertEqual(True, self.machine.diverters.div_castle.enabled)
        self.assertEqual(True, self.machine.diverters.div_forest.enabled)
        self.assertEqual(False, self.machine.diverters.div_castle.active)
        self.assertEqual(False, self.machine.diverters.div_forest.active)

    def test_orbit_center_short_hit(self):
        """Verify orbit center short hit. Starting a game Transition manually to mode option2 Hit s_spinner_short_orbit switch (castle orbit lane) and advance for 2 seconds (sequence time-out is 3 seconds) Hit s_orbit_right switch to complete left_orbit_small sequence before sequence time-out is reached"""
        # Starting a game
        self._start_game()

        # Transition manually to mode option2
        self.post_event("ce_change_field_orbits_to_option2")
        self.advance_time_and_run(1)
        
        # Hit s_spinner_short_orbit switch (castle orbit lane) and advance for 2 seconds (sequence time-out is 3 seconds)
        self.hit_and_release_switch("s_spinner_short_orbit")
        self.advance_time_and_run(2)

        # Hit s_orbit_right switch to complete left_orbit_small sequence before sequence time-out is reached
        self.mock_event("sq_shot_orbit_center_short_opt2_hit")
        self.hit_and_release_switch("s_orbit_right")
        self.advance_time_and_run(0.1)
        self.assertEventCalled("sq_shot_orbit_center_short_opt2_hit")
        self.reset_mock_events()

    def test_orbit_center_short_hit_lanes(self):
        """Verify orbit center short hit lanes. Starting a game Transition manually to mode option2 Hit s_spinner_short_orbit switch (castle orbit lane) and advance for 1 second (sequence time-out is 3 seconds) Other lanes shots will be disabled Advance for another second and diverter should be disactivated (2 seconds after lane shot is hit) Hit s_orbit_right switch to complete left_orbit_small sequence before sequence time-out is reached Check lane shots states, should all be enabled again"""
        # Starting a game
        self._start_game()

        # Transition manually to mode option2
        self.post_event("ce_change_field_orbits_to_option2")
        self.advance_time_and_run(1)

        # Hit s_spinner_short_orbit switch (castle orbit lane) and advance for 1 second (sequence time-out is 3 seconds)
        self.hit_and_release_switch("s_spinner_short_orbit")
        self.advance_time_and_run(1)
        
        # Other lanes shots will be disabled
        self.assertFalse(self.machine.shots["sh_orbit_lane_left_opt2"].enabled)
        self.assertFalse(self.machine.shots["sh_orbit_lane_right_opt2"].enabled)
        self.assertTrue(self.machine.shots["sh_orbit_lane_center_opt2"].enabled)

        # Advance for another second and diverter should be disactivated (2 seconds after lane shot is hit)
        self.advance_time_and_run(1)

        # Hit s_orbit_right switch to complete left_orbit_small sequence before sequence time-out is reached
        self.hit_and_release_switch("s_orbit_right")
        self.advance_time_and_run(0.1)

        # Check lane shots states, should all be enabled again
        self.assertTrue(self.machine.shots["sh_orbit_lane_left_opt2"].enabled)
        self.assertTrue(self.machine.shots["sh_orbit_lane_right_opt2"].enabled)
        self.assertTrue(self.machine.shots["sh_orbit_lane_center_opt2"].enabled)

    def test_orbit_center_short_hit_diverters(self):
        """Verify orbit center short hit diverters. Starting a game Transition manually to mode option2 Hit s_spinner_short_orbit switch (castle orbit lane) and advance for 1 second (sequence time-out is 3 seconds) Both diverters should be deactive Hit s_orbit_right switch to complete left_orbit_small sequence before sequence time-out is reached Check diverter states"""
        # Starting a game
        self._start_game()

        # Transition manually to mode option2
        self.post_event("ce_change_field_orbits_to_option2")
        self.advance_time_and_run(1)

        # Hit s_spinner_short_orbit switch (castle orbit lane) and advance for 1 second (sequence time-out is 3 seconds)
        self.mock_event("activate_div_castle")
        self.hit_and_release_switch("s_spinner_short_orbit")
        self.advance_time_and_run(1)
        self.assertEventNotCalled("activate_div_castle")
        self.reset_mock_events()

        # Both diverters should be deactive
        self.assertEqual(True, self.machine.diverters.div_castle.enabled)
        self.assertEqual(True, self.machine.diverters.div_forest.enabled)
        self.assertEqual(False, self.machine.diverters.div_castle.active)
        self.assertEqual(False, self.machine.diverters.div_forest.active)
        
        # Hit s_orbit_right switch to complete left_orbit_small sequence before sequence time-out is reached
        self.hit_and_release_switch("s_orbit_right")
        self.advance_time_and_run(0.1)

        # Check diverter states
        self.assertEqual(True, self.machine.diverters.div_castle.enabled)
        self.assertEqual(True, self.machine.diverters.div_forest.enabled)
        self.assertEqual(False, self.machine.diverters.div_castle.active)
        self.assertEqual(False, self.machine.diverters.div_forest.active)

    def test_orbit_center_short_timeout(self):
        """Verify orbit center short timeout. Starting a game Transition manually to mode option2 Hit s_spinner_short_orbit switch (castle orbit lane) and advance for 2 seconds (sequence time-out is 3 seconds) Advance for another two seconds to test sequence time-out (3 seconds after lane shot is hit)"""
        # Starting a game
        self._start_game()

        # Transition manually to mode option2
        self.post_event("ce_change_field_orbits_to_option2")
        self.advance_time_and_run(1)

        # Hit s_spinner_short_orbit switch (castle orbit lane) and advance for 2 seconds (sequence time-out is 3 seconds)
        self.hit_and_release_switch("s_spinner_short_orbit")
        self.advance_time_and_run(2)

        # Advance for another two seconds to test sequence time-out (3 seconds after lane shot is hit)
        self.mock_event("sq_shot_orbit_center_short_opt2_timeout")
        self.advance_time_and_run(2)
        self.assertEventCalled("sq_shot_orbit_center_short_opt2_timeout")
        self.reset_mock_events()
        
    def test_orbit_center_short_timeout_lanes(self):
        """Verify orbit center short timeout lanes. Starting a game Transition manually to mode option2 Hit s_spinner_short_orbit switch (castle orbit lane) and advance for 1 second (sequence time-out is 3 seconds) Other lanes shots will be disabled Advance for another 3 seconds to test sequence time-out (3 seconds after lane shot is hit) Check lane shots states, should all be enabled again"""
        # Starting a game
        self._start_game()

        # Transition manually to mode option2
        self.post_event("ce_change_field_orbits_to_option2")
        self.advance_time_and_run(1)

        # Hit s_spinner_short_orbit switch (castle orbit lane) and advance for 1 second (sequence time-out is 3 seconds)
        self.hit_and_release_switch("s_spinner_short_orbit")
        self.advance_time_and_run(1)
        
        # Other lanes shots will be disabled
        self.assertFalse(self.machine.shots["sh_orbit_lane_left_opt2"].enabled)
        self.assertFalse(self.machine.shots["sh_orbit_lane_right_opt2"].enabled)
        self.assertTrue(self.machine.shots["sh_orbit_lane_center_opt2"].enabled)

        # Advance for another 3 seconds to test sequence time-out (3 seconds after lane shot is hit)
        self.advance_time_and_run(3)

        # Check lane shots states, should all be enabled again
        self.assertTrue(self.machine.shots["sh_orbit_lane_left_opt2"].enabled)
        self.assertTrue(self.machine.shots["sh_orbit_lane_right_opt2"].enabled)
        self.assertTrue(self.machine.shots["sh_orbit_lane_center_opt2"].enabled)

    def test_orbit_center_short_timeout_diverters(self):
        """Verify orbit center short timeout diverters. Starting a game Transition manually to mode option2 Hit s_spinner_short_orbit switch (castle orbit lane) and advance for 1 second (sequence time-out is 3 seconds) Both diverters should be deactive Advance for another two seconds to test sequence time-out (3 seconds after lane shot is hit) Check diverter states"""
        # Starting a game
        self._start_game()

        # Transition manually to mode option2
        self.post_event("ce_change_field_orbits_to_option2")
        self.advance_time_and_run(1)

        # Hit s_spinner_short_orbit switch (castle orbit lane) and advance for 1 second (sequence time-out is 3 seconds)
        self.mock_event("activate_div_castle")
        self.hit_and_release_switch("s_spinner_short_orbit")
        self.advance_time_and_run(1)
        self.assertEventNotCalled("activate_div_castle")
        self.reset_mock_events()

        # Both diverters should be deactive
        self.assertEqual(True, self.machine.diverters.div_castle.enabled)
        self.assertEqual(True, self.machine.diverters.div_forest.enabled)
        self.assertEqual(False, self.machine.diverters.div_castle.active)
        self.assertEqual(False, self.machine.diverters.div_forest.active)

        # Advance for another two seconds to test sequence time-out (3 seconds after lane shot is hit)
        self.advance_time_and_run(2)

        # Check diverter states
        self.assertEqual(True, self.machine.diverters.div_castle.enabled)
        self.assertEqual(True, self.machine.diverters.div_forest.enabled)
        self.assertEqual(False, self.machine.diverters.div_castle.active)
        self.assertEqual(False, self.machine.diverters.div_forest.active)