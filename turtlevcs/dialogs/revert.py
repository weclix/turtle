""" revert dialog

This file is part of Turtle.

Turtle is free software: you can redistribute it and/or modify
it under the terms of the GNU General Public License as published by
the Free Software Foundation, either version 3 of the License, or
(at your option) any later version.

Turtle is distributed in the hope that it will be useful,
but WITHOUT ANY WARRANTY; without even the implied warranty of
MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE. See the
GNU General Public License for more details.

You should have received a copy of the GNU General Public License
along with Turtle. If not, see <https://www.gnu.org/licenses/>. 
"""
import os
import sys
import gi
import pygit2
from turtlevcs.turtle_app import TurtleApp
from turtlevcs.dialogs import Notification
from turtlevcs.dialogs.base import DialogBase
from turtlevcs.dialogs.add import AddWindow

gi.require_version("Gtk", "4.0")
gi.require_version("Adw", "1")
from gi.repository import Adw
from gi.repository import Gtk



class RevertFileDialog(Notification, DialogBase):
    """ revert file dialog """
    def __init__(self, path):
        Notification.__init__(self, "", title="Reverted")
        DialogBase.__init__(self, path)

        file = self.turtle.get_relative_file_path(path)

        if self.turtle.can_be_reverted(file):
            try:
                file = self.turtle.get_relative_file_path(path)
                self.turtle.revert(file)

                self.set_body(f"File '{file}' reverted")
            except Exception as ex:
                self.set_title("Revert Failed")
                self.set_body(f"Revert of file '{file}' has failed: {str(ex)}")

        else:
            self.set_title("Revert Failed")
            self.set_body(f"Cannot revert file '{file}'")


if __name__ == "__main__":
    args = sys.argv
    is_file = False

    if len(args) > 1:
        path = args[1]
        if os.path.isfile(path):
            is_file = True

    # we can just reuse the AddWindow, which also supports reverting
    if is_file:
        TurtleApp(RevertFileDialog).run()
    else:
        TurtleApp(AddWindow, parameter=True).run()
