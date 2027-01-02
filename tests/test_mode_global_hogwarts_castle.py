from pathlib import Path
from mpf.tests.MpfGameTestCase import MpfGameTestCase

# TODO: All

class test_global_hogwarts_castle(MpfGameTestCase):
    """Exercise global Hogwarts castle startup, level-up, and multiball behavior.

    The class checks level-one startup, transition to level two, two-ball lock/multiball start, and level-up after multiball ends."""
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

    def test_startup_state_level1(self):
        """Verify startup state level1. Check that the state machine is at level1 Check that the right field mode started"""
        self._start_game()
        self.assertModeRunning('global')

        # Check that the state machine is at level1
        sm = self.machine.device_manager.collections['state_machines']['sm_hogwarts_castle']
        self.assertEqual(sm.state, 'level1')

        # Check that the right field mode started
        self.assertModeRunning('field_hogwarts_castle_level1')

    def test_level_up_to_level2(self):
        """Verify level up to level2. Start a game Trigger level-up event Verify field level1 mode stopped and level2 started"""
        # Start a game
        self._start_game()
        self.assertBallsOnPlayfield(1, playfield='playfield')

        # Trigger level-up event
        self.post_event('ce_levelup_hogwarts_castle_to_level2')
        self.advance_time_and_run()

        sm = self.machine.device_manager.collections['state_machines']['sm_hogwarts_castle']
        self.assertEqual(sm.state, 'level2')

        # Verify field level1 mode stopped and level2 started
        self.assertModeNotRunning('field_hogwarts_castle_level1')
        self.assertModeRunning('field_hogwarts_castle_level2')

    def test_multiball_lock_and_start(self):
        """Verify multiball lock and start. Simulate locking first ball Simulate locking second ball Check multiball started Check mission mode started and field mode stopped"""
        self.start_game()

        lock = self.machine.multiball_locks['mbl_hogwarts_castle_lvl1_subway_left_and_right_buffers']

        # Simulate locking first ball
        self.add_ball_to_lock(lock)
        self.assertEqual(lock.locked_balls, 1)

        # Simulate locking second ball
        self.add_ball_to_lock(lock)
        self.advance_time_and_run()
        self.assertEqual(lock.locked_balls, 2)

        # Check multiball started
        self.assertTrue(self.machine.multiballs['mb_hogwarts_castle_lvl1_2ball'].active)
        # Check mission mode started and field mode stopped
        self.assertModeRunning('mission_hogwarts_castle_lvl1')
        self.assertModeNotRunning('field_hogwarts_castle_level1')

    def test_multiball_end_levels_up(self):
        """Verify multiball end levels up. Lock both balls and start multiball"""
        self.start_game()

        # Lock both balls and start multiball
        lock = self.machine.multiball_locks['mbl_hogwarts_castle_lvl1_subway_left_and_right_buffers']
        self.add_ball_to_lock(lock)
        self.add_ball_to_lock(lock)
        self.advance_time_and_run()

        self.post_event('multiball_mb_hogwarts_castle_lvl1_2ball_ended')
        self.advance_time_and_run()

        sm = self.machine.device_manager.collections['state_machines']['sm_hogwarts_castle']
        self.assertEqual(sm.state, 'level2')

