""" about dialog """
import gi
import turtlegit
from turtlegit.turtle_app import TurtleApp
gi.require_version("Gtk", "4.0")
gi.require_version("Adw", "1")
from gi.repository import Adw
from gi.repository import Gtk


class About():
    """ about dialog """
    window = None

    def __init__(self, path=None):
        self.window = Adw.AboutWindow()

        authors = ["Philipp Unger"]

        self.window.set_application_name("TurtleGit")
        self.window.set_version(turtlegit.get_full_version())
        self.window.set_developers(authors)
        self.window.set_artists(authors)
        self.window.set_application_icon("")
        self.window.set_license_type(Gtk.License.GPL_3_0)
        self.window.set_application_icon("turtlegit")

if __name__ == "__main__":
    TurtleApp(About).run()
