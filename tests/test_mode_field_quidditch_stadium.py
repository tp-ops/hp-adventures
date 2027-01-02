from pathlib import Path
from mpf.tests.MpfGameTestCase import MpfGameTestCase

# TODO: Comments?

class test_game_logic(MpfGameTestCase):
    """Exercise Quidditch stadium qualification, accrual, persistence, and final orbit behavior.

    The class checks mode startup, qualifying-shot completion, persisted qualifying state, pop counters, stadium accrual, persisted accrual, and final-orbit completion."""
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
        """Verify mode start logic. Start a game Ensure that mode field_quidditch_statium is running Ensure that shots are in proper state Initially the qualifying accrual should be enabled with values to false Are the pop bumper shot counter disabled and count 0 Initially the quidditch stadium accrual should be disabled with values to false"""
        # Start a game
        self._start_game()
        self.assertBallsOnPlayfield(1, playfield='playfield')

        # Ensure that mode field_quidditch_statium is running
        self.assertModeRunning("field_quidditch_stadium")

        # Ensure that shots are in proper state
        for shot in ['sh_pop_left_qualify', 'sh_pop_right_qualify', 'sh_pop_bottom_qualify']:
            self.assertTrue(self.machine.shots[shot].enabled)
            self.assertEqual("qualifying", self.machine.shots[shot].state_name)

        for shot in ['sh_pop_left', 'sh_pop_right', 'sh_pop_bottom', 'sh_quidditch_stadium', 'sh_quidditch_orbit']:
            self.assertFalse(self.machine.shots[shot].enabled)
            self.assertEqual("unlit", self.machine.shots[shot].state_name)

        # Initially the qualifying accrual should be enabled with values to false
        qualify_accrual = self.machine.accruals["lb_quidditch_statium_qualifying_accrual"]
        self.assertTrue(qualify_accrual.enabled)
        for i in range(3):
            self.assertEqual(False,qualify_accrual.value[i])

        # Are the pop bumper shot counter disabled and count 0
        for counter in ['lb_pop_left_shot_counter', 'lb_pop_right_shot_counter', 'lb_pop_bottom_shot_counter']:
            self.assertFalse(self.machine.counters[counter].enabled)
            self.assertEqual(0, self.machine.counters[counter].value)

        # Initially the quidditch stadium accrual should be disabled with values to false
        quidditch_accrual = self.machine.accruals["lb_quidditch_stadium_accrual"]
        self.assertFalse(quidditch_accrual.enabled)
        for i in range(3):
            self.assertEqual(False,quidditch_accrual.value[i])

    def test_qualifying_accrual_completion(self):
        """Verify qualifying accrual completion. Mock events Start a game Hit qualify shots Qualifying accrual should now be complete and qualifying shots disabled"""
        # Mock events
        for ev in ['sh_pop_left_qualify_hit', 'sh_pop_right_qualify_hit', 'sh_pop_bottom_qualify_hit',
                   'logicblock_lb_quidditch_statium_qualifying_accrual_complete']:
            self.mock_event(ev)

        # Start a game
        self._start_game()
        self.assertBallsOnPlayfield(1, playfield='playfield')

        # Hit qualify shots
        for ev in ['sh_core_pop_left_hit', 'sh_core_pop_right_hit', 'sh_core_pop_bottom_hit']:
            self.post_event(ev)
            self.advance_time_and_run(1)

        for ev in ['sh_pop_left_qualify_hit', 'sh_pop_right_qualify_hit', 'sh_pop_bottom_qualify_hit']:
            self.assertEventCalled(ev)

        for shot in ['sh_pop_left_qualify', 'sh_pop_right_qualify', 'sh_pop_bottom_qualify']:
            self.assertEqual("qualified", self.machine.shots[shot].state_name)

        # Qualifying accrual should now be complete and qualifying shots disabled
        self.assertEventCalled('logicblock_lb_quidditch_statium_qualifying_accrual_complete')
        for shot in ['sh_pop_left_qualify', 'sh_pop_right_qualify', 'sh_pop_bottom_qualify']:
            self.assertFalse(self.machine.shots[shot].enabled)

    def test_qualifying_shots_persist_state(self):
        """Verify qualifying shots persist state. Start a game Hit left and right qualifying pop shot Check qualifying shots state Drain one ball Check qualifying shots state"""
        # Start a game
        self._start_game()
        self.assertBallsOnPlayfield(1, playfield='playfield')

        # Hit left and right qualifying pop shot
        for ev in ['sh_core_pop_left_hit', 'sh_core_pop_right_hit']:
            self.post_event(ev)
            self.advance_time_and_run(1)
        
        # Check qualifying shots state
        for shot in ['sh_pop_left_qualify', 'sh_pop_right_qualify']:
            self.assertEqual("qualified", self.machine.shots[shot].state_name)
        self.assertEqual("qualifying", self.machine.shots["sh_pop_bottom_qualify"].state_name)

        # Drain one ball
        self._drain_one_ball()
        self.assertBallsOnPlayfield(1, playfield='playfield')
        self.assertBallNumber(2)

        # Check qualifying shots state
        for shot in ['sh_pop_left_qualify', 'sh_pop_right_qualify']:
            self.assertEqual("qualified", self.machine.shots[shot].state_name)
        self.assertEqual("qualifying", self.machine.shots["sh_pop_bottom_qualify"].state_name)

    def test_qualifying_accrual_persist_state(self):
        """Verify qualifying accrual persist state. Start a game Hit left and right qualifying pop shot Check accrual state Drain one ball Check qualifying accrual state"""
        # Start a game
        self._start_game()
        self.assertBallsOnPlayfield(1, playfield='playfield')

        # Hit left and right qualifying pop shot
        for ev in ['sh_core_pop_left_hit', 'sh_core_pop_right_hit']:
            self.post_event(ev)
            self.advance_time_and_run(1)
        
        # Check accrual state
        for i in range(2):
            self.assertEqual(True,self.machine.accruals["lb_quidditch_statium_qualifying_accrual"].value[i])
        self.assertEqual(False,self.machine.accruals["lb_quidditch_statium_qualifying_accrual"].value[2])

        # Drain one ball
        self._drain_one_ball()
        self.assertBallsOnPlayfield(1, playfield='playfield')
        self.assertBallNumber(2)

        # Check qualifying accrual state
        for i in range(2):
            self.assertEqual(True,self.machine.accruals["lb_quidditch_statium_qualifying_accrual"].value[i])
        self.assertEqual(False,self.machine.accruals["lb_quidditch_statium_qualifying_accrual"].value[2])

    def test_pop_counters(self):
        """Verify pop counters. Mock events Start a game Qualify first Counters should now be enabled Hitting 15 times per pop bumper Last hit per pop bumper Check if stadium accrual completed"""
        # Mock events
        self.mock_event("logicblock_lb_quidditch_stadium_accrual_complete")

        # Start a game
        self._start_game()
        self.assertBallsOnPlayfield(1, playfield='playfield')

        # Qualify first
        for ev in ['sh_core_pop_left_hit', 'sh_core_pop_right_hit', 'sh_core_pop_bottom_hit']:
            self.post_event(ev)
            self.advance_time_and_run(1)

        # Counters should now be enabled
        for counter in ['lb_pop_left_shot_counter', 'lb_pop_right_shot_counter', 'lb_pop_bottom_shot_counter']:
            self.assertTrue(self.machine.counters[counter].enabled)

        # Hitting 15 times per pop bumper
        for i in range(15):
            for ev in ['sh_core_pop_left_hit', 'sh_core_pop_right_hit', 'sh_core_pop_bottom_hit']:
                self.post_event(ev)
                self.advance_time_and_run(1)

        for counter in ['lb_pop_left_shot_counter', 'lb_pop_right_shot_counter', 'lb_pop_bottom_shot_counter']:
            self.assertEqual(self.machine.counters[counter].value, 15)

        # Last hit per pop bumper
        for ev in ['sh_core_pop_left_hit', 'sh_core_pop_right_hit', 'sh_core_pop_bottom_hit']:
            self.post_event(ev)
            self.advance_time_and_run(1)

        # Check if stadium accrual completed
        self.assertEventCalled('logicblock_lb_quidditch_stadium_accrual_complete')

    def test_pop_counters_persist_state(self):
        """Verify pop counters persist state. Mock events Start a game Qualify first Counters should now be enabled Hitting 15 times per pop bumper Drain one ball Ensure that shots are in proper state Ensure that shots are in proper state Are the pop bumper shot counter enabled and count 10 Hitting 1 times per pop bumper"""
        # Mock events
        self.mock_event("logicblock_lb_quidditch_stadium_accrual_complete")

        # Start a game
        self._start_game()
        self.assertBallsOnPlayfield(1, playfield='playfield')

        # Qualify first
        for ev in ['sh_core_pop_left_hit', 'sh_core_pop_right_hit', 'sh_core_pop_bottom_hit']:
            self.post_event(ev)
            self.advance_time_and_run(1)

        # Counters should now be enabled
        for counter in ['lb_pop_left_shot_counter', 'lb_pop_right_shot_counter', 'lb_pop_bottom_shot_counter']:
            self.assertTrue(self.machine.counters[counter].enabled)

        # Hitting 15 times per pop bumper
        for i in range(10):
            for ev in ['sh_core_pop_left_hit', 'sh_core_pop_right_hit', 'sh_core_pop_bottom_hit']:
                self.post_event(ev)
                self.advance_time_and_run(1)
                
        # Drain one ball
        self._drain_one_ball()
        self.assertBallsOnPlayfield(1, playfield='playfield')
        self.assertBallNumber(2)

        for counter in ['lb_pop_left_shot_counter', 'lb_pop_right_shot_counter', 'lb_pop_bottom_shot_counter']:
            self.assertEqual(self.machine.counters[counter].value, 10)
        
        # Ensure that shots are in proper state
        for shot in ['sh_pop_left_qualify', 'sh_pop_right_qualify', 'sh_pop_bottom_qualify']:
            self.assertFalse(self.machine.shots[shot].enabled)
            self.assertEqual("qualified", self.machine.shots[shot].state_name)

        # Ensure that shots are in proper state
        for shot in ['sh_pop_left', 'sh_pop_right', 'sh_pop_bottom']:
            self.assertTrue(self.machine.shots[shot].enabled)
            self.assertEqual("lit", self.machine.shots[shot].state_name)

        # Are the pop bumper shot counter enabled and count 10
        for counter in ['lb_pop_left_shot_counter', 'lb_pop_right_shot_counter', 'lb_pop_bottom_shot_counter']:
            self.assertTrue(self.machine.counters[counter].enabled)
            self.assertEqual(10, self.machine.counters[counter].value)

        # Hitting 1 times per pop bumper
        for i in range(1):
            for ev in ['sh_core_pop_left_hit', 'sh_core_pop_right_hit', 'sh_core_pop_bottom_hit']:
                self.post_event(ev)
                self.advance_time_and_run(1)

        for counter in ['lb_pop_left_shot_counter', 'lb_pop_right_shot_counter', 'lb_pop_bottom_shot_counter']:
            self.assertEqual(self.machine.counters[counter].value, 11)

    def test_quidditch_stadium_accrual(self):
        """Verify quidditch stadium accrual. Mock events Start a game Qualify first Counters should now be enabled Hitting 15 times per pop bumper Check if stadium accrual completed"""
        # Mock events
        self.mock_event("logicblock_lb_quidditch_stadium_accrual_complete")

        # Start a game
        self._start_game()
        self.assertBallsOnPlayfield(1, playfield='playfield')

        # Qualify first
        for ev in ['sh_core_pop_left_hit', 'sh_core_pop_right_hit', 'sh_core_pop_bottom_hit']:
            self.post_event(ev)
            self.advance_time_and_run(1)

        # Counters should now be enabled
        for counter in ['lb_pop_left_shot_counter', 'lb_pop_right_shot_counter', 'lb_pop_bottom_shot_counter']:
            self.assertTrue(self.machine.counters[counter].enabled)

        # Hitting 15 times per pop bumper
        for i in range(16):
            for ev in ['sh_core_pop_left_hit', 'sh_core_pop_right_hit', 'sh_core_pop_bottom_hit']:
                self.post_event(ev)
                self.advance_time_and_run(1)

        # Check if stadium accrual completed
        self.assertEventCalled('logicblock_lb_quidditch_stadium_accrual_complete')

    def test_quidditch_stadium_accrual_persist_state(self):
        """Verify quidditch stadium accrual persist state. Mock events Start a game Qualify first Counters should now be enabled Hitting 10 times per pop bumper Drain one ball Hitting 6 times per pop bumper Check if stadium accrual completed"""
        # Mock events
        self.mock_event("logicblock_lb_quidditch_stadium_accrual_complete")

        # Start a game
        self._start_game()
        self.assertBallsOnPlayfield(1, playfield='playfield')

        # Qualify first
        for ev in ['sh_core_pop_left_hit', 'sh_core_pop_right_hit', 'sh_core_pop_bottom_hit']:
            self.post_event(ev)
            self.advance_time_and_run(1)

        # Counters should now be enabled
        for counter in ['lb_pop_left_shot_counter', 'lb_pop_right_shot_counter', 'lb_pop_bottom_shot_counter']:
            self.assertTrue(self.machine.counters[counter].enabled)

        # Hitting 10 times per pop bumper
        for i in range(10):
            for ev in ['sh_core_pop_left_hit', 'sh_core_pop_right_hit', 'sh_core_pop_bottom_hit']:
                self.post_event(ev)
                self.advance_time_and_run(1)
                
        # Drain one ball
        self._drain_one_ball()
        self.assertBallsOnPlayfield(1, playfield='playfield')
        self.assertBallNumber(2)
        
        # Hitting 6 times per pop bumper
        for i in range(16):
            for ev in ['sh_core_pop_left_hit', 'sh_core_pop_right_hit', 'sh_core_pop_bottom_hit']:
                self.post_event(ev)
                self.advance_time_and_run(1)

        # Check if stadium accrual completed
        self.assertEventCalled('logicblock_lb_quidditch_stadium_accrual_complete')


    def test_final_orbit_completion(self):
        """Verify final orbit completion. Mock events Start a game Qualify first Complete pop counters to finish stadium accrual Now orbit shot should be lit Hit orbit Should complete final accrual"""
        # Mock events
        self.mock_event("you_are_a_quidditch_player")

        # Start a game
        self._start_game()
        self.assertBallsOnPlayfield(1, playfield='playfield')

        # Qualify first
        for ev in ['sh_core_pop_left_hit', 'sh_core_pop_right_hit', 'sh_core_pop_bottom_hit']:
            self.post_event(ev)
            self.advance_time_and_run(1)

        # Complete pop counters to finish stadium accrual
        for i in range(16):
            for ev in ['sh_core_pop_left_hit', 'sh_core_pop_right_hit', 'sh_core_pop_bottom_hit']:
                self.post_event(ev)
                self.advance_time_and_run(1)

        # Now orbit shot should be lit
        self.assertEqual("lit", self.machine.shots["sh_quidditch_orbit"].state_name)

        # Hit orbit
        self.post_event('sq_shot_orbit_big_left_hit')
        self.advance_time_and_run(1)

        # Should complete final accrual
        self.assertEventCalled('you_are_a_quidditch_player')