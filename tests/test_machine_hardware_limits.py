from pathlib import Path
from mpf.tests.MpfGameTestCase import MpfGameTestCase

# TODO: Add comments to describe the test scenarios and expected outcomes for the clock-tower diverter hardware-limit interlocks.

class test_mode_attract(MpfGameTestCase):
    """Cover the clock-tower diverter hardware-limit scenario.

    The test enables both diverters and verifies their activation, deactivation, and disable interlocks."""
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

    def test_clock_tower_diverters(self):
        """Verify clock-tower diverter hardware-limit interlocks.

        The test mocks and posts enable, activate, deactivate, and disable events for both diverters. It verifies that entry cannot be disabled while active, pensieve cannot activate while entry is inactive, pensieve cannot be disabled while active, and entry cannot deactivate while pensieve is active."""
        self.mock_event("enable_div_tower_entry")
        self.mock_event("activate_div_tower_entry")
        self.mock_event("deactivate_div_tower_entry")
        self.mock_event("disable_div_tower_entry")
        
        self.mock_event("diverter_div_tower_entry_enabling")
        self.mock_event("diverter_div_tower_entry_activating")
        self.mock_event("diverter_div_tower_entry_deactivating")
        self.mock_event("diverter_div_tower_entry_disabling")

        self.mock_event("enable_div_tower_pensieve")
        self.mock_event("activate_div_tower_pensieve")
        self.mock_event("deactivate_div_tower_pensieve")
        self.mock_event("disable_div_tower_pensieve")

        self.mock_event("diverter_div_tower_pensieve_enabling")
        self.mock_event("diverter_div_tower_pensieve_activating")
        self.mock_event("diverter_div_tower_pensieve_deactivating")
        self.mock_event("diverter_div_tower_pensieve_disabling")
        
        self.assertEqual(False, self.machine.diverters.div_tower_entry.enabled)
        self.assertEqual(False, self.machine.diverters.div_tower_pensieve.enabled)
        self.assertEqual(False, self.machine.diverters.div_tower_entry.active)
        self.assertEqual(False, self.machine.diverters.div_tower_pensieve.active)

        self.post_event("enable_div_tower_entry")
        self.post_event("enable_div_tower_pensieve")
        self.advance_time_and_run(1)
        
        self.assertEventCalled("diverter_div_tower_entry_enabling")
        self.assertEventCalled("diverter_div_tower_pensieve_enabling")
        self.assertEqual(True, self.machine.diverters.div_tower_entry.enabled)
        self.assertEqual(True, self.machine.diverters.div_tower_pensieve.enabled)
        self.assertEqual(False, self.machine.diverters.div_tower_entry.active)
        self.assertEqual(False, self.machine.diverters.div_tower_pensieve.active)
        self.reset_mock_events()

        # Ensure that div_tower_entry can not be disabled when it is active
        self.post_event("activate_div_tower_entry")
        self.advance_time_and_run(1)
        
        self.assertEventCalled("diverter_div_tower_entry_activating")
        self.assertEqual(True, self.machine.diverters.div_tower_entry.enabled)
        self.assertEqual(True, self.machine.diverters.div_tower_pensieve.enabled)
        self.assertEqual(True, self.machine.diverters.div_tower_entry.active)
        self.assertEqual(False, self.machine.diverters.div_tower_pensieve.active)
        self.reset_mock_events()

        self.post_event("disable_div_tower_entry")
        self.advance_time_and_run(1)
        
        self.assertEventCalled("disable_div_tower_entry")
        self.assertEventNotCalled("diverter_div_tower_entry_disabling")
        self.assertEqual(True, self.machine.diverters.div_tower_entry.enabled)
        self.assertEqual(True, self.machine.diverters.div_tower_pensieve.enabled)
        self.assertEqual(True, self.machine.diverters.div_tower_entry.active)
        self.assertEqual(False, self.machine.diverters.div_tower_pensieve.active)
        self.reset_mock_events()

        # Ensure that div_tower_pensieve can not be activated while div_tower_entry is deactive
        self.post_event("deactivate_div_tower_entry")
        self.advance_time_and_run(1)
        
        self.assertEventCalled("diverter_div_tower_entry_deactivating")
        self.assertEqual(True, self.machine.diverters.div_tower_entry.enabled)
        self.assertEqual(True, self.machine.diverters.div_tower_pensieve.enabled)
        self.assertEqual(False, self.machine.diverters.div_tower_entry.active)
        self.assertEqual(False, self.machine.diverters.div_tower_pensieve.active)
        self.reset_mock_events()

        self.post_event("activate_div_tower_pensieve")
        self.advance_time_and_run(1)
        
        self.assertEventCalled("activate_div_tower_pensieve")
        self.assertEventNotCalled("diverter_div_tower_pensieve_activating")
        self.assertEqual(True, self.machine.diverters.div_tower_entry.enabled)
        self.assertEqual(True, self.machine.diverters.div_tower_pensieve.enabled)
        self.assertEqual(False, self.machine.diverters.div_tower_entry.active)
        self.assertEqual(False, self.machine.diverters.div_tower_pensieve.active)
        self.reset_mock_events()

        # Ensure that div_tower_pensieve can not be disabled when it is active
        self.post_event("activate_div_tower_entry")
        self.advance_time_and_run(1)
        
        self.assertEventCalled("diverter_div_tower_entry_activating")
        self.assertEqual(True, self.machine.diverters.div_tower_entry.enabled)
        self.assertEqual(True, self.machine.diverters.div_tower_pensieve.enabled)
        self.assertEqual(True, self.machine.diverters.div_tower_entry.active)
        self.assertEqual(False, self.machine.diverters.div_tower_pensieve.active)
        self.reset_mock_events()

        self.post_event("activate_div_tower_pensieve")
        self.advance_time_and_run(1)
        
        self.assertEventCalled("diverter_div_tower_pensieve_activating")
        self.assertEqual(True, self.machine.diverters.div_tower_entry.enabled)
        self.assertEqual(True, self.machine.diverters.div_tower_pensieve.enabled)
        self.assertEqual(True, self.machine.diverters.div_tower_entry.active)
        self.assertEqual(True, self.machine.diverters.div_tower_pensieve.active)
        self.reset_mock_events()

        self.post_event("disable_div_tower_pensieve")
        self.advance_time_and_run(1)
        
        self.assertEventCalled("disable_div_tower_pensieve")
        self.assertEventNotCalled("diverter_div_tower_pensieve_disabling")
        self.assertEqual(True, self.machine.diverters.div_tower_entry.enabled)
        self.assertEqual(True, self.machine.diverters.div_tower_pensieve.enabled)
        self.assertEqual(True, self.machine.diverters.div_tower_entry.active)
        self.assertEqual(True, self.machine.diverters.div_tower_pensieve.active)
        self.reset_mock_events()

        # Ensure that div_tower_entry can not be deactivated while div_tower_pensieve is active
        self.post_event("deactivate_div_tower_entry")
        self.advance_time_and_run(1)
        
        self.assertEventCalled("deactivate_div_tower_entry")
        self.assertEventNotCalled("diverter_div_tower_entry_deactivating")
        self.assertEqual(True, self.machine.diverters.div_tower_entry.enabled)
        self.assertEqual(True, self.machine.diverters.div_tower_pensieve.enabled)
        self.assertEqual(True, self.machine.diverters.div_tower_entry.active)
        self.assertEqual(True, self.machine.diverters.div_tower_pensieve.active)
        self.reset_mock_events()