""" create dialog """
import os
from enum import Enum
import gi
from turtlegit.turtle_app import TurtleApp
from turtlegit.dialogs.base import DialogBase, BasedOnBase

gi.require_version("Gtk", "4.0")
gi.require_version("Adw", "1")
from gi.repository import Adw
from gi.repository import Gtk


class CreateType(Enum):
    """ enum to specify the create dialog type"""
    BRANCH = 0,
    TAG = 1

@Gtk.Template(filename=f"{os.path.dirname(os.path.abspath(__file__))}/ui/create.ui")
class CreateWindow(Adw.ApplicationWindow, DialogBase, BasedOnBase):
    """ create branch or tag dialog """
    __gtype_name__ = "CreateWindow"

    create_button = Gtk.Template.Child()

    name_entry = Gtk.Template.Child()

    head_button = Gtk.Template.Child()
    branch_button = Gtk.Template.Child()
    commit_button = Gtk.Template.Child()
    branch_model = Gtk.Template.Child()

    head_row = Gtk.Template.Child()
    branch_row = Gtk.Template.Child()
    commit_row = Gtk.Template.Child()
    head_label = Gtk.Template.Child()

    checkout = Gtk.Template.Child()
    force = Gtk.Template.Child()

    type = CreateType.BRANCH

    def __init__(self, path, create_type=CreateType.BRANCH):
        Adw.ApplicationWindow.__init__(self)
        DialogBase.__init__(self, path)
        BasedOnBase.__init__(self)

        self.type = create_type

        if self.type is CreateType.BRANCH:
            self.name_entry.set_title("Branch Name")
        else:
            self.name_entry.set_title("Tag Name")

        self._based_on_changed_handler(self.head_button)
        self.__update()

    def _on_cancel_clicked(self):
        self.close()

    def _on_refresh_clicked(self):
        self.__update()

    def __update(self, quickupdate=False):
        self.create_button.set_sensitive(False)

        if quickupdate is False:
            while self.branch_model.get_n_items() > 0:
                self.branch_model.remove(0)
            branch_list = self.turtle.get_list_of_branches()
            for branch in branch_list:
                self.branch_model.append(branch)

        head_id = self.turtle.get_current_commit_hex()
        self.head_label.set_label(head_id)

        name_valid = len(self.name_entry.get_text()) > 0

        based_on_valid = self._is_based_on_valid()

        self.create_button.set_sensitive(based_on_valid and name_valid)

    def __create(self):
        type_name = "Branch" if self.type else "Tag"
        self._show_progress_window(f"Creating {type_name}", self._do_create)

    def _do_create(self):
        summary = "nothing has been created"
        if self.type is CreateType.BRANCH:
            name = self.name_entry.get_text()
            checkout = self.checkout.get_active()
            self.turtle.create_branch(
                name,
                self.source, self._get_base(),
                checkout,
                self.force.get_active())
            summary = f"branch '{name}' created"
            if checkout:
                summary += " and checked out"
        elif self.type is CreateType.TAG:
            pass # TODO implement create tag

        self._set_progress_message(summary)

    @Gtk.Template.Callback()
    def _ok_clicked(self, widget):
        self.__create()

    @Gtk.Template.Callback()
    def _branch_name_changed(self, widget):
        self.__update()

    @Gtk.Template.Callback()
    def _based_on_changed_handler(self, widget):
        self._based_on_changed()
        self.__update()

    @Gtk.Template.Callback()
    def _commit_entry_changed_handler(self, widget):
        self.__update(quickupdate=True)


if __name__ == "__main__":
    TurtleApp(CreateWindow).run()
