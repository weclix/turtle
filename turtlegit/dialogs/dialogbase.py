""" dialogbase """
import gi
gi.require_version("Gtk", "4.0")
from gi.repository import Gtk, Gdk


class DialogBase():
    """ dialog base class, implements key event handlers """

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
