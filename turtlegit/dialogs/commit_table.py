""" commit table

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
import subprocess
import tempfile
import gi
import turtlegit

gi.require_version("Gtk", "4.0")
gi.require_version("Adw", "1")
from gi.repository import Adw
from gi.repository import Gtk, Gio, GObject


class CommitListModelEntry(GObject.Object):
    """ an entry in the commit mode, which represents a single file """
    selected = False
    hex = None
    parent_hex = None
    path = None
    status = 0

    def __init__(self, path, status, hex=None, parent_hex=None):
        GObject.Object.__init__(self)
        self.path = path
        self.status = status
        self.hex = hex
        self.parent_hex = parent_hex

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
    is_diff_table = False
    model = CommitListModel()
    selection_model = Gtk.Template.Child()
    column_selected = Gtk.Template.Child()

    def __init__(self, turtle):
        Gtk.ColumnView.__init__(self)

        self.turtle = turtle

        self.selection_model.set_model(self.model)

    def update_model_with_status(self, status):
        """ set the current commits from a status list """
        self.is_diff_table = False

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

        return self.model.get_n_items()

    def update_model_with_diff(self, diff):
        """ set the current commits from a diff list """
        self.is_diff_table = True

        self.model.remove_all()

        if len(diff) > 0:
            for status, hex, parent_hex, new_path, old_path in diff[0]:
                entry = CommitListModelEntry(path=new_path, status=status, hex=hex, parent_hex=parent_hex)
                self.model.append(entry)

    @Gtk.Template.Callback()
    def _listview_activated_handler(self, widget, position):
        temp1 = None
        temp2 = None
        path1 = None
        path2 = None
        try:
            item = self.model.get_item(position)
            if self.is_diff_table and item.hex:
                if item.parent_hex:
                    temp1 = self.turtle.get_file_from_commit(item.parent_hex, item.path)
                    path1 = temp1.name
                else:
                    # TODO find a bette way to do this
                    temp1 = tempfile.NamedTemporaryFile(suffix=f"__-_{item.path}")
                    path1 = temp1.name
                temp2 = self.turtle.get_file_from_commit(item.hex, item.path)
                path2 = temp2.name
            else:
                temp1 = self.turtle.get_file_from_head(item.path)
                path1 = temp1.name
                path2 = self.turtle.get_full_file_path(item.path)

            subprocess.run(["meld", path1, path2], check=False)
        except Exception:
            # TODO show dialog with error
            pass

        if temp1:
            temp1.close()
        if temp2:
            temp2.close()

    @Gtk.Template.Callback()
    def _column_selected_setup_handler(self, factory, listitem):
        # TODO enter press will be captured by the checkbutton
        # prevent this so the diff opens on enter press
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

        status_map = turtlegit.status_map
        if self.is_diff_table and item.hex:
            status_map = turtlegit.delta_status_map

        if item.status in status_map:
            label.set_label(status_map[item.status])
        else:
            # if multiple status bits are set, chose the first one
            for key, status in status_map.items():
                if key > 0 and item.status & key:
                    label.set_label(status)
                    break
