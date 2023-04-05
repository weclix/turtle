""" push dialog """
import os
import gi
from turtlegit.turtle import Turtle
from turtlegit.turtle_app import TurtleApp
from turtlegit.dialogs.dialogbase import DialogBase
from turtlegit.dialogs.push_table import PushTable

gi.require_version("Gtk", "4.0")
gi.require_version("Adw", "1")
from gi.repository import Adw
from gi.repository import Gtk


@Gtk.Template(filename=f"{os.path.dirname(os.path.abspath(__file__))}/ui/push.ui")
class PushWindow(Adw.ApplicationWindow, DialogBase):
    """ push window """
    __gtype_name__ = "PushWindow"

    push_button = Gtk.Template.Child()
    branch = Gtk.Template.Child()
    upstream = Gtk.Template.Child()

    branch_model = Gtk.Template.Child()
    upstream_model = Gtk.Template.Child()
    content_box = Gtk.Template.Child()

    model = None
    is_updating = False

    branch_name = None
    remote_name = None
    push_table = None

    def __init__(self, path):
        Adw.ApplicationWindow.__init__(self)
        DialogBase.__init__(self)

        self.turtle = Turtle(path)
        self.push_table = PushTable(self.turtle)
        self.content_box.append(self.push_table)

        name = self.turtle.get_repo_name()
        self.set_title("repo: " + name)

        self.__refresh()

    def _on_cancel_clicked(self):
        self.close()

    def _on_refresh_clicked(self):
        self.__refresh()

    def __refresh(self):
        self.is_updating = True
        self.push_button.set_sensitive(False)

        self._fill_branch_data()

        branch_name, remote_name = self._get_selected_branch_and_upstream_names()
        valid = self.push_table.update_commits(branch_name, remote_name)
        self.push_button.set_sensitive(valid)

        self.push_button.set_sensitive(branch_name and remote_name)
        self.is_updating = False


    def __push(self):
        self.branch_name, self.remote_name = self._get_selected_branch_and_upstream_names()

        self._show_progress_window("Pushing branch", self._do_push)

    def _do_push(self):
        self.turtle.push(self.branch_name, self.remote_name, self._result_callback)

    def _result_callback(self, message):

        if message:
            summary = f"Push failed: {message}"
        else:
            summary = "Successfully pushed branch."

        self._set_progress_message(summary)

    @Gtk.Template.Callback()
    def _ok_clicked(self, widget):
        self.__push()

    @Gtk.Template.Callback()
    def _refresh_clicked(self, widget):
        self.__refresh()

    @Gtk.Template.Callback()
    def _branch_changed_handler(self, widget, property):
        if not self.is_updating:
            branch_name, remote_name = self._get_selected_branch_and_upstream_names()
            self.push_table.update_commits(branch_name, remote_name)

    @Gtk.Template.Callback()
    def _upstream_changed_handler(self, widget, property):
        if not self.is_updating:
            branch_name, remote_name = self._get_selected_branch_and_upstream_names()
            self.push_table.update_commits(branch_name, remote_name)


if __name__ == "__main__":
    TurtleApp(PushWindow).run()
