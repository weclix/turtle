""" dialogbase """
import gi
from turtlegit.dialogs.progress import Progress
gi.require_version("Gtk", "4.0")
from gi.repository import Gtk, Gdk


class DialogBase():
    """ dialog base class, implements key event handlers """
    progress = None

    def __init__(self):
        keycontroller = Gtk.EventControllerKey()
        keycontroller.connect("key-pressed", self._key_press_event)
        keycontroller.connect("key-released", self._key_release_event)
        self.add_controller(keycontroller)

    def _ok_clicked(self, widget):
        pass

    def _cancel_clicked(self, widget):
        pass

    def _refresh_clicked(self, widget):
        pass

    def _key_press_event(self, controller, keyval, keycode, state):
        if keyval == Gdk.KEY_Escape:
            self._on_cancel_clicked()

        if keyval == Gdk.KEY_F5:
            self._on_refresh_clicked()

        if (state & Gdk.ModifierType.CONTROL_MASK
                and keyval == Gdk.KEY_w):
            self._on_cancel_clicked()

        if (state & Gdk.ModifierType.CONTROL_MASK
                and keyval == Gdk.KEY_q):
            self._on_cancel_clicked()

        if (state & Gdk.ModifierType.CONTROL_MASK
                and keyval == Gdk.KEY_r):
            self._on_refresh_clicked()

    def _key_release_event(self, controller, keyval, keycode, state):
        pass

    def _show_progress_window(self, message, function):
        self.progress = Progress(message, function, self)
        self.progress.connect("response", self._on_close_by_progress)
        self.progress.set_visible(True)

    def _set_progress_message(self, message):
        self.progress.set_body(message)

    def _on_close_by_progress(self, widget, response):
        self.close()
