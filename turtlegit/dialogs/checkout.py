""" commit dialog """
import os
import gi
from turtlegit.turtle_app import TurtleApp
from turtlegit.dialogs.base import DialogBase

gi.require_version("Gtk", "4.0")
gi.require_version("Adw", "1")
from gi.repository import Adw
from gi.repository import Gtk


@Gtk.Template(filename=f"{os.path.dirname(os.path.abspath(__file__))}/ui/checkout.ui")
class CheckoutWindow(Adw.ApplicationWindow, DialogBase):
    """ checkout dialog """
    __gtype_name__ = "CheckoutWindow"

    checkout_button = Gtk.Template.Child()

    branch_button = Gtk.Template.Child()
    commit_button = Gtk.Template.Child()
    branch_model = Gtk.Template.Child()

    branch_row = Gtk.Template.Child()
    commit_row = Gtk.Template.Child()
    new_branch_button = Gtk.Template.Child()
    new_branch_entry = Gtk.Template.Child()
    force_button = Gtk.Template.Child()
    override_button = Gtk.Template.Child()

    is_updating = False
    checkout_commit_instead_of_branch = False

    def __init__(self, path):
        Adw.ApplicationWindow.__init__(self)
        DialogBase.__init__(self, path)

        self._branch_checked_handler(self.branch_button)
        self.__update()

    def _on_cancel_clicked(self):
        self.close()

    def _on_refresh_clicked(self):
        self.__update()

    def __update(self, quickupdate=False):
        self.is_updating = True
        self.checkout_button.set_sensitive(False)

        if quickupdate is False:
            while self.branch_model.get_n_items() > 0:
                self.branch_model.remove(0)
            branch_list = self.turtle.get_list_of_branches()
            for branch in branch_list:
                self.branch_model.append(branch)

        new_branch = self.new_branch_button.get_active()
        self.new_branch_entry.set_sensitive(new_branch)
        self.override_button.set_sensitive(new_branch)

        commit_valid = self.branch_button.get_active() or len(self.commit_row.get_text()) > 0
        branch_valid = self.new_branch_button.get_active() is False or len(self.new_branch_entry.get_text()) > 0

        # TODO maybe hide or not allow to checkout current branch / commit

        self.checkout_button.set_sensitive(commit_valid and branch_valid)
        self.is_updating = False

    def __checkout(self):
        self.checkout_commit_instead_of_branch = self.commit_button.get_active()

        self._show_progress_window("Checkout", self._do_checkout)

    def _do_checkout(self):
        message = None
        name = self.branch_row.get_selected_item().get_string()
        if self.checkout_commit_instead_of_branch:
            name = self.commit_row.get_text()

        force = self.force_button.get_active()
        override = False
        new_branch_name = None
        if self.new_branch_button.get_active():
            new_branch_name = self.new_branch_entry.get_text()
            override = self.override_button.get_active()

        try:
            self.turtle.checkout(
                name,
                new_branch_name,
                force,
                override,
                self.checkout_commit_instead_of_branch)
        except Exception as exc:
            message = str(exc)

        if message:
            summary = f"Checkout failed: {message}"
        else:
            checked_out = "commit" if self.checkout_commit_instead_of_branch else "branch"
            summary = f"Successfully checked out {checked_out}."

        self._set_progress_message(summary)

    def _progress_callback(self, message):
        pass

    @Gtk.Template.Callback()
    def _ok_clicked(self, widget):
        self.__checkout()

    @Gtk.Template.Callback()
    def _branch_checked_handler(self, widget):
        is_branch = self.branch_button.get_active()
        self.branch_row.set_visible(is_branch)
        self.commit_row.set_visible(not is_branch)

        self.__update()

    @Gtk.Template.Callback()
    def _entry_changed_handler(self, widget):
        self.__update(quickupdate=True)

    @Gtk.Template.Callback()
    def _commit_search_button_handler(self, widget):
        # TODO search commit dialog
        pass

    @Gtk.Template.Callback()
    def _new_branch_toggled_handler(self, widget):
        self.__update()


if __name__ == "__main__":
    TurtleApp(CheckoutWindow).run()
