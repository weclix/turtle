""" commit dialog """
import os
import gi
import pygit2
import subprocess
import turtlegit
from turtlegit.turtle_app import TurtleApp
from turtlegit.dialogs import Question
from turtlegit.dialogs.base import DialogBase

gi.require_version("Gtk", "4.0")
gi.require_version("Adw", "1")
from gi.repository import Adw
from gi.repository import Gtk, Gio, GObject


class CommitListModelEntry(GObject.Object):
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


class CommitListModel(Gio.ListStore):
    """ commit model, contains files to commit """

    def __init__(self):
        Gio.ListStore.__init__(self)


@Gtk.Template(filename=f"{os.path.dirname(os.path.abspath(__file__))}/ui/commit.ui")
class CommitWindow(Adw.ApplicationWindow, DialogBase):
    """ commit dialog """
    __gtype_name__ = "CommitWindow"

    commit_button = Gtk.Template.Child()
    amend = Gtk.Template.Child()
    message = Gtk.Template.Child()
    show_unversioned = Gtk.Template.Child()
    show_ignored = Gtk.Template.Child()
    listview = Gtk.Template.Child()
    selection_model = Gtk.Template.Child()

    original_message = ""

    def __init__(self, path):
        Adw.ApplicationWindow.__init__(self)
        DialogBase.__init__(self, path)

        self.__update()

    def _on_cancel_clicked(self):
        self.close()

    def _on_refresh_clicked(self):
        self.__update()

    def __update(self, amend_changed=False):
        self.commit_button.set_sensitive(False)

        amend = self.amend.get_active()

        status, branch_name, amend_message = self.turtle.get_commit_info(
            show_unversioned=self.show_unversioned.get_active(),
            show_ignored=self.show_ignored.get_active(),
            amend=amend
        )

        self.set_title("branch: " + branch_name)

        if amend_changed:
            if amend:
                self.original_message = self.message.get_text()
                self.message.set_text(amend_message.strip())
            else:
                self.message.set_text(self.original_message)

        self.model = CommitListModel()
        self.selection_model.set_model(self.model)

        for file in status:
            self.model.append(CommitListModelEntry(
                path=file, status=status[file]))

        self.commit_button.set_sensitive(True)

    def __commit(self, response=True):
        if response:
            self._show_progress_window("Committing", self._do_commit)

    def _do_commit(self):
        message = self.message.get_text()
        amend = self.amend.get_active()
        files = []

        count = self.model.get_n_items()
        i = 0
        while i < count:
            item = self.model.get_item(i)
            i += 1
            if item.selected:
                files.append(item.path)

        total = self.turtle.commit(message, amend, files)

        if total > 0:
            summary = f"{total} file(s) committed."
        elif total < 0:
            summary = "Commit failed."
        else:
            summary = "No files committed."

        self._set_progress_message(summary)

    @Gtk.Template.Callback()
    def _ok_clicked(self, widget):
        if len(self.message.get_text()) == 0:
            question = Question(
                "Empty commit message. Do you want to continue?", self.__commit, self)
            question.present()
        else:
            self.__commit()

    @Gtk.Template.Callback()
    def _refresh_clicked(self, widget):
        self.__update()

    @Gtk.Template.Callback()
    def _amend_toggle_handler(self, widget, state):
        self.__update(amend_changed=True)

    @Gtk.Template.Callback()
    def _show_unversioned_toggle_handler(self, widget, state):
        self.__update()

    @Gtk.Template.Callback()
    def _show_ignored_toggle_handler(self, widget, state):
        self.__update()

    @Gtk.Template.Callback()
    def _listview_activated_handler(self, widget, position):
        item = self.model.get_item(position)
        temp = self.turtle.get_file_from_head(item.path)
        subprocess.run(["meld", temp.name, self.turtle.get_full_file_path(item.path)], check=False)
        temp.close()

    @Gtk.Template.Callback()
    def _column_selected_setup_handler(self, factory, listitem):
        checkbox = Gtk.CheckButton()
        listitem.set_child(checkbox)

    @Gtk.Template.Callback()
    def _column_selected_bind_handler(self, factory, listitem):
        item = listitem.get_item()
        checkbox = listitem.get_child()
        checkbox.set_active(item.selected)
        checkbox.connect("toggled", item.set_selected)

    @Gtk.Template.Callback()
    def _column_path_setup_handler(self, factory, listitem):
        label = Gtk.Label()
        label.set_halign(Gtk.Align.START)
        listitem.set_child(label)

    @Gtk.Template.Callback()
    def _column_path_bind_handler(self, factory, listitem):
        item = listitem.get_item()
        label = listitem.get_child()
        label.set_label(item.path)

    @Gtk.Template.Callback()
    def _column_status_setup_handler(self, factory, listitem):
        label = Gtk.Label()
        listitem.set_child(label)

    @Gtk.Template.Callback()
    def _column_status_bind_handler(self, factory, listitem):
        item = listitem.get_item()
        label = listitem.get_child()
        if item.status in turtlegit.status_map:
            label.set_label(turtlegit.status_map[item.status])
        else:
            # if multiple status bits are set, chose the first one
            for key, status in turtlegit.status_map.items():
                if key > 0 and item.status & key:
                    label.set_label(status)
                    break


if __name__ == "__main__":
    TurtleApp(CommitWindow).run()
