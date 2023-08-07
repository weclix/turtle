""" stage dialog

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
import subprocess
import pygit2
import gi
from turtlevcs import get_settings
from turtlevcs.turtle_app import TurtleApp
from turtlevcs.dialogs import Notification, Question
from turtlevcs.dialogs.base import DialogBase

gi.require_version("Gtk", "4.0")
gi.require_version("Adw", "1")
from gi.repository import Adw
from gi.repository import Gtk, Gio

SETTINGS = None

def can_be_staged(turtle, path):
    """ checks if a file can actually be staged """

    if os.path.exists(path):
        status, _ = turtle.get_commit_info(False, False)

        file = turtle.get_relative_file_path(path)

        if file in status:
            if status[file] == pygit2.GIT_STATUS_WT_MODIFIED:
                return

    raise Exception(f"The file '{file}' cannot be staged.")

class StageDialog(Notification, DialogBase):
    """ add file dialog """
    app = None

    def __init__(self, path, parent=None):
        Notification.__init__(self, "", title="Stage", parent=parent)
        DialogBase.__init__(self, path)

        can_be_staged(self.turtle, path)

        checkbox = Gtk.CheckButton()
        checkbox.set_label("Show this dialog next time")
        SETTINGS.bind("show-stage-info",
                           checkbox,
                           "active",
                           Gio.SettingsBindFlags.DEFAULT)
        self.set_extra_child(checkbox)
        self.set_body(
            "Staging will be done by meld.\n"
            "You can merge the chunks you want to stage to the right file.\n\n"
            "After meld is closed, you will be asked if you want to stage the file you saved.")

        self.connect("response", self._on_response)

    def _on_response(self, _dialog, _response):
        parent = self.get_parent()
        confirm = StageConfirmDialog(self.path, parent=parent)
        self._show_new_window(confirm)

class StageConfirmDialog(Question, DialogBase):
    """ add file dialog """
    file_path = None

    def __init__(self, path, parent=None):
        Question.__init__(self, "Stage", callback=self._on_response, parent=parent)
        DialogBase.__init__(self, path)

        can_be_staged(self.turtle, path)

        file = self.turtle.get_relative_file_path(path)
        self.file_path = self.turtle.get_file_from_current_index(file, "STAGED")

        if self.file_path is not None:
            subprocess.run(["meld", path, self.file_path.name], check=False)
            self.set_body(f"Do you want to stage '{file}' as saved?")
        else:
            raise Exception("Index not valid")

    def _on_response(self, _dialog, response):
        if response == "yes":
            title = "Staged"
            message = "File has been staged."
            try:
                file = self.turtle.get_relative_file_path(self.path)
                self.turtle.stage_file_as_index(self.file_path.name, file)
            except Exception as ex:
                title = "Failed"
                message = str(ex)

            notification = Notification(message, title=title, parent=self.get_transient_for())
            self._show_new_window(notification)

        try:
            parent = self.get_transient_for()
            parent.update()
        except Exception as _ex:
            pass

if __name__ == "__main__":
    SETTINGS = get_settings()
    show_stage_info = SETTINGS.get_boolean("show-stage-info")

    TurtleApp(StageDialog if show_stage_info else StageConfirmDialog).run()
