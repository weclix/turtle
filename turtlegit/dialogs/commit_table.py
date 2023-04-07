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


@Gtk.Template(filename=f"{os.path.dirname(os.path.abspath(__file__))}/ui/commit_table.ui")
class CommitTable(Gtk.ColumnView):
    """ commit dialog """
    __gtype_name__ = "CommitTable"

    turtle = None
    model = CommitListModel()
    selection_model = Gtk.Template.Child()
    column_selected = Gtk.Template.Child()

    def __init__(self, turtle):
        Gtk.ColumnView.__init__(self)

        self.turtle = turtle

        self.selection_model.set_model(self.model)

    def update_model_with_status(self, status):
        """ set the current commits from a status list """
        old_model = self.model
        self.model = CommitListModel()
        self.selection_model.set_model(self.model)

        for file in status:
            entry = CommitListModelEntry(path=file, status=status[file])
            # find_with_equal_func is currently broken
            # see https://gitlab.gnome.org/GNOME/pygobject/-/issues/493
            old = None
            count = old_model.get_n_items()
            i = 0
            while i < count:
                old = old_model.get_item(i)
                if old.path == entry.path:
                    break
                i += 1
            if i < count:
                entry.selected = old.selected

            self.model.append(entry)

    def update_model_with_diff(self, diff):
        """ set the current commits from a diff list """
        self.model.remove_all()

        if len(diff) > 0:
            for status, new_path, old_path in diff[0]:
                entry = CommitListModelEntry(path=new_path, status=status)
                self.model.append(entry)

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
