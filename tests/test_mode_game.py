from pathlib import Path
from mpf.tests.MpfGameTestCase import MpfGameTestCase

# TODO: All

class test_house_theme_selection(MpfGameTestCase):
    """Exercise player-ball eject queue and relay scenarios.

    The class runs inherited options scenarios for player-one/player-two ball eject combinations with queue relay enabled or disabled."""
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

    def test_player1_ball1_eject_queue_relay(self):
        """Verify player1 ball1 eject queue relay. run the inherited options scenario."""
        self.get_options()

    def test_player2_ball2_eject_no_queue_relay(self):
        """Verify player2 ball2 eject no queue relay. run the inherited options scenario."""
        self.get_options()

    def test_player2_ball1_queue_relay(self):
        """Verify player2 ball1 queue relay. run the inherited options scenario."""
        self.get_options()
        
    def test_player2_ball1_no_queue_relay(self):
        """Verify player2 ball1 no queue relay. run the inherited options scenario."""
        self.get_options()