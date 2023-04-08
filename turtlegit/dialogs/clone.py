""" commit dialog """
import os
import gi
from turtlegit.turtle_app import TurtleApp
from turtlegit.dialogs.base import DialogBase

gi.require_version("Gtk", "4.0")
gi.require_version("Adw", "1")
from gi.repository import Adw
from gi.repository import Gtk


@Gtk.Template(filename=f"{os.path.dirname(os.path.abspath(__file__))}/ui/clone.ui")
class CloneWindow(Adw.ApplicationWindow, DialogBase):
    """ clone dialog """
    __gtype_name__ = "CloneWindow"

    clone_button = Gtk.Template.Child()


    def __init__(self, path):
        Adw.ApplicationWindow.__init__(self)
        DialogBase.__init__(self, path, no_turtle=True)

        self.__update()

    def _on_cancel_clicked(self):
        self.close()

    def _on_refresh_clicked(self):
        self.__update()

    def __update(self, amend_changed=False):
        self.clone_button.set_sensitive(False)

        self.clone_button.set_sensitive(True)

    def __clone(self):
        self._show_progress_window("Committing", self._do_clone)

    def _do_clone(self):
        total = 0
        if total > 0:
            summary = f"{total} file(s) committed."
        elif total < 0:
            summary = "Commit failed."
        else:
            summary = "No files committed."

        self._set_progress_message(summary)

    @Gtk.Template.Callback()
    def _ok_clicked(self, widget):
        self.__clone()

    @Gtk.Template.Callback()
    def _refresh_clicked(self, widget):
        self.__update()


if __name__ == "__main__":
    TurtleApp(CloneWindow).run()
