""" progress dialog """
import threading
import gi
gi.require_version("Gtk", "4.0")
gi.require_version("Adw", "1")
from gi.repository import Adw, Gtk, GObject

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
            self.function()

        self.running = False

    def _pulse(self):
        if self.running:
            self.progress_bar.pulse()
        else:
            self.progress_bar.set_fraction(1.0)

        return self.running
