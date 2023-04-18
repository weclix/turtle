""" about dialog

This file is part of TurtleGit.

TurtleGit is free software: you can redistribute it and/or modify
it under the terms of the GNU General Public License as published by
the Free Software Foundation, either version 3 of the License, or
(at your option) any later version.

TurtleGit is distributed in the hope that it will be useful,
but WITHOUT ANY WARRANTY; without even the implied warranty of
MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE. See the
GNU General Public License for more details.

You should have received a copy of the GNU General Public License
along with TurtleGit. If not, see <https://www.gnu.org/licenses/>. 
"""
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
        self.window.set_application_icon("de.philippun1.turtlegit")

if __name__ == "__main__":
    TurtleApp(About).run()
