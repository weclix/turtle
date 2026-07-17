""" log filter

This file is part of Turtle.

Turtle is free software: you can redistribute it and/or modify
it under the terms of the GNU General Public License as published by
the Free Software Foundation, either version 3 of the License, or
(at your option) any later version.

Turtle is distributed in the hope that it will be useful,
but WITHOUT ANY WARRANTY; without even the implied warranty of
MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE. See the
GNU General Public License for more details.

You should have received a copy of the GNU General Public License
along with Turtle. If not, see <https://www.gnu.org/licenses/>. 
"""
import os
import gi
from turtlevcs.dialogs.helper import make_column_checkable
gi.require_version("Gtk", "4.0")
gi.require_version("Adw", "1")
# pylint: disable-next=wrong-import-position,wrong-import-order
from gi.repository import Adw, Gtk, Gio, GObject


class BranchFilterModelEntry(GObject.Object):
    """ an entry in the branch filter model, which represents a single branch """
    branch_name: str
    selected = False

    def __init__(self, name, selected):
        GObject.Object.__init__(self)
        self.branch_name = name
        self.selected = selected

    def set_selected(self, widget):
        """ (de)select branch to be filtered """
        self.selected = widget.get_active()


class BranchSearchFilter(Gtk.Filter):
    """ filter to search for branches """

    filter_string = ""

    def __init__(self):
        Gtk.Filter.__init__(self)

    def do_match(self, item: BranchFilterModelEntry):
        """ filter branch items """
        matching = self.filter_string in item.branch_name

        return matching or not self.filter_string


class BranchFilterListModel(GObject.Object, Gio.ListModel):
    """ branch filter model, contains branches to be filtered """

    items = []

    def __init__(self):
        GObject.Object.__init__(self)

    def do_get_item(self, position):
        """ get item in model """
        if position < len(self.items):
            return self.items[position]
        return None

    def do_get_item_type(self):
        """ get model item type """
        return type(BranchFilterModelEntry)

    def do_get_n_items(self):
        """ get model item list length """
        return len(self.items)

    def add(self, item):
        """ add an item to the model list """
        n_old = len(self.items)
        self.items.append(item)
        n_new = len(self.items)

        self.items_changed(n_old, 0, n_new - n_old)

    def select_all(self, select):
        """ select all items """
        self.items_changed(0, len(self.items), 0)

        for item in self.items:
            item.selected = select

        self.items_changed(0, 0, len(self.items))

    def clear(self):
        """ clear all items """
        n_item = len(self.items)
        self.items.clear()

        self.items_changed(0, n_item, 0)


@Gtk.Template(filename=f"{os.path.dirname(os.path.abspath(__file__))}/ui/log_filter.ui")
class LogFilter(Gtk.Box):
    """ log filter widget """
    __gtype_name__ = "LogFilter"

    selection_model = Gtk.Template.Child()
    hidden_sources = Gtk.Template.Child()
    branch_filter_entry = Gtk.Template.Child()
    branch_filter_view = Gtk.Template.Child()

    remotes_switches = {}
    filter = BranchSearchFilter()
    filter_model = Gtk.FilterListModel()
    branch_model = BranchFilterListModel()

    def __init__(self, remotes, branches, hidden_remotes, hide_local, show_branches):
        Gtk.Box.__init__(self)

        self.select_all_checkbox = make_column_checkable(
            self.branch_filter_view.get_first_child(),
            self._select_all)

        self.filter.filter_string = ""

        # add branches
        self.branch_model.clear()
        self.filter_model.set_filter(self.filter)
        self.filter_model.set_model(self.branch_model)
        for branch in branches:
            self.branch_model.add(BranchFilterModelEntry(branch, branch in show_branches))
        self.selection_model.set_model(self.filter_model)

        # add local
        row = Adw.ActionRow()
        row.set_selectable(False)
        row.set_title("Local")
        row.set_subtitle("Local Branches")

        self.local_switch = Gtk.Switch()
        self.local_switch.set_valign(Gtk.Align.CENTER)
        self.local_switch.set_active(not hide_local)
        row.add_suffix(self.local_switch)

        self.hidden_sources.append(row)

        # add remotes
        for remote in remotes:
            row = Adw.ActionRow()
            row.set_selectable(False)
            row.set_title(remote.name)
            row.set_subtitle(remote.url)

            switch = Gtk.Switch()
            switch.set_valign(Gtk.Align.CENTER)
            switch.set_active(remote.name not in hidden_remotes)
            row.add_suffix(switch)
            self.remotes_switches[remote.name] = switch

            self.hidden_sources.append(row)

    @Gtk.Template.Callback()
    def _column_selected_setup_handler(self, _factory, listitem):
        # TODO enter press will be captured by the checkbutton
        # prevent this so the diff opens on enter press
        checkbox = Gtk.CheckButton()
        listitem.set_child(checkbox)

    @Gtk.Template.Callback()
    def _column_selected_teardown_handler(self, _factory, listitem):
        pass

    @Gtk.Template.Callback()
    def _column_selected_bind_handler(self, _factory, listitem):
        item = listitem.get_item()
        checkbox = listitem.get_child()
        checkbox.set_active(item.selected)
        checkbox.connect("toggled", item.set_selected)

    @Gtk.Template.Callback()
    def _column_branch_setup_handler(self, _factory, listitem):
        box = Gtk.Box()
        box.set_orientation(Gtk.Orientation.HORIZONTAL)
        label = Gtk.Label()
        label.set_halign(Gtk.Align.START)
        label.set_hexpand(True)
        box.append(label)
        listitem.set_child(box)

    @Gtk.Template.Callback()
    def _column_branch_bind_handler(self, _factory, listitem):
        item = listitem.get_item()
        box = listitem.get_child()
        label = box.get_first_child()
        label.set_label(item.branch_name)

    @Gtk.Template.Callback()
    def _column_branch_unbind_handler(self, _factory, listitem):
        item = listitem.get_item()
        box = listitem.get_child()

    @Gtk.Template.Callback()
    def _column_branch_teardown_handler(self, _factory, listitem):
        pass

    @Gtk.Template.Callback()
    def _branch_filter_changed_handler(self, _widget):
        self.filter.filter_string = self.branch_filter_entry.get_text()
        self.filter.emit("changed", Gtk.FilterChange.DIFFERENT)

    def _select_all(self, _gesture, _n_press, _x, _y):
        self.select_all_checkbox.activate()
        self.branch_model.select_all(self.select_all_checkbox.get_active())

    def get_hidden_remotes(self):
        """ get a list of all remotes that have been deselected """
        hidden_remotes = []

        for remote, switch in self.remotes_switches.items():
            if switch.get_active() is False:
                hidden_remotes.append(remote)

        hide_local = not self.local_switch.get_active()

        show_branches = ""
        for branch in self.branch_model:
            if branch.selected:
                show_branches += f"{branch.branch_name},"

        show_branches = show_branches.rstrip(",")

        return hidden_remotes, hide_local, show_branches
