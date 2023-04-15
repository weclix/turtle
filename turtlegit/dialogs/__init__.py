""" dialogs module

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
import sys
import threading
import gi
gi.require_version("Gtk", "4.0")
gi.require_version("Adw", "1")
from gi.repository import Adw, Gtk, GObject


class Notification(Adw.MessageDialog):
    """ notification dialog, shows a message and has an ok button """

    def __init__(self, message, parent=None):
        Adw.MessageDialog.__init__(self, transient_for=parent)

        self.set_body(message)
        self.add_response("ok", "Ok")


class Progress(Adw.MessageDialog, threading.Thread):
    """ progress dialog, runs a function in a thread and shows its progress """
    function = None
    running = False
    progress_bar = None

    def __init__(self, message, function, parent=None):
        Adw.MessageDialog.__init__(self, transient_for=parent)
        threading.Thread.__init__(self, target=self._thread_function)

        self.set_body(message)
        self.progress_bar = Gtk.ProgressBar()
        self.progress_bar.pulse()
        self.set_extra_child(self.progress_bar)
        self.add_response("yes", "Ok")
        self.set_response_enabled("yes", False)

        self.function = function
        self.start()

    def run(self):
        threading.Thread.run(self)

        self.set_response_enabled("yes", True)

    def _thread_function(self):
        self.running = True
        GObject.timeout_add(100, self._pulse)
        if self.function:
            try:
                self.function()
            except Exception as exc:
                self.set_body(f"error: {str(exc)}")

        self.running = False

    def _pulse(self):
        if self.running:
            self.progress_bar.pulse()
        else:
            self.progress_bar.set_fraction(1.0)

        return self.running


class Question(Adw.MessageDialog):
    """ question dialog, shows a question and has yes, no buttons """
    callback = None
    data = None

    def __init__(self, message, callback, data=None, parent=None):
        Adw.MessageDialog.__init__(self, transient_for=parent)
        self.callback = callback
        self.data = data

        self.set_body(message)
        self.add_response("yes", "Yes")
        self.add_response("no", "No")
        self.connect("response", self._on_response)

    def _on_response(self, widget, response):
        confirm = response == "yes"
        if self.callback:
            if self.data:
                self.callback(confirm, self.data)
            else:
                self.callback(confirm)

class MultilineInput(Adw.MessageDialog):
    """ input dialog to enter multiline texts and has ok, cancel buttons """
    callback = None

    def __init__(self, message, callback, parent=None):
        Adw.MessageDialog.__init__(self, transient_for=parent)
        self.callback = callback

        self.set_body("Enter multiline message:")
        scrolled = Gtk.ScrolledWindow()
        text_view = Gtk.TextView()
        text_view.get_buffer().set_text(message)
        scrolled.set_child(text_view)
        scrolled.set_size_request(300, 100)
        self.set_extra_child(scrolled)
        self.add_response("ok", "Ok")
        self.add_response("cancel", "Cancel")
        self.connect("response", self._on_response)

    def _on_response(self, widget, response):
        confirm = response == "ok"
        if self.callback:
            buffer = widget.get_extra_child().get_child().get_buffer()
            start, end = buffer.get_bounds() 
            new_message = buffer.get_text(start, end, False)
            self.callback(confirm, new_message)


def _on_activate(app):
    args = sys.argv

    if len(args) > 1:
        notification = Notification(args[1])
        app.add_window(notification)
        notification.set_visible(True)


if __name__ == "__main__":
    app = Adw.Application()
    app.connect('activate', _on_activate)
    app.run()
