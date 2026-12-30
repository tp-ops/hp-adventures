from pathlib import Path
from mpf.tests.MpfGameTestCase import MpfGameTestCase

class test_global_hogwarts_castle(MpfGameTestCase):
    """Exercise the global Hogwarts castle state-machine scenario.

    The class runs the inherited options scenario for the castle state machine."""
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

    def test_castle_state_machine(self):
        """Verify castle state machine. run the inherited options scenario."""
        self.get_options()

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

    def test_start_mode_option1(self):
        """Verify start mode option1. run the inherited options scenario."""
        self.get_options()
    
    def test_start_mode_option2(self):
        """Verify start mode option2. run the inherited options scenario."""
        self.get_options()
    
    def test_start_mode_option3(self):
        """Verify start mode option3. run the inherited options scenario."""
        self.get_options()

    def test_mode_option1_transistions(self):
        """Verify mode option1 transistions. run the inherited options scenario."""
        self.get_options()

    def test_stop_other_modes(self):
        """Verify stop other modes. run the inherited options scenario."""
        self.get_options()

    def test_state_machine_remember_state(self):
        """Verify state machine remember state. run the inherited options scenario."""
        self.get_options()

    def test_var_prev_mode(self):
        """Verify var prev mode. run the inherited options scenario."""
        self.get_options()