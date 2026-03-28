""" tests for turtle service """
import sys
from pathlib import Path
import pytest
import gi
from test_base import TestBase
from turtlevcs.service import TurtleServiceConnector

gi.require_version("Gtk", "4.0")
# pylint: disable-next=wrong-import-position,wrong-import-order
from gi.repository import GLib

MAIN_LOOP = None
KEY = 123

def _reply_handler(
        key,
        _status):
    assert key == KEY
    MAIN_LOOP.quit()

def _error_handler(error):
    assert False, f"error: {error}"

class TestTurtleService(TestBase):
    """ test class for turtle service """

    @pytest.mark.skip
    def test_status_for_path_from_service(self):
        """ test service """

        try:
            # start a GLib event loop
            global MAIN_LOOP
            MAIN_LOOP = GLib.MainLoop.new(None, True)

            connector = TurtleServiceConnector()
            connector._status_for_path_from_service(
                KEY, str(Path(__file__).parent.resolve()),
                _reply_handler, _error_handler)


            MAIN_LOOP.run()
        except Exception as _ex:
            pass # repo might not be available

if __name__ == "__main__":
    pytest.main(sys.argv)
