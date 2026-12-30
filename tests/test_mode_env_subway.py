from pathlib import Path
from mpf.tests.MpfGameTestCase import MpfGameTestCase

class TestModeLogic(MpfGameTestCase):
    """Exercise env_subway selector transitions and ball ejection behavior.

    The class verifies center, flipper, and custom selector states, blocked overrides, and left/right ball ejection with servo reset."""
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


    def test_start_logic(self):
        """Verify env_subway starts in the center state at the center servo position."""
        self._start_game()

        # Check the initial selector state and servo position.
        self.assertModeRunning("env_subway")
        self.assertEqual("center", self.machine.state_machines["sm_subway_vuk_selector"].state)
        self.assertEqual(0.5, self.machine.servos["servo_subway_vuk_selector"]._position)

    def test_sm_center_to_flipper_state(self):
        """Verify center-to-flipper transitions and returns to center.

        The test posts unittest_event_back_to_center directly; env_subway consumes it.
        """
        # Mock the event consumed by env_subway to return the selector to center.
        self.mock_event("unittest_event_back_to_center")

        self._start_game()

        # Move from center to the left flipper state.
        self.hit_and_release_switch("s_fl_left_a")
        self.assertEqual("flipper_left", self.machine.state_machines["sm_subway_vuk_selector"].state)

        # Repeating the left flipper switch keeps the selector in that state.
        self.hit_and_release_switch("s_fl_left_a")
        self.assertEqual("flipper_left", self.machine.state_machines["sm_subway_vuk_selector"].state)

        # Return to center through the env_subway event.
        self.post_event("unittest_event_back_to_center", run_time=1)
        self.assertEqual("center", self.machine.state_machines["sm_subway_vuk_selector"].state)

        # Move from center to the right flipper state.
        self.hit_and_release_switch("s_fl_right_a")
        self.assertEqual("flipper_right", self.machine.state_machines["sm_subway_vuk_selector"].state)

        # Repeating the right flipper switch keeps the selector in that state.
        self.hit_and_release_switch("s_fl_right_a")
        self.assertEqual("flipper_right", self.machine.state_machines["sm_subway_vuk_selector"].state)

        # Return to center through the env_subway event.
        self.post_event("unittest_event_back_to_center", run_time=1)
        self.assertEqual("center", self.machine.state_machines["sm_subway_vuk_selector"].state)
    
    def test_sm_flipper_to_flipper_state(self):
        """Verify the selector moves between the left and right flipper states.

        s_fl_left_a and s_fl_right_a are hardware switch events, not mode events.
        """
        self._start_game()

        # Set the selector to the left flipper state.
        self.hit_and_release_switch("s_fl_left_a")

        # Move from the left flipper state to the right flipper state.
        self.hit_and_release_switch("s_fl_right_a")
        self.assertEqual("flipper_right", self.machine.state_machines["sm_subway_vuk_selector"].state)
        
        # Repeating the right flipper switch keeps the selector in the right state.
        self.hit_and_release_switch("s_fl_right_a")
        self.assertEqual("flipper_right", self.machine.state_machines["sm_subway_vuk_selector"].state)

    def test_sm_flipper_to_custom_state(self):
        """Verify flipper states can transition to custom selector states.

        The test posts ce_sm_subway_vuk_selector_set_custom_left/right directly;
        env_subway consumes them. No project mode is identified as their source.
        unittest_event_back_to_center is also posted directly by the test and consumed
        by env_subway.
        """
        # Mock custom selector events consumed by env_subway mode.
        self.mock_event("unittest_event_back_to_center")
        self.mock_event("ce_sm_subway_vuk_selector_set_custom_left")
        self.mock_event("ce_sm_subway_vuk_selector_set_custom_right")

        self._start_game()

        # Set the selector to the left flipper state.
        self.hit_and_release_switch("s_fl_left_a")

        # Post the custom-left event consumed by env_subway mode.
        self.post_event("ce_sm_subway_vuk_selector_set_custom_left", run_time=1)
        self.assertEqual("custom_left", self.machine.state_machines["sm_subway_vuk_selector"].state)
        
        # Return to center through the env_subway event.
        self.post_event("unittest_event_back_to_center", run_time=1)

        # Set the selector to the left flipper state again.
        self.hit_and_release_switch("s_fl_left_a")

        # Post the custom-right event consumed by env_subway mode.
        self.post_event("ce_sm_subway_vuk_selector_set_custom_right", run_time=1)
        self.assertEqual("custom_right", self.machine.state_machines["sm_subway_vuk_selector"].state)

        # Return to center through the env_subway event.
        self.post_event("unittest_event_back_to_center", run_time=1)

        # Set the selector to the right flipper state.
        self.hit_and_release_switch("s_fl_right_a")

        # Post the custom-left event consumed by env_subway mode.
        self.post_event("ce_sm_subway_vuk_selector_set_custom_left", run_time=1)
        self.assertEqual("custom_left", self.machine.state_machines["sm_subway_vuk_selector"].state)

        # Return to center through the env_subway event.
        self.post_event("unittest_event_back_to_center", run_time=1)

        # Set the selector to the right flipper state again.
        self.hit_and_release_switch("s_fl_right_a")

        # Post the custom-right event consumed by env_subway mode.
        self.post_event("ce_sm_subway_vuk_selector_set_custom_right", run_time=1)
        self.assertEqual("custom_right", self.machine.state_machines["sm_subway_vuk_selector"].state)

    def test_sm_center_to_custom_state(self):
        """Verify center can transition to either custom selector state.

        The test posts ce_sm_subway_vuk_selector_set_custom_left/right directly;
        env_subway consumes them. No project mode is identified as their source.
        unittest_event_back_to_center is also posted directly by the test and consumed
        by env_subway.
        """
        # Mock custom selector events consumed by env_subway mode.
        self.mock_event("unittest_event_back_to_center")
        self.mock_event("ce_sm_subway_vuk_selector_set_custom_left")
        self.mock_event("ce_sm_subway_vuk_selector_set_custom_right")

        self._start_game()

        # Post the custom-left event consumed by env_subway mode.
        self.post_event("ce_sm_subway_vuk_selector_set_custom_left", run_time=1)
        self.assertEqual("custom_left", self.machine.state_machines["sm_subway_vuk_selector"].state)

        # Repeating the custom-left event keeps the selector in that state.
        self.post_event("ce_sm_subway_vuk_selector_set_custom_left", run_time=1)
        self.assertEqual("custom_left", self.machine.state_machines["sm_subway_vuk_selector"].state)

        # Return to center through the env_subway event.
        self.post_event("unittest_event_back_to_center", run_time=1)
        self.assertEqual("center", self.machine.state_machines["sm_subway_vuk_selector"].state)

        # Post the custom-right event consumed by env_subway mode.
        self.post_event("ce_sm_subway_vuk_selector_set_custom_right", run_time=1)
        self.assertEqual("custom_right", self.machine.state_machines["sm_subway_vuk_selector"].state)

        # Repeating the custom-right event keeps the selector in that state.
        self.post_event("ce_sm_subway_vuk_selector_set_custom_right", run_time=1)
        self.assertEqual("custom_right", self.machine.state_machines["sm_subway_vuk_selector"].state)

        # Return to center through the env_subway event.
        self.post_event("unittest_event_back_to_center", run_time=1)
        self.assertEqual("center", self.machine.state_machines["sm_subway_vuk_selector"].state)

    def test_sm_custom_to_custom_state(self):
        """Verify custom selector states can transition to each other.

        The test posts ce_sm_subway_vuk_selector_set_custom_left/right directly;
        env_subway consumes them. No project mode is identified as their source.
        """
        # Mock custom selector events consumed by env_subway mode.
        self.mock_event("ce_sm_subway_vuk_selector_set_custom_left")
        self.mock_event("ce_sm_subway_vuk_selector_set_custom_right")

        self._start_game()

        # Post the custom-left event consumed by env_subway mode.
        self.post_event("ce_sm_subway_vuk_selector_set_custom_left", run_time=1)
        
        # Move from the custom-left state to the custom-right state.
        self.post_event("ce_sm_subway_vuk_selector_set_custom_right", run_time=1)
        self.assertEqual("custom_right", self.machine.state_machines["sm_subway_vuk_selector"].state)

        # Repeating the custom-right event keeps the selector in that state.
        self.post_event("ce_sm_subway_vuk_selector_set_custom_right", run_time=1)
        self.assertEqual("custom_right", self.machine.state_machines["sm_subway_vuk_selector"].state)

        # Move from the custom-right state to the custom-left state.
        self.post_event("ce_sm_subway_vuk_selector_set_custom_left", run_time=1)
        self.assertEqual("custom_left", self.machine.state_machines["sm_subway_vuk_selector"].state)

        # Repeating the custom-left event keeps the selector in that state.
        self.post_event("ce_sm_subway_vuk_selector_set_custom_left", run_time=1)
        self.assertEqual("custom_left", self.machine.state_machines["sm_subway_vuk_selector"].state)

    def test_sm_block_custom_to_flipper(self):
        """Verify custom selector states block flipper-state overrides.

        The test posts ce_sm_subway_vuk_selector_set_custom_left/right directly;
        env_subway consumes them. No project mode is identified as their source.
        """
        # Mock custom selector events consumed by env_subway mode.
        self.mock_event("ce_sm_subway_vuk_selector_set_custom_left")
        self.mock_event("ce_sm_subway_vuk_selector_set_custom_right")

        self._start_game()

        # Post the custom-left event consumed by env_subway mode.
        self.post_event("ce_sm_subway_vuk_selector_set_custom_left", run_time=1)
        
        # A left flipper switch cannot override the custom-left state.
        self.hit_and_release_switch("s_fl_left_a")

        # Confirm the selector remains in the custom-left state.
        self.assertEqual("custom_left", self.machine.state_machines["sm_subway_vuk_selector"].state)

        # A right flipper switch cannot override the custom-left state.
        self.hit_and_release_switch("s_fl_right_a")
        # Confirm the selector remains in the custom-left state.
        self.assertEqual("custom_left", self.machine.state_machines["sm_subway_vuk_selector"].state)

        # Post the custom-right event consumed by env_subway mode.
        self.post_event("ce_sm_subway_vuk_selector_set_custom_right", run_time=1)
        
        # A left flipper switch cannot override the custom-right state.
        self.hit_and_release_switch("s_fl_left_a")
        # Confirm the selector remains in the custom-right state.
        self.assertEqual("custom_right", self.machine.state_machines["sm_subway_vuk_selector"].state)

        # A right flipper switch cannot override the custom-right state.
        self.hit_and_release_switch("s_fl_right_a")

        # Confirm the selector remains in the custom-right state.
        self.assertEqual("custom_right", self.machine.state_machines["sm_subway_vuk_selector"].state)

    def test_ball_eject_flipper_left(self):
        """Verify a left-flipper ball ejects left and resets the servo to center.

        The ball device posts balldevice_bd_subway_vuk_selector_ejecting_ball and
        balldevice_bd_subway_vuk_selector_ball_eject_success; env_subway consumes
        both. env_subway posts srv_subway_vuk_selector_pos_left and
        srv_subway_vuk_selector_pos_center.
        """
        # Mock the ball-device events consumed by env_subway and the servo events it posts.
        self.mock_event("srv_subway_vuk_selector_pos_left")
        self.mock_event("srv_subway_vuk_selector_pos_center")
        self.mock_event("balldevice_bd_subway_vuk_selector_ejecting_ball")
        self.mock_event("balldevice_bd_subway_vuk_selector_ball_eject_success")

        self._start_game()

        # Set the selector to the left flipper state.
        self.hit_and_release_switch("s_fl_left_a")
        self.assertEqual("idle", self.machine.ball_devices["bd_subway_vuk_selector"].state)

        # Add a ball to the subway VUK selector.
        self.machine.switch_controller.process_switch("s_subway_vuk_selector", 1)
        self.advance_time_and_run(1)

        # Confirm env_subway handled the ejecting event and moved the servo left.
        # The ball-device ejecting event is consumed by env_subway mode.
        self.assertEventCalled("balldevice_bd_subway_vuk_selector_ejecting_ball")

        # This servo-position event is posted by env_subway mode.
        self.assertEventCalled("srv_subway_vuk_selector_pos_left")
        self.assertEqual(0.0, self.machine.servos["servo_subway_vuk_selector"]._position)
        
        # Eject the ball toward the left buffer.
        self.machine.switch_controller.process_switch("s_subway_vuk_selector", 0)
        self.machine.switch_controller.process_switch("s_subway_vuk_left_buffer_1", 1)
        self.advance_time_and_run(1)

        # Confirm the eject-success event and env_subway's center servo reset.
        # The ball-device eject-success event is consumed by env_subway mode.
        self.assertEventCalled("balldevice_bd_subway_vuk_selector_ball_eject_success")

        # This servo-position event is posted by env_subway mode.
        self.assertEventCalled("srv_subway_vuk_selector_pos_center")
        self.assertEqual(0.5, self.machine.servos["servo_subway_vuk_selector"]._position)

    def test_ball_eject_flipper_right(self):
        """Verify a right-flipper ball ejects right and resets the servo to center.

        The ball device posts balldevice_bd_subway_vuk_selector_ejecting_ball and
        balldevice_bd_subway_vuk_selector_ball_eject_success; env_subway consumes
        both. env_subway posts srv_subway_vuk_selector_pos_right and
        srv_subway_vuk_selector_pos_center.
        """
        # Mock the ball-device events consumed by env_subway and the servo events it posts.
        self.mock_event("srv_subway_vuk_selector_pos_right")
        self.mock_event("srv_subway_vuk_selector_pos_center")
        self.mock_event("balldevice_bd_subway_vuk_selector_ejecting_ball")
        self.mock_event("balldevice_bd_subway_vuk_selector_ball_eject_success")

        self._start_game()

        # Set the selector to the right flipper state.
        self.hit_and_release_switch("s_fl_right_a")
        self.assertEqual("idle", self.machine.ball_devices["bd_subway_vuk_selector"].state)

        # Add a ball to the subway VUK selector.
        self.machine.switch_controller.process_switch("s_subway_vuk_selector", 1)
        self.advance_time_and_run(1)

        # Confirm env_subway handled the ejecting event and moved the servo right.
        # The ball-device ejecting event is consumed by env_subway mode.
        self.assertEventCalled("balldevice_bd_subway_vuk_selector_ejecting_ball")

        # This servo-position event is posted by env_subway mode.
        self.assertEventCalled("srv_subway_vuk_selector_pos_right")
        self.assertEqual(1.0, self.machine.servos["servo_subway_vuk_selector"]._position)
        
        # Eject the ball toward the right buffer.
        self.machine.switch_controller.process_switch("s_subway_vuk_selector", 0)
        self.machine.switch_controller.process_switch("s_subway_vuk_right_buffer_1", 1)
        self.advance_time_and_run(1)

        # Confirm the eject-success event and env_subway's center servo reset.
        # The ball-device eject-success event is consumed by env_subway mode.
        self.assertEventCalled("balldevice_bd_subway_vuk_selector_ball_eject_success")

        # This servo-position event is posted by env_subway mode.
        self.assertEventCalled("srv_subway_vuk_selector_pos_center")
        self.assertEqual(0.5, self.machine.servos["servo_subway_vuk_selector"]._position)

    def test_ball_eject_custom_left(self):
        """Verify a custom-left ball ejects left and resets the servo to center.

        The test posts ce_sm_subway_vuk_selector_set_custom_left directly;
        env_subway consumes it. No project mode is identified as its source.
        The ball device posts the two balldevice events; env_subway consumes both.
        env_subway posts srv_subway_vuk_selector_pos_left and
        srv_subway_vuk_selector_pos_center.
        """
        # Mock the custom event consumed by env_subway, its ball-device events, and its servo events.
        self.mock_event("srv_subway_vuk_selector_pos_left")
        self.mock_event("srv_subway_vuk_selector_pos_center")
        self.mock_event("ce_sm_subway_vuk_selector_set_custom_left")
        self.mock_event("balldevice_bd_subway_vuk_selector_ejecting_ball")
        self.mock_event("balldevice_bd_subway_vuk_selector_ball_eject_success")

        self._start_game()

        # Post the custom-left event consumed by env_subway mode.
        self.post_event("ce_sm_subway_vuk_selector_set_custom_left", run_time=1)
        self.assertEqual("idle", self.machine.ball_devices["bd_subway_vuk_selector"].state)

        # Add a ball to the subway VUK selector.
        self.machine.switch_controller.process_switch("s_subway_vuk_selector", 1)
        self.advance_time_and_run(1)

        # Confirm env_subway handled the ejecting event and moved the servo left.
        # The ball-device ejecting event is consumed by env_subway mode.
        self.assertEventCalled("balldevice_bd_subway_vuk_selector_ejecting_ball")

        # This servo-position event is posted by env_subway mode.
        self.assertEventCalled("srv_subway_vuk_selector_pos_left")
        self.assertEqual(0.0, self.machine.servos["servo_subway_vuk_selector"]._position)
        
        # Eject the ball toward the left buffer.
        self.machine.switch_controller.process_switch("s_subway_vuk_selector", 0)
        self.machine.switch_controller.process_switch("s_subway_vuk_left_buffer_1", 1)
        self.advance_time_and_run(1)

        # Confirm the eject-success event and env_subway's center servo reset.
        # The ball-device eject-success event is consumed by env_subway mode.
        self.assertEventCalled("balldevice_bd_subway_vuk_selector_ball_eject_success")

        # This servo-position event is posted by env_subway mode.
        self.assertEventCalled("srv_subway_vuk_selector_pos_center")
        self.assertEqual(0.5, self.machine.servos["servo_subway_vuk_selector"]._position)  

    def test_ball_eject_custom_right(self):
        """Verify a custom-right ball ejects right and resets the servo to center.

        The test posts ce_sm_subway_vuk_selector_set_custom_right directly;
        env_subway consumes it. No project mode is identified as its source.
        The ball device posts the two balldevice events; env_subway consumes both.
        env_subway posts srv_subway_vuk_selector_pos_right and
        srv_subway_vuk_selector_pos_center.
        """
        # Mock the custom event consumed by env_subway, its ball-device events, and its servo events.
        self.mock_event("srv_subway_vuk_selector_pos_right")
        self.mock_event("srv_subway_vuk_selector_pos_center")
        self.mock_event("ce_sm_subway_vuk_selector_set_custom_right")
        self.mock_event("balldevice_bd_subway_vuk_selector_ejecting_ball")
        self.mock_event("balldevice_bd_subway_vuk_selector_ball_eject_success")

        self._start_game()

        # Post the custom-right event consumed by env_subway mode.
        self.post_event("ce_sm_subway_vuk_selector_set_custom_right", run_time=1)

        # Add a ball to the subway VUK selector.
        self.machine.switch_controller.process_switch("s_subway_vuk_selector", 1)
        
        self.assertEqual("idle", self.machine.ball_devices["bd_subway_vuk_selector"].state)
        self.advance_time_and_run(1)

        # Confirm env_subway handled the ejecting event and moved the servo right.
        # The ball-device ejecting event is consumed by env_subway mode.
        self.assertEventCalled("balldevice_bd_subway_vuk_selector_ejecting_ball")

        # This servo-position event is posted by env_subway mode.
        self.assertEventCalled("srv_subway_vuk_selector_pos_right")
        self.assertEqual(1.0, self.machine.servos["servo_subway_vuk_selector"]._position)
                
        # Eject the ball toward the right buffer.
        self.machine.switch_controller.process_switch("s_subway_vuk_selector", 0)
        self.machine.switch_controller.process_switch("s_subway_vuk_right_buffer_1", 1)
        self.advance_time_and_run(1)

        # Confirm the eject-success event and env_subway's center servo reset.
        # The ball-device eject-success event is consumed by env_subway mode.
        self.assertEventCalled("balldevice_bd_subway_vuk_selector_ball_eject_success")

        # This servo-position event is posted by env_subway mode.
        self.assertEventCalled("srv_subway_vuk_selector_pos_center")
        self.assertEqual(0.5, self.machine.servos["servo_subway_vuk_selector"]._position)  