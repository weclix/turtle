""" update dialog """
import os
from datetime import datetime
import gi
from turtlegit.turtle import Turtle
from turtlegit.turtle_app import TurtleApp
from turtlegit.dialogs.dialogbase import DialogBase

gi.require_version("Gtk", "4.0")
gi.require_version("Adw", "1")
from gi.repository import Adw
from gi.repository import Gtk, Gio, GObject


@Gtk.Template(filename=f"{os.path.dirname(os.path.abspath(__file__))}/ui/update.ui")
class UpdateWindow(Adw.ApplicationWindow, DialogBase):
    """ update window """
    __gtype_name__ = "UpdateWindow"

    update_button = Gtk.Template.Child()
    branch = Gtk.Template.Child()
    upstream = Gtk.Template.Child()

    branch_model = Gtk.Template.Child()
    upstream_model = Gtk.Template.Child()

    is_updating = False

    branch_name = None
    remote_name = None

    def __init__(self, path):
        Adw.ApplicationWindow.__init__(self)
        DialogBase.__init__(self)

        self.turtle = Turtle(path)

        name = self.turtle.get_repo_name()
        self.set_title("repo: " + name)

        self.__refresh()

    def _on_cancel_clicked(self):
        self.close()

    def _on_refresh_clicked(self):
        self.__refresh()

    def __refresh(self):
        self.is_updating = True
        self.update_button.set_sensitive(False)

        self._fill_branch_data()

        branch_name, remote_name = self._get_selected_branch_and_upstream_names()
        self.update_button.set_sensitive(branch_name and remote_name)
        self.is_updating = False

    def __refresh_commits(self, update_button_disabled=False):
        self.update_button.set_sensitive(False)

        branch_name, remote_name = self._get_selected_branch_and_upstream_names()

        if not update_button_disabled:
            self.update_button.set_sensitive(branch_name and remote_name)

    def __update(self):
        self.branch_name, self.remote_name = self._get_selected_branch_and_upstream_names()

        self._show_progress_window("Updating branch", self._do_update)

    def _do_update(self):
        summary = ""

        try:
            self.turtle.pull(self.branch_name, self.remote_name)
            summary = "Successfully updated branch."
        except Exception as exc:
            summary = f"Update failed: {exc}"

        self._set_progress_message(summary)

    @Gtk.Template.Callback()
    def _ok_clicked(self, widget):
        self.__update()

    @Gtk.Template.Callback()
    def _refresh_clicked(self, widget):
        self.__refresh()

    @Gtk.Template.Callback()
    def _branch_changed_handler(self, widget, property):
        if not self.is_updating:
            self.__refresh_commits()

    @Gtk.Template.Callback()
    def _upstream_changed_handler(self, widget, property):
        if not self.is_updating:
            self.__refresh_commits()


if __name__ == "__main__":
    TurtleApp(UpdateWindow).run()
