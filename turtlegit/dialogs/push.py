""" push dialog """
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


class PushListModelEntry(GObject.Object):
    """ an entry in the push model, which represents a single commit """
    date = None
    hash = None
    message = None

    def __init__(self, date, hash, message):
        GObject.Object.__init__(self)
        timestamp = datetime.utcfromtimestamp(date)
        time_diff = datetime.now() - timestamp
        if time_diff.days < 1:
            self.date = timestamp.strftime("%H:%M")
        elif time_diff.days < 7:
            self.date = timestamp.strftime("%a, %H:%M")
        else:
            self.date = timestamp.strftime("%Y-%m-%d")
        self.hash = hash
        # strip potential newlines from message
        self.message = message.strip()
        self.message = self.message.split("\n")[0]


class PushListModel(Gio.ListStore):
    """ push model contains commits to push """

    def __init__(self):
        Gio.ListStore.__init__(self)


@Gtk.Template(filename=f"{os.path.dirname(os.path.abspath(__file__))}/ui/push.ui")
class PushWindow(Adw.ApplicationWindow, DialogBase):
    """ push window """
    __gtype_name__ = "PushWindow"

    push_button = Gtk.Template.Child()
    branch = Gtk.Template.Child()
    upstream = Gtk.Template.Child()

    branch_model = Gtk.Template.Child()
    upstream_model = Gtk.Template.Child()
    selection_model = Gtk.Template.Child()

    model = None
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
        self.push_button.set_sensitive(False)

        self._fill_branch_data()

        self.__update_commits(push_button_disabled=True)

        branch_name, remote_name = self._get_selected_branch_and_upstream_names()
        self.push_button.set_sensitive(branch_name and remote_name)
        self.is_updating = False

    def __update_commits(self, push_button_disabled=False):
        self.push_button.set_sensitive(False)

        self.model = PushListModel()
        self.selection_model.set_model(self.model)

        branch_name, remote_name = self._get_selected_branch_and_upstream_names()

        commit_list = self.turtle.get_commits_for_push(
            branch_name=branch_name, remote_name=remote_name)

        for commit in commit_list:
            self.model.append(PushListModelEntry(
                date=commit.commit_time, hash=commit.short_id, message=commit.message))

        if not push_button_disabled:
            self.push_button.set_sensitive(branch_name and remote_name)

    def __push(self):
        try:
            self.branch_name = self.branch.get_selected_item().get_string()
        except Exception:
            self.branch_name = None
        try:
            self.remote_name = self.upstream.get_selected_item().get_string()
        except Exception:
            self.remote_name = None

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
            self.__update_commits()

    @Gtk.Template.Callback()
    def _upstream_changed_handler(self, widget, property):
        if not self.is_updating:
            self.__update_commits()

    @Gtk.Template.Callback()
    def _column_date_setup_handler(self, factory, listitem):
        label = Gtk.Label()
        listitem.set_child(label)

    @Gtk.Template.Callback()
    def _column_date_bind_handler(self, factory, listitem):
        item = listitem.get_item()
        label = listitem.get_child()
        label.set_label(item.date)

    @Gtk.Template.Callback()
    def _column_hash_setup_handler(self, factory, listitem):
        label = Gtk.Label()
        listitem.set_child(label)

    @Gtk.Template.Callback()
    def _column_hash_bind_handler(self, factory, listitem):
        item = listitem.get_item()
        label = listitem.get_child()
        label.set_label(item.hash)

    @Gtk.Template.Callback()
    def _column_message_setup_handler(self, factory, listitem):
        label = Gtk.Label()
        label.set_halign(Gtk.Align.START)
        listitem.set_child(label)

    @Gtk.Template.Callback()
    def _column_message_bind_handler(self, factory, listitem):
        item = listitem.get_item()
        label = listitem.get_child()
        label.set_label(item.message)


if __name__ == "__main__":
    TurtleApp(PushWindow).run()
