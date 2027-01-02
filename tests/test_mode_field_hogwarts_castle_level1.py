from pathlib import Path
from mpf.tests.MpfGameTestCase import MpfGameTestCase

# TODO: All

class test_global_hogwarts_castle(MpfGameTestCase):
    """Exercise Hogwarts castle level-one drop-target and lock behavior.

    The class checks unlit-to-lit-to-open drop-target transitions, entrance-shot reset, and behavior with zero or one locked ball."""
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

    def setUp(self):
        """Initialize the test case before each test runs.

        The setup prepares the test machine state needed by the scenario and then performs any initial mode or game progression."""
        super().setUp()
        self.start_game()
        self.start_mode('field_hogwarts_castle_level1')

    def test_drop_target_advances_unlit_to_lit(self):
        """Verify drop target advances unlit to lit. post event drop_target_bank_dtb_hogwarts_castle_down."""
        shot = self.machine.device_manager.collections['shots']['sh_drop1_castle_door_lvl1']
        self.assertEqual(shot.state_name, 'unlit')

        self.post_event('drop_target_bank_dtb_hogwarts_castle_down')
        self.advance_time_and_run()

        self.assertEqual(shot.state_name, 'lit')

    def test_drop_target_advances_lit_to_open(self):
        """Verify drop target advances lit to open. post event drop_target_bank_dtb_hogwarts_castle_down."""
        shot = self.machine.device_manager.collections['shots']['sh_drop1_castle_door_lvl1']
        shot.state_name = 'lit'
        self.post_event('drop_target_bank_dtb_hogwarts_castle_down')
        self.advance_time_and_run()
        self.assertEqual(shot.state_name, 'open')

    def test_entrance_shot_resets_drop_target(self):
        """Verify entrance shot resets drop target. post event sh_hogwarts_castle_entrance_lvl1_hit."""
        shot = self.machine.device_manager.collections['shots']['sh_drop1_castle_door_lvl1']
        shot.state_name = 'open'

        self.post_event('sh_hogwarts_castle_entrance_lvl1_hit')
        self.advance_time_and_run()

        self.assertEqual(shot.state_name, 'unlit')

    def test_lock_count_behavior(self):
        """Verify lock count behavior. First lock Shot should advance from unlit to lit again"""
        lock = self.machine.multiball_locks['mbl_hogwarts_castle_lvl1_subway_left_and_right_buffers']

        # First lock
        self.add_ball_to_lock(lock)
        self.assertEqual(lock.locked_balls, 1)

        # Shot should advance from unlit to lit again
        shot = self.machine.device_manager.collections['shots']['sh_drop1_castle_door_lvl1']
        self.post_event('drop_target_bank_dtb_hogwarts_castle_down')
        self.advance_time_and_run()
        self.assertIn(shot.state_name, ['lit', 'open'])

