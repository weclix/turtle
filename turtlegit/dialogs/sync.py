""" sync dialog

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
import os
import gi
from turtlegit.turtle_app import TurtleApp
from turtlegit.turtle import PullAction
from turtlegit.dialogs import Notification
from turtlegit.dialogs.base import DialogBase, PushBase, PullBase

gi.require_version("Gtk", "4.0")
gi.require_version("Adw", "1")
from gi.repository import Adw
from gi.repository import Gtk, Gio


@Gtk.Template(filename=f"{os.path.dirname(os.path.abspath(__file__))}/ui/sync.ui")
class SyncWindow(Adw.ApplicationWindow, DialogBase, PushBase, PullBase):
    """ commit dialog """
    __gtype_name__ = "SyncWindow"

    sync_button = Gtk.Template.Child()
    pull_settings = Gtk.Template.Child()
    push_settings = Gtk.Template.Child()

    branch = Gtk.Template.Child()
    upstream = Gtk.Template.Child()
    fetch_and_merge = Gtk.Template.Child()
    fetch_and_rebase = Gtk.Template.Child()

    branch_model = Gtk.Template.Child()
    upstream_model = Gtk.Template.Child()
    scrolled_window = Gtk.Template.Child()

    action_push = None

    first_refresh = True
    is_updating = False
    can_push = False

    original_message = ""

    def __init__(self, path):
        Adw.ApplicationWindow.__init__(self)
        DialogBase.__init__(self, path)
        PushBase.__init__(self)
        PullBase.__init__(self)

        self.scrolled_window.set_child(self.push_table)

        self._set_title_repo()

        action_pull = Gio.SimpleAction.new("action-pull", None)
        action_pull.connect("activate", self._button_action_handler)
        self.add_action(action_pull)
        self.action_push = Gio.SimpleAction.new("action-push", None)
        self.action_push.connect("activate", self._button_action_handler)
        self.add_action(self.action_push)
        self._button_action_handler(action_pull, None)

        self.__refresh()

        if self.push_table.model.get_n_items() > 0:
            self._button_action_handler(self.action_push, None)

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

        self.__refresh()

    def __refresh(self):
        self.sync_button.set_sensitive(False)

        self._fill_branch_data()

        branch_name, remote_name = self._get_selected_branch_and_upstream_names()
        self.can_push = self.push_table.update_commits(branch_name, remote_name)

        self.sync_button.set_sensitive(True)

    @Gtk.Template.Callback()
    def _ok_clicked(self, widget):
        label = self.sync_button.get_label()
        if label == "Push":
            if self.can_push:
                self._push()
            else:
                notification = Notification(f"Nothing to push", parent=self)
                notification.set_visible(True)
        else:
            if self.fetch_and_merge.get_active():
                pull_action = PullAction.FETCH_AND_MERGE
            elif self.fetch_and_rebase.get_active():
                pull_action = PullAction.FETCH_AND_REBASE
            self._pull(pull_action=pull_action)

    @Gtk.Template.Callback()
    def _refresh_clicked(self, widget):
        self.__refresh()

    @Gtk.Template.Callback()
    def _branch_changed_handler(self, widget, property):
        self._branch_or_upstream_changed()

    @Gtk.Template.Callback()
    def _upstream_changed_handler(self, widget, property):
        self._branch_or_upstream_changed()


if __name__ == "__main__":
    TurtleApp(SyncWindow).run()
