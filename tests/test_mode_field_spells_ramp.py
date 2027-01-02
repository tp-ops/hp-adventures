from pathlib import Path
from mpf.tests.MpfGameTestCase import MpfGameTestCase
# ------------------
#  Mode Description
# ------------------
# * Step 1 - Make 10 right Ramp Shots to complete qualify counter and advance the Spells Light to lit.
# - Step 2 - Make another Right Ramp Shot to advance the Spells Light to active, advance the Right Ramp Light to lit and 
#            start a qualifying timer.
# - Step 3 - Make another Right Ramp Shot before the timer ends to complete the Spells Light qualification, 
#            reset both Light shots to unlit, advance the state_machine to next level and collect a bonus.
# - Step X - When the timer ends - Reset both Light shots to unlit, reset counter, reset timer and advance state_machine to
#            next level without a bonus.
# - Step X - When a ball drains when Spells Light is unlit - Persist counter state_value.
# - Step X - When a ball drains when Spells Light is lit - Persist Spells Light shot_state to lit.
# - Step X - When a ball drains when Spells Light is active - Reset both Light shots to unlit, reset counter, reset timer and
#            advance state_machine to next level without a bonus.

# TODO: Comments?

class test_mode_logic(MpfGameTestCase):
    """Exercise spells-ramp counters, lights, timer, and state-machine behavior.

    The class checks startup and drain handling, right-ramp shots, counter completion and persistence, spell/right-ramp light states, timer reset/timeout behavior, and state-machine progression."""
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

    def _drain_one_ball(self):
        """Drain ball Plunge ball 2 and advance skillshot platform"""
        # Drain ball
        self.drain_one_ball()
        self.advance_time_and_run(5)
        
        # Plunge ball 2 and advance skillshot platform
        self.release_switch_and_run("s_plunger_lane", 30)
    
    def test_mode_start_logic(self):
        """Verify mode start logic. Start a game Ensure that mode field_spells_ramp is running Check ramp diverter hagrids place Ensure that shots are in proper shot_state Check qualify counter Check qualify timer Check level state_machine"""
        # Start a game
        self._start_game()
        self.assertBallsOnPlayfield(1, playfield='playfield')

        # Ensure that mode field_spells_ramp is running
        self.assertModeRunning("field_spells_ramp")

        # Check ramp diverter hagrids place
        self.assertEqual(False, self.machine.diverters.div_hagrid_place.enabled)
        self.assertEqual(False, self.machine.diverters.div_hagrid_place.active) # checken

        # Ensure that shots are in proper shot_state
        self.assertTrue(self.machine.shots["sh_right_ramp_light"].enabled)
        self.assertTrue(self.machine.shots["sh_spells_light"].enabled)
        self.assertEqual("unlit", self.machine.shots["sh_right_ramp_light"].state_name)
        self.assertEqual("unlit", self.machine.shots["sh_spells_light"].state_name)

        # Check qualify counter
        self.assertEqual(True, self.machine.counters["lb_spells_light_qualify_counter"].enabled)
        self.assertEqual(0, self.machine.counters["lb_spells_light_qualify_counter"].value)
        
        # Check qualify timer
        self.assertEqual(False, self.machine.timers["right_ramp_light_qualify_timer"].running)
        self.assertEqual(0, self.machine.timers["right_ramp_light_qualify_timer"].start_value)
        self.assertEqual(0, self.machine.timers["right_ramp_light_qualify_timer"].ticks)

        # Check level state_machine
        self.assertEqual("Spell 1", self.machine.state_machines["sm_spells_level"].state)

    def test_drain_ball(self):
        """Verify drain ball. Start a game Drain one ball Ensure that mode field_spells_ramp is running"""
        # Start a game
        self._start_game()
        self.assertBallsOnPlayfield(1, playfield='playfield')

        # Drain one ball
        self._drain_one_ball()
        self.assertBallsOnPlayfield(1, playfield='playfield')
        self.assertBallNumber(2)
        
        # Ensure that mode field_spells_ramp is running
        self.assertModeRunning("field_spells_ramp")

    def test_right_ramp_sq_shot(self):
        """Verify right ramp sq shot. Start a game Make sequence shot in time and check hit event Fail to make sequence shot in time and check timeout event"""
        # Start a game
        self._start_game()
        self.assertBallsOnPlayfield(1, playfield='playfield')

        # Make sequence shot in time and check hit event
        self.mock_event("sq_shot_spells_ramp_hit")
        self.mock_event("sq_shot_spells_ramp_timeout")
        self.hit_and_release_switch("s_spells_ramp_entry")
        self.advance_time_and_run(1)
        self.hit_and_release_switch("s_spells_ramp_entry")
        self.hit_and_release_switch("s_spells_ramp_wire_exit")
        self.assertEventNotCalled("sq_shot_spells_ramp_timeout")
        self.assertEventCalled("sq_shot_spells_ramp_hit")
        self.reset_mock_events()

        # Fail to make sequence shot in time and check timeout event
        self.mock_event("sq_shot_spells_ramp_hit")
        self.mock_event("sq_shot_spells_ramp_timeout")
        self.hit_and_release_switch("s_spells_ramp_entry")
        self.advance_time_and_run(4)
        self.assertEventNotCalled("sq_shot_spells_ramp_hit")
        self.assertEventCalled("sq_shot_spells_ramp_timeout")
        self.reset_mock_events()

    def test_counter_completion(self):
        """Verify counter completion. Start a game Make 9 Right Ramp Shots and check counter value Shot 10 Check qualify counter Ensure that shots are in proper shot_state"""
        # Start a game
        self._start_game()
        self.assertBallsOnPlayfield(1, playfield='playfield')

        # Make 9 Right Ramp Shots and check counter value
        for i in range(9):
            self.mock_event("ce_counting_qualifying_shots")
            self.post_event("sq_shot_spells_ramp_hit", run_time=1)
            self.assertEventCalled("ce_counting_qualifying_shots")
            self.reset_mock_events()
            self.assertEqual(i+1, self.machine.counters["lb_spells_light_qualify_counter"].value)
        
        # Shot 10
        self.mock_event("ce_counting_qualifying_shots")
        self.mock_event("ce_lb_spells_light_qualify_counter_completed")
        self.post_event("sq_shot_spells_ramp_hit", run_time=1)
        self.assertEventCalled("ce_counting_qualifying_shots")
        self.assertEventCalled("ce_lb_spells_light_qualify_counter_completed")
        self.reset_mock_events()

        # Check qualify counter
        self.assertEqual(False, self.machine.counters["lb_spells_light_qualify_counter"].enabled)
        self.assertEqual(0, self.machine.counters["lb_spells_light_qualify_counter"].value)
        
        # Ensure that shots are in proper shot_state
        self.assertTrue(self.machine.shots["sh_right_ramp_light"].enabled)
        self.assertTrue(self.machine.shots["sh_spells_light"].enabled)
        self.assertEqual("lit", self.machine.shots["sh_spells_light"].state_name)
        self.assertEqual("unlit", self.machine.shots["sh_right_ramp_light"].state_name)
        
    def test_counter_persist_state(self):
        """Verify counter persist state. Start a game Make 3 Right Ramp Shots Check qualify counter Drain one ball Check qualify counter persist state Make another 3 Right Ramp Shots and check counter value"""
        # Start a game
        self._start_game()
        self.assertBallsOnPlayfield(1, playfield='playfield')

        # Make 3 Right Ramp Shots
        for i in range(3):
            self.post_event("sq_shot_spells_ramp_hit", run_time=1)

        # Check qualify counter
        self.assertEqual(True, self.machine.counters["lb_spells_light_qualify_counter"].enabled)
        self.assertEqual(3, self.machine.counters["lb_spells_light_qualify_counter"].value)
        
        # Drain one ball
        self._drain_one_ball()
        self.assertBallsOnPlayfield(1, playfield='playfield')
        self.assertBallNumber(2)

        # Check qualify counter persist state
        self.assertEqual(True, self.machine.counters["lb_spells_light_qualify_counter"].enabled)
        self.assertEqual(3, self.machine.counters["lb_spells_light_qualify_counter"].value)
        
        # Make another 3 Right Ramp Shots and check counter value
        for i in range(3):
            self.post_event("sq_shot_spells_ramp_hit", run_time=1)
            self.assertEqual(3+(i+1), self.machine.counters["lb_spells_light_qualify_counter"].value)
    
    def test_spells_light_state(self):
        """Verify spells light state. Start a game Check Spells Light shot and state Make 10 Right Ramp Shots to complete counter and advance Spells Light to lit Check Spells Light shot and state Make a shot to advance Spells Light to active Check Spells Light shot and state"""
        # Start a game
        self._start_game()
        self.assertBallsOnPlayfield(1, playfield='playfield')

        # Check Spells Light shot and state
        self.assertTrue(self.machine.shots["sh_spells_light"].enabled)
        self.assertEqual("unlit", self.machine.shots["sh_spells_light"].state_name)

        # Make 10 Right Ramp Shots to complete counter and advance Spells Light to lit
        for i in range(10):
            self.post_event("sq_shot_spells_ramp_hit", run_time=1)

        # Check Spells Light shot and state
        self.assertTrue(self.machine.shots["sh_spells_light"].enabled)
        self.assertEqual("lit", self.machine.shots["sh_spells_light"].state_name)

        # Make a shot to advance Spells Light to active
        self.post_event("sq_shot_spells_ramp_hit", run_time=1)

        # Check Spells Light shot and state
        self.assertTrue(self.machine.shots["sh_spells_light"].enabled)
        self.assertEqual("active", self.machine.shots["sh_spells_light"].state_name)

    def test_spells_light_persist_state(self):
        """Verify spells light persist state. Start a game Check Spells Light shot and state Make 10 Right Ramp Shots to complete counter and advance Spells Light to lit Check Spells Light shot and state Drain one ball Check Spells Light persist_state Make a shot to advance Spells Light to active Check Spells Light persist_state Drain one ball Check Spells Light persist_state"""
        # Start a game
        self._start_game()
        self.assertBallsOnPlayfield(1, playfield='playfield')

        # Check Spells Light shot and state
        self.assertTrue(self.machine.shots["sh_spells_light"].enabled)
        self.assertEqual("unlit", self.machine.shots["sh_spells_light"].state_name)

        # Make 10 Right Ramp Shots to complete counter and advance Spells Light to lit
        for i in range(10):
            self.post_event("sq_shot_spells_ramp_hit", run_time=1)

        # Check Spells Light shot and state
        self.assertTrue(self.machine.shots["sh_spells_light"].enabled)
        self.assertEqual("lit", self.machine.shots["sh_spells_light"].state_name)

        # Drain one ball
        self._drain_one_ball()
        self.assertBallsOnPlayfield(1, playfield='playfield')
        self.assertBallNumber(2)

        # Check Spells Light persist_state
        self.assertTrue(self.machine.shots["sh_spells_light"].enabled)
        self.assertEqual("lit", self.machine.shots["sh_spells_light"].state_name)

        # Make a shot to advance Spells Light to active
        self.post_event("sq_shot_spells_ramp_hit", run_time=1)

        # Check Spells Light persist_state
        self.assertTrue(self.machine.shots["sh_spells_light"].enabled)
        self.assertEqual("active", self.machine.shots["sh_spells_light"].state_name)

        # Drain one ball
        self._drain_one_ball()
        self.assertBallsOnPlayfield(1, playfield='playfield')
        self.assertBallNumber(3)

        # Check Spells Light persist_state
        self.assertTrue(self.machine.shots["sh_spells_light"].enabled)
        self.assertEqual("unlit", self.machine.shots["sh_spells_light"].state_name)

    def test_spells_light_counter_reset(self):
        """Verify spells light counter reset. Start a game Make 10 Right Ramp Shots to complete counter and advance Spells Light to active Check qualify counter Check Spells Light shot and state Make last shot and check counter reset event Check qualify counter reset Right Ramp Shot Drain one ball Check qualify counter reset Check Spells Light shot and state"""
        # Start a game
        self._start_game()
        self.assertBallsOnPlayfield(1, playfield='playfield')

        # Make 10 Right Ramp Shots to complete counter and advance Spells Light to active
        for i in range(11):
            self.post_event("sq_shot_spells_ramp_hit", run_time=1)

        # Check qualify counter
        self.assertEqual(False, self.machine.counters["lb_spells_light_qualify_counter"].enabled)
        self.assertEqual(0, self.machine.counters["lb_spells_light_qualify_counter"].value)

        # Check Spells Light shot and state
        self.assertTrue(self.machine.shots["sh_spells_light"].enabled)
        self.assertEqual("active", self.machine.shots["sh_spells_light"].state_name)

        # Make last shot and check counter reset event
        self.mock_event("ce_reset_spells_light_qualify_counter")
        self.assertEventNotCalled("ce_reset_spells_light_qualify_counter")
        self.post_event("sq_shot_spells_ramp_hit", run_time=1)
        self.assertEventCalled("ce_reset_spells_light_qualify_counter")
        self.reset_mock_events()

        # Check qualify counter reset
        self.assertEqual(True, self.machine.counters["lb_spells_light_qualify_counter"].enabled)
        self.assertEqual(0, self.machine.counters["lb_spells_light_qualify_counter"].value)

        # Right Ramp Shot 
        self.post_event("sq_shot_spells_ramp_hit", run_time=1)

        # Drain one ball
        self._drain_one_ball()
        self.assertBallsOnPlayfield(1, playfield='playfield')
        self.assertBallNumber(2)

        # Check qualify counter reset
        self.assertEqual(True, self.machine.counters["lb_spells_light_qualify_counter"].enabled)
        self.assertEqual(1, self.machine.counters["lb_spells_light_qualify_counter"].value)

        # Check Spells Light shot and state
        self.assertTrue(self.machine.shots["sh_spells_light"].enabled)
        self.assertEqual("unlit", self.machine.shots["sh_spells_light"].state_name)

    def test_right_ramp_light_state(self):
        """Verify right ramp light state. Start a game Make 10 Right Ramp Shots to complete counter and advance Spells Light to active Check Right Ramp Light state Make a shot to advance Right Ramp Light to lit Check Right Ramp Light state"""
        # Start a game
        self._start_game()
        self.assertBallsOnPlayfield(1, playfield='playfield')

        # Make 10 Right Ramp Shots to complete counter and advance Spells Light to active
        for i in range(10):
            self.post_event("sq_shot_spells_ramp_hit", run_time=1)
        
        # Check Right Ramp Light state
        self.assertTrue(self.machine.shots["sh_right_ramp_light"].enabled)
        self.assertEqual("unlit", self.machine.shots["sh_right_ramp_light"].state_name)

        # Make a shot to advance Right Ramp Light to lit
        self.post_event("sq_shot_spells_ramp_hit", run_time=1)

        # Check Right Ramp Light state
        self.assertTrue(self.machine.shots["sh_right_ramp_light"].enabled)
        self.assertEqual("lit", self.machine.shots["sh_right_ramp_light"].state_name)

    def test_right_ramp_light_non_persist_state(self):
        """Verify right ramp light non persist state. Start a game Make 11 Right Ramp Shots to complete counter and advance Spells Light to active Check Right Ramp Light state Drain one ball Check Right Ramp Light state"""
        # Start a game
        self._start_game()
        self.assertBallsOnPlayfield(1, playfield='playfield')

        # Make 11 Right Ramp Shots to complete counter and advance Spells Light to active
        for i in range(11):
            self.post_event("sq_shot_spells_ramp_hit", run_time=1)
        
        # Check Right Ramp Light state
        self.assertTrue(self.machine.shots["sh_right_ramp_light"].enabled)
        self.assertEqual("lit", self.machine.shots["sh_right_ramp_light"].state_name)

        # Drain one ball
        self._drain_one_ball()
        self.assertBallsOnPlayfield(1, playfield='playfield')
        self.assertBallNumber(2)

        # Check Right Ramp Light state
        self.assertTrue(self.machine.shots["sh_right_ramp_light"].enabled)
        self.assertEqual("unlit", self.machine.shots["sh_right_ramp_light"].state_name)
    
    def test_timer_start(self):
        """Verify timer start. Start a game Make 10 Right Ramp Shots to complete counter and advance Spells Light to active Check qualify timer Make a shot to advance Right Ramp Light to lit and check for the start the timer event Check qualify timer Run for 13 seconds and check timer ticks Last second before timer ends and check timer Check qualify timer"""
        # Start a game
        self._start_game()
        self.assertBallsOnPlayfield(1, playfield='playfield')

        # Make 10 Right Ramp Shots to complete counter and advance Spells Light to active
        for i in range(10):
            self.post_event("sq_shot_spells_ramp_hit", run_time=1)
        
        # Check qualify timer
        self.assertEqual(False, self.machine.timers["right_ramp_light_qualify_timer"].running)
        self.assertEqual(0, self.machine.timers["right_ramp_light_qualify_timer"].start_value)
        self.assertEqual(0, self.machine.timers["right_ramp_light_qualify_timer"].ticks)
        
        # Make a shot to advance Right Ramp Light to lit and check for the start the timer event
        self.mock_event("ce_start_qualifying_timer")
        self.assertEventNotCalled("ce_start_qualifying_timer")
        self.post_event("sq_shot_spells_ramp_hit", run_time=1)
        self.assertEventCalled("ce_start_qualifying_timer")
        self.reset_mock_events()

        # Check qualify timer
        self.assertEqual(True, self.machine.timers["right_ramp_light_qualify_timer"].running)
        self.assertEqual(0, self.machine.timers["right_ramp_light_qualify_timer"].start_value)
        self.assertEqual(1, self.machine.timers["right_ramp_light_qualify_timer"].ticks)

        # Run for 13 seconds and check timer ticks
        self.advance_time_and_run(13)
        self.assertEqual(14, self.machine.timers["right_ramp_light_qualify_timer"].ticks)

        # Last second before timer ends and check timer
        self.advance_time_and_run(1)

        # Check qualify timer
        self.assertEqual(False, self.machine.timers["right_ramp_light_qualify_timer"].running)
        self.assertEqual(0, self.machine.timers["right_ramp_light_qualify_timer"].start_value)
        self.assertEqual(0, self.machine.timers["right_ramp_light_qualify_timer"].ticks)

    def test_timer_drain_reset(self):
        """Verify timer drain reset. Start a game Make 11 Right Ramp Shots to complete counter and advance Spells Light to active Check qualify timer Drain one ball Check timer reset event and timer itself"""
        # Start a game
        self._start_game()
        self.assertBallsOnPlayfield(1, playfield='playfield')

        # Make 11 Right Ramp Shots to complete counter and advance Spells Light to active
        for i in range(11):
            self.post_event("sq_shot_spells_ramp_hit", run_time=1)
        
        # Check qualify timer
        self.assertEqual(True, self.machine.timers["right_ramp_light_qualify_timer"].running)
        self.assertEqual(0, self.machine.timers["right_ramp_light_qualify_timer"].start_value)
        self.assertEqual(1, self.machine.timers["right_ramp_light_qualify_timer"].ticks)

        self.mock_event("ce_reset_qualifying_timer")
        self.assertEventNotCalled("ce_reset_qualifying_timer")

        # Drain one ball
        self._drain_one_ball()
        self.assertBallsOnPlayfield(1, playfield='playfield')
        self.assertBallNumber(2)
        
        # Check timer reset event and timer itself
        self.assertEventCalled("ce_reset_qualifying_timer")
        self.assertEqual(False, self.machine.timers["right_ramp_light_qualify_timer"].running)
        self.assertEqual(0, self.machine.timers["right_ramp_light_qualify_timer"].start_value)
        self.assertEqual(0, self.machine.timers["right_ramp_light_qualify_timer"].ticks)
        self.reset_mock_events()

    def test_timer_completion_and_reset(self):
        """Verify timer completion and reset. Start a game Make 11 Right Ramp Shots to complete counter and advance Spells Light to active Check qualify timer Run for 14 seconds and check timer complete and reset events Check qualify timer"""
        # Start a game
        self._start_game()
        self.assertBallsOnPlayfield(1, playfield='playfield')

        # Make 11 Right Ramp Shots to complete counter and advance Spells Light to active
        for i in range(11):
            self.post_event("sq_shot_spells_ramp_hit", run_time=1)
        
        # Check qualify timer
        self.assertEqual(True, self.machine.timers["right_ramp_light_qualify_timer"].running)
        self.assertEqual(0, self.machine.timers["right_ramp_light_qualify_timer"].start_value)
        self.assertEqual(1, self.machine.timers["right_ramp_light_qualify_timer"].ticks)

        self.mock_event("ce_reset_qualifying_timer")
        self.mock_event("timer_right_ramp_light_qualify_timer_complete")
        self.assertEventNotCalled("ce_reset_qualifying_timer")
        self.assertEventNotCalled("timer_right_ramp_light_qualify_timer_complete")

        # Run for 14 seconds and check timer complete and reset events
        self.advance_time_and_run(14)
        self.assertEventCalled("ce_reset_qualifying_timer")
        self.assertEventCalled("timer_right_ramp_light_qualify_timer_complete")
        self.reset_mock_events()

        # Check qualify timer
        self.assertEqual(False, self.machine.timers["right_ramp_light_qualify_timer"].running)
        self.assertEqual(0, self.machine.timers["right_ramp_light_qualify_timer"].start_value)
        self.assertEqual(0, self.machine.timers["right_ramp_light_qualify_timer"].ticks)

    def test_timer_counter_reset(self):
        """Verify timer counter reset. Start a game Make 11 Right Ramp Shots to complete counter and advance Spells Light to active Check qualify counter Run for 14 seconds and check timer complete and reset events Check qualify timer"""
        # Start a game
        self._start_game()
        self.assertBallsOnPlayfield(1, playfield='playfield')

        # Make 11 Right Ramp Shots to complete counter and advance Spells Light to active
        for i in range(11):
            self.post_event("sq_shot_spells_ramp_hit", run_time=1)
        
        # Check qualify counter
        self.mock_event("ce_reset_qualifying_timer")
        self.mock_event("timer_right_ramp_light_qualify_timer_complete")
        self.assertEventNotCalled("ce_reset_qualifying_timer")
        self.assertEventNotCalled("timer_right_ramp_light_qualify_timer_complete")

        # Run for 14 seconds and check timer complete and reset events
        self.advance_time_and_run(14)
        self.assertEventCalled("ce_reset_qualifying_timer")
        self.assertEventCalled("timer_right_ramp_light_qualify_timer_complete")
        self.reset_mock_events()

        # Check qualify timer
        self.assertEqual(False, self.machine.timers["right_ramp_light_qualify_timer"].running)
        self.assertEqual(0, self.machine.timers["right_ramp_light_qualify_timer"].start_value)
        self.assertEqual(0, self.machine.timers["right_ramp_light_qualify_timer"].ticks)

    def test_state_machine_succes(self):
        """Verify state machine succes. Start a game Check level state_machine Make 11 Right Ramp Shots to complete counter and advance Spells Light to active Check level state_machine Check qualify timer Make last Right Ramp Shot to complete and check timer reset and stop events Check qualify timer Check level state_machine Advance some time Check qualify timer and state_machine"""
        # Start a game
        self._start_game()
        self.assertBallsOnPlayfield(1, playfield='playfield')

        # Check level state_machine
        self.assertEqual("Spell 1", self.machine.state_machines["sm_spells_level"].state)

        # Make 11 Right Ramp Shots to complete counter and advance Spells Light to active
        for i in range(11):
            self.post_event("sq_shot_spells_ramp_hit", run_time=1)

        # Check level state_machine
        self.assertEqual("Spell 1", self.machine.state_machines["sm_spells_level"].state)

        # Check qualify timer
        self.assertEqual(True, self.machine.timers["right_ramp_light_qualify_timer"].running)
        self.assertEqual(0, self.machine.timers["right_ramp_light_qualify_timer"].start_value)
        self.assertEqual(1, self.machine.timers["right_ramp_light_qualify_timer"].ticks)

        # Make last Right Ramp Shot to complete and check timer reset and stop events
        self.mock_event("ce_qualification_completed_succesfully")
        self.mock_event("ce_advance_spells_level_sate_machine")
        self.mock_event("ce_stop_qualifying_timer")
        self.mock_event("ce_reset_qualifying_timer")
        self.assertEventNotCalled("ce_qualification_completed_succesfully")
        self.assertEventNotCalled("ce_advance_spells_level_sate_machine")
        self.assertEventNotCalled("ce_stop_qualifying_timer")
        self.assertEventNotCalled("ce_reset_qualifying_timer")
        self.post_event("sq_shot_spells_ramp_hit", run_time=1)
        self.assertEventCalled("ce_qualification_completed_succesfully")
        self.assertEventCalled("ce_advance_spells_level_sate_machine")
        self.assertEventCalled("ce_stop_qualifying_timer")
        self.assertEventCalled("ce_reset_qualifying_timer")
        self.reset_mock_events()

        # Check qualify timer
        self.assertEqual(False, self.machine.timers["right_ramp_light_qualify_timer"].running)
        self.assertEqual(0, self.machine.timers["right_ramp_light_qualify_timer"].start_value)
        self.assertEqual(0, self.machine.timers["right_ramp_light_qualify_timer"].ticks)

        # Check level state_machine
        self.assertEqual("Spell 2", self.machine.state_machines["sm_spells_level"].state)

        # Advance some time
        self.advance_time_and_run(30)

        # Check qualify timer and state_machine
        self.assertEqual(False, self.machine.timers["right_ramp_light_qualify_timer"].running)
        self.assertEqual(0, self.machine.timers["right_ramp_light_qualify_timer"].start_value)
        self.assertEqual(0, self.machine.timers["right_ramp_light_qualify_timer"].ticks)
        self.assertEqual("Spell 2", self.machine.state_machines["sm_spells_level"].state)

    def test_state_machine_timer_timeout(self):
        """Verify state machine timer timeout. Start a game Check level state_machine Make 11 Right Ramp Shots to complete counter and advance Spells Light to active Check level state_machine Advance some time Check for timer complete event and state_machine level up event Check level state_machine Advance some time Check qualify timer and state_machine"""
        # Start a game
        self._start_game()
        self.assertBallsOnPlayfield(1, playfield='playfield')

        # Check level state_machine
        self.assertEqual("Spell 1", self.machine.state_machines["sm_spells_level"].state)

        # Make 11 Right Ramp Shots to complete counter and advance Spells Light to active
        for i in range(11):
            self.post_event("sq_shot_spells_ramp_hit", run_time=1)

        # Check level state_machine
        self.assertEqual("Spell 1", self.machine.state_machines["sm_spells_level"].state)

        # Advance some time
        self.mock_event("timer_right_ramp_light_qualify_timer_complete")
        self.mock_event("ce_advance_spells_level_sate_machine")
        self.assertEventNotCalled("timer_right_ramp_light_qualify_timer_complete")
        self.assertEventNotCalled("ce_advance_spells_level_sate_machine")
        self.advance_time_and_run(30)

        # Check for timer complete event and state_machine level up event
        self.assertEventCalled("timer_right_ramp_light_qualify_timer_complete")
        self.assertEventCalled("ce_advance_spells_level_sate_machine")

        # Check level state_machine
        self.assertEqual("Spell 2", self.machine.state_machines["sm_spells_level"].state)

        # Advance some time
        self.advance_time_and_run(30)

        # Check qualify timer and state_machine
        self.assertEqual("Spell 2", self.machine.state_machines["sm_spells_level"].state)
    
    def test_state_machine_persist_state(self):
        """Verify state machine persist state. Start a game Check level state_machine Make 11 Right Ramp Shots to complete counter and advance Spells Light to active Check level state_machine Drain one ball Check level state_machine Drain one ball Check level state_machine"""
        # Start a game
        self._start_game()
        self.assertBallsOnPlayfield(1, playfield='playfield')

        # Check level state_machine
        self.assertEqual("Spell 1", self.machine.state_machines["sm_spells_level"].state)

        # Make 11 Right Ramp Shots to complete counter and advance Spells Light to active
        for i in range(12):
            self.post_event("sq_shot_spells_ramp_hit", run_time=1)

        # Check level state_machine
        self.assertEqual("Spell 2", self.machine.state_machines["sm_spells_level"].state)

        # Drain one ball
        self._drain_one_ball()
        self.assertBallsOnPlayfield(1, playfield='playfield')
        self.assertBallNumber(2)

        # Check level state_machine
        self.assertEqual("Spell 2", self.machine.state_machines["sm_spells_level"].state)

        # Drain one ball
        self._drain_one_ball()
        self.assertBallsOnPlayfield(1, playfield='playfield')
        self.assertBallNumber(3)

        # Check level state_machine
        self.assertEqual("Spell 2", self.machine.state_machines["sm_spells_level"].state)