""" turtle app """
from sys import argv
import gi
from turtlegit.dialogs.notification import Notification
gi.require_version("Gtk", "4.0")
gi.require_version("Adw", "1")
from gi.repository import Adw
from gi.repository import Gtk


class TurtleApp(Adw.Application):
    """ turtle application """
    window_class = None

    def __init__(self, window_class=None):
        Adw.Application.__init__(self)

        if window_class:
            self.window_class = window_class
        self.connect('activate', self._on_activate)

    def _on_activate(self, app):
        try:
            if len(argv) > 1:
                window = self.window_class(argv[1])
            else:
                # i.e. settings window also accepts no parameter
                window = self.window_class()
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
