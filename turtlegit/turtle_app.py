""" turtle app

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
import os
from sys import argv
import gi
from turtlegit.dialogs import Notification
gi.require_version("Gtk", "4.0")
gi.require_version("Adw", "1")
from gi.repository import Adw
from gi.repository import Gtk


class TurtleApp(Adw.Application):
    """ turtle application """
    window_class = None
    parameter = None

    def __init__(self, window_class=None, parameter=None):
        Adw.Application.__init__(self)
        self.parameter = parameter

        if window_class:
            self.window_class = window_class
        self.connect('activate', self._on_activate)

    def _on_activate(self, app):
        try:
            if len(argv) > 1:
                path = argv[1]
            else:
                path = os.getcwd()
            if self.parameter:
                window = self.window_class(path, self.parameter)
            else:
                window = self.window_class(path)
        except Exception as exc:
            error = f"Error in {self.window_class.__name__}:\n" + str(exc)
            window = Notification(error)
            # raise exception for debug purposes
            # raise exc

        if isinstance(window, Gtk.Window):
            app.add_window(window)
            window.set_visible(True)
        elif isinstance(window.window, Gtk.Window):
            # special case for about window
            app.add_window(window.window)
            window.window.set_visible(True)
