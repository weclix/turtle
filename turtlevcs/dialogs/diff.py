""" diff dialog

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
from enum import Enum
import gi
from turtlevcs.turtle_app import TurtleApp
from turtlevcs.dialogs.base import DialogBase, BasedOnBase
from turtlevcs.dialogs.commit_table import CommitTable

gi.require_version("Gtk", "4.0")
gi.require_version("Adw", "1")
from gi.repository import Adw
from gi.repository import Gtk, GObject


@Gtk.Template(filename=f"{os.path.dirname(os.path.abspath(__file__))}/ui/diff.ui")
class DiffWindow(Adw.ApplicationWindow, DialogBase, BasedOnBase):
    """ diff dialog """
    __gtype_name__ = "DiffWindow"
    __gsignals__ = {
        'branch-created': (GObject.SignalFlags.RUN_FIRST, GObject.TYPE_NONE, ()),
    }

    refresh_button = Gtk.Template.Child()
    scolled_window = Gtk.Template.Child()

    # source 1
    head_button = Gtk.Template.Child()
    branch_button = Gtk.Template.Child()
    commit_button = Gtk.Template.Child()
    branch_model = Gtk.Template.Child()

    based_on_row = Gtk.Template.Child()
    head_row = Gtk.Template.Child()
    branch_row = Gtk.Template.Child()
    commit_row = Gtk.Template.Child()
    specific_commit_row = Gtk.Template.Child()
    head_label = Gtk.Template.Child()
    specific_commit_label = Gtk.Template.Child()

    # source 2
    head_button2 = Gtk.Template.Child()
    branch_button2 = Gtk.Template.Child()
    commit_button2 = Gtk.Template.Child()
    branch_model2 = Gtk.Template.Child()

    based_on_row2 = Gtk.Template.Child()
    head_row2 = Gtk.Template.Child()
    branch_row2 = Gtk.Template.Child()
    commit_row2 = Gtk.Template.Child()
    commit_row_button2 = Gtk.Template.Child()
    specific_commit_row2 = Gtk.Template.Child()
    head_label2 = Gtk.Template.Child()
    specific_commit_label2 = Gtk.Template.Child()

    second_source_log = False

    diff_table = None

    def __init__(self, path, commit=None):
        Adw.ApplicationWindow.__init__(self)
        DialogBase.__init__(self, path)
        BasedOnBase.__init__(self)

        self._set_title_repo(prefix="Diff")

        self.diff_table = CommitTable(self.turtle)
        self.diff_table.column_selected.set_visible(False)
        self.scolled_window.set_child(self.diff_table)

        self._based_on_changed_handler(self.head_button)
        self._based_on_changed_handler2(self.head_button2)
        self.__update()

    def _on_cancel_clicked(self):
        self.close()

    def _on_refresh_clicked(self):
        self.__update()

    def _based_on_changed(self, second_source=False):
        if second_source:
            self.specific_commit_row2.set_visible(False)
        else:
            self.specific_commit_row.set_visible(False)
        super()._based_on_changed(second_source)

    def _commit_search_response(self, widget):
        commit = widget.get_selected_commit()
        if self.second_source_log:
            self.commit_row2.set_text(commit.hex)
        else:
            self.commit_row.set_text(commit.hex)
        widget.close()

    def __update(self, quickupdate=False):
        self.refresh_button.set_sensitive(False)

        based_on_valid = True
        based_on_valid2 = True

        self.specific_commit_row.set_visible(False)
        self.specific_commit_row2.set_visible(False)

        if quickupdate is False:
            while self.branch_model.get_n_items() > 0:
                self.branch_model.remove(0)
            branch_list = self.turtle.get_list_of_branches()
            for branch in branch_list:
                self.branch_model.append(branch)

            while self.branch_model2.get_n_items() > 0:
                self.branch_model2.remove(0)
            branch_list = self.turtle.get_list_of_branches()
            for branch in branch_list:
                self.branch_model2.append(branch)

        head_id = self.turtle.get_current_commit_hex()
        self.head_label.set_label(head_id)
        self.head_label2.set_label(head_id)

        based_on_valid = self._is_based_on_valid()
        based_on_valid2 = self._is_based_on_valid(second_source=True)

        if based_on_valid and based_on_valid2:

            revision1 = self._get_base_revision()
            revision2 = self._get_base_revision(second_source=True)
            diff = revision2.tree.diff_to_tree(revision1.tree)

            diff_list = []
            if diff:
                for patch in diff:
                    diff_list.append((
                        patch.delta.status,
                        revision1.hex,
                        revision2.hex,
                        patch.delta.new_file.path,
                        patch.delta.old_file.path))


            self.diff_table.update_model_with_diff([diff_list])

        self.refresh_button.set_sensitive(True)

    @Gtk.Template.Callback()
    def _refresh_clicked(self, widget):
        self._on_refresh_clicked()

    @Gtk.Template.Callback()
    def _based_on_changed_handler(self, widget):
        self._based_on_changed()
        self.__update(quickupdate=True)

    @Gtk.Template.Callback()
    def _based_on_changed_handler2(self, widget):
        self._based_on_changed(second_source=True)
        self.__update(quickupdate=True)

    @Gtk.Template.Callback()
    def _branch_changed_handler(self, widget, property):
        self._based_on_changed()
        self.__update(quickupdate=True)

    @Gtk.Template.Callback()
    def _branch_changed_handler2(self, widget, property):
        self._based_on_changed(second_source=True)
        self.__update(quickupdate=True)

    @Gtk.Template.Callback()
    def _commit_entry_changed_handler(self, widget):
        self.__update(quickupdate=True)

    @Gtk.Template.Callback()
    def _commit_search_button_handler(self, widget):
        self.second_source_log = widget == self.commit_row_button2
        # avoid circular dependency
        from turtlevcs.dialogs.log import LogWindow
        log = LogWindow(self.turtle.repo.workdir, select_button_visible=True)
        log.connect("commit-selected", self._commit_search_response)
        log.set_transient_for(self)
        log.set_modal(True)
        log.set_visible(True)

    # @Gtk.Template.Callback()
    # def _path_entry_changed_handler(self):
    #     pass

    # @Gtk.Template.Callback()
    # def _path_search_button_handler(self):
    #     pass


if __name__ == "__main__":
    TurtleApp(DiffWindow).run()
