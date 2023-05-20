""" tests for turtle plugin """
import sys
import time
import pytest
import gi
from tests.test_base import TestBase
from turtlegit.turtle_plugin import TurtlePlugin

gi.require_version("Gtk", "4.0")
from gi.repository import Gio, GLib

THREAD_RUNNING = False
MAIN_LOOP = None

def create_menu_item(name, label, tip, icon):
    return None

def create_menu():
    return None

def info_provider_update_complete_invoke(closure, provider, handle, result):
    global THREAD_RUNNING
    THREAD_RUNNING = False

    global MAIN_LOOP
    MAIN_LOOP.quit()

class FileInfoMock():
    """ FileInfoMock """
    path = None
    emblems = []

    def __init__(self, path):
        self.path = Gio.File.new_for_path(path)

    def get_location(self):
        return self.path

    def add_emblem(self, emblem):
        self.emblems.append(emblem)

@pytest.mark.usefixtures("path")
class TestTurtlePlugin(TestBase):
    """ test class for turtle plugin """

    def test_calculate_emblems(self, path):
        """ test creating emblems i.e. for nautilus """
        plugin = TurtlePlugin(
            create_menu_item,
            create_menu,
            info_provider_update_complete_invoke)

        nautilus_file = FileInfoMock(path)
        if not plugin.update_file_info_full(None, None, None, nautilus_file):
            # start a GLib event loop
            global MAIN_LOOP
            MAIN_LOOP = GLib.MainLoop.new(None, True)
            MAIN_LOOP.run()

        emblems = nautilus_file.emblems

if __name__ == "__main__":
    pytest.main(sys.argv)
