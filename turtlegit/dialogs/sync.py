""" commit dialog """
import os
import gi
import pygit2
import turtlegit
from turtlegit.turtle import Turtle
from turtlegit.turtle_app import TurtleApp
from turtlegit.dialogs.dialogbase import DialogBase

gi.require_version("Gtk", "4.0")
gi.require_version("Adw", "1")
from gi.repository import Adw
from gi.repository import Gtk, Gio, GObject


class SyncListModelEntry(GObject.Object):
    """ an entry in the commit mode, which represents a single file """
    selected = False
    path = None
    status = pygit2.GIT_STATUS_CURRENT

    def __init__(self, path, status):
        GObject.Object.__init__(self)
        self.path = path
        self.status = status

    def set_selected(self, widget):
        """ (de)select this file to be committed """
        self.selected = widget.get_active()


class SyncListModel(Gio.ListStore):
    """ commit model, contains files to commit """

    def __init__(self):
        Gio.ListStore.__init__(self)


@Gtk.Template(filename=f"{os.path.dirname(os.path.abspath(__file__))}/ui/sync.ui")
class SyncWindow(Adw.ApplicationWindow, DialogBase):
    """ commit dialog """
    __gtype_name__ = "SyncWindow"

    sync_button = Gtk.Template.Child()
    pull_settings = Gtk.Template.Child()
    push_settings = Gtk.Template.Child()

    branch = Gtk.Template.Child()
    upstream = Gtk.Template.Child()

    branch_model = Gtk.Template.Child()
    upstream_model = Gtk.Template.Child()

    original_message = ""

    def __init__(self, path):
        Adw.ApplicationWindow.__init__(self)
        DialogBase.__init__(self)

        self.turtle = Turtle(path)

        name = self.turtle.get_repo_name()
        self.set_title(f"sync: {name}")

        action_pull = Gio.SimpleAction.new("action-pull", None)
        action_pull.connect("activate", self._button_action_handler)
        self.add_action(action_pull)
        action_push = Gio.SimpleAction.new("action-push", None)
        action_push.connect("activate", self._button_action_handler)
        self.add_action(action_push)
        self._button_action_handler(action_pull, None)

        self.__refresh()

    def _on_cancel_clicked(self):
        self.close()

    def _on_refresh_clicked(self):
        self.__refresh()

    def _button_action_handler(self, action, data):
        if action.get_name() == "action-pull":
            self.sync_button.set_label("Pull")
            self.pull_settings.set_visible(True)
            self.push_settings.set_visible(False)
        elif action.get_name() == "action-push":
            self.sync_button.set_label("Push")
            self.pull_settings.set_visible(False)
            self.push_settings.set_visible(True)

    def __refresh(self):
        self.sync_button.set_sensitive(False)

        self._fill_branch_data()

        branch_name, remote_name = self._get_selected_branch_and_upstream_names()
        self.sync_button.set_sensitive(branch_name and remote_name)

    @Gtk.Template.Callback()
    def _ok_clicked(self, widget):
        self.close()

    @Gtk.Template.Callback()
    def _refresh_clicked(self, widget):
        self.__refresh()

if __name__ == "__main__":
    TurtleApp(SyncWindow).run()
