""" push dialog """
import os
from datetime import datetime
import gi
from turtlegit.turtle_app import TurtleApp
from turtlegit.dialogs.base import DialogBase
from turtlegit.dialogs.commit_table import CommitTable

gi.require_version("Gtk", "4.0")
gi.require_version("Adw", "1")
from gi.repository import Adw
from gi.repository import Gtk, Gio, GObject, GLib


class LogListModelEntry(GObject.Object):
    """ an entry in the push model, which represents a single commit """
    date = None
    short_id = None
    hex = None
    message = None
    message_full = None
    author = None
    diff = []

    def __init__(self, short_id, hex, message, author, date):
        GObject.Object.__init__(self)
        self.short_id = short_id
        self.hex = hex
        # strip potential newlines from message
        self.message_full = message.strip()
        self.message = self.message_full.split("\n")[0]
        self.author = author
        timestamp = datetime.utcfromtimestamp(date)
        time_diff = datetime.now() - timestamp
        if time_diff.days < 1:
            self.date = timestamp.strftime("%H:%M")
        elif time_diff.days < 7:
            self.date = timestamp.strftime("%a, %H:%M")
        else:
            self.date = timestamp.strftime("%Y-%m-%d")

    def set_diff(self, diff):
        self.diff = diff


# TODO implement GListModel directly
class LogListModel(Gio.ListStore):
    """ push model contains commits to push """

    def __init__(self):
        Gio.ListStore.__init__(self)

@Gtk.Template(filename=f"{os.path.dirname(os.path.abspath(__file__))}/ui/log.ui")
class LogWindow(Adw.ApplicationWindow, DialogBase):
    """ log window """
    __gtype_name__ = "LogWindow"

    selection_model = Gtk.Template.Child()
    scrolled_window_commits = Gtk.Template.Child()

    commit_table = None

    current_hex = None
    current_branch = None
    branch_dict = {}

    def __init__(self, path):
        Adw.ApplicationWindow.__init__(self)
        DialogBase.__init__(self, path)

        action_checkout_branch = Gio.SimpleAction.new("action-checkout-branch", GLib.VariantType.new("s"))
        action_checkout_branch.connect("activate", self._checkout_branch_from_popover)
        self.add_action(action_checkout_branch)

        action_checkout_commit = Gio.SimpleAction.new("action-checkout-commit", GLib.VariantType.new("s"))
        action_checkout_commit.connect("activate", self._checkout_commit_from_popover)
        self.add_action(action_checkout_commit)

        action_merge_branch = Gio.SimpleAction.new("action-merge-branch", GLib.VariantType.new("s"))
        action_merge_branch.connect("activate", self._merge_branch_from_popover)
        self.add_action(action_merge_branch)

        action_merge_branch = Gio.SimpleAction.new("action-rebase-branch", GLib.VariantType.new("s"))
        action_merge_branch.connect("activate", self._rebase_branch_from_popover)
        self.add_action(action_merge_branch)

        name = self.turtle.get_repo_name()
        self.set_title("repo: " + name)

        self.current_hex = self.turtle.get_current_commit_hex()
        self.current_branch = self.turtle.get_current_branch_name()

        self.commit_table = CommitTable(self.turtle)
        self.commit_table.column_selected.set_visible(False)
        self.scrolled_window_commits.set_child(self.commit_table)

        self.__refresh()

    def _checkout_branch_from_popover(self, widget, data):
        name = data.get_string()
        print(f"checkout branch: {name}")

    def _checkout_commit_from_popover(self, widget, data):
        name = data.get_string()
        print(f"checkout commit: {name}")

    def _merge_branch_from_popover(self, widget, data):
        name = data.get_string()
        print(f"merge branch: {name}")

    def _rebase_branch_from_popover(self, widget, data):
        name = data.get_string()
        print(f"rebase branch: {name}")

    def _on_cancel_clicked(self):
        self.close()

    def _on_refresh_clicked(self):
        self.__refresh()

    def __refresh(self):
        self.model = LogListModel()
        self.selection_model.set_model(self.model)

        commit_list = self.turtle.log()
        self.branch_dict = self.turtle.get_branch_commit_dictionary()

        for commit in commit_list:
            entry = LogListModelEntry(
                short_id=commit.short_id,
                hex=commit.hex,
                message=commit.message,
                author=commit.author.name,
                date=commit.commit_time)

            diff = None
            diff_list = []
            parent_hex = None
            if len(commit.parents) > 0:
                parent = commit.parents[0]
                parent_hex = parent.hex
                diff = parent.tree.diff_to_tree(commit.tree)
                diff_list = []
            else:
                # this is the first commit
                diff = commit.tree.diff_to_tree()

            if diff:
                for patch in diff:
                    diff_list.append((
                        patch.delta.status,
                        commit.hex,
                        parent_hex,
                        patch.delta.new_file.path,
                        patch.delta.old_file.path))
                entry.set_diff([diff_list])

            self.model.append(entry)

        # trigger selection changed handler manually once
        self._log_selection_changed_handler(self.selection_model, 0, None)

    @Gtk.Template.Callback()
    def _log_selection_changed_handler(self, selection_model, position, data):
        selected = selection_model.get_selected()

        item = self.model.get_item(selected)
        self.commit_table.update_model_with_diff(item.diff)

    @Gtk.Template.Callback()
    def _refresh_clicked(self, widget):
        self.__refresh()

    @Gtk.Template.Callback()
    def _column_hash_setup_handler(self, factory, listitem):
        label = Gtk.Label()
        listitem.set_child(label)

    @Gtk.Template.Callback()
    def _column_hash_bind_handler(self, factory, listitem):
        item = listitem.get_item()
        label = listitem.get_child()
        if item.hex == self.current_hex:
            label.set_markup(f"<b>{item.short_id}</b>")
        else:
            label.set_label(item.short_id)

    @Gtk.Template.Callback()
    def _column_message_setup_handler(self, factory, listitem):
        box = Gtk.Box()
        box.set_orientation(Gtk.Orientation.HORIZONTAL)
        box.set_spacing(4)

        label = Gtk.Label()
        label.set_halign(Gtk.Align.START)
        box.append(label)

        listitem.set_child(box)

    @Gtk.Template.Callback()
    def _column_message_bind_handler(self, factory, listitem):
        item = listitem.get_item()
        box = listitem.get_child()
        box.set_tooltip_text(item.message_full)

        # remove all childs but the last one (contains the message)
        child = box.get_first_child()
        last_child = box.get_last_child()
        while child and child != last_child:
            box.remove(child)
            child = box.get_first_child()
        message = item.message

        if item.hex in self.branch_dict:
            for branch in self.branch_dict[item.hex]:
                color = "green" if branch == self.current_branch else "red"
                branch_text = f"<span background=\"{color}\">{branch}</span>"
                label_branch = Gtk.Label()
                label_branch.set_markup(branch_text)
                # TODO this is a dummy popover for now
                def _gesture_released(gesture, n_press, x, y):
                    label = gesture.get_widget()
                    popover = Gtk.PopoverMenu()
                    menu = Gio.Menu()
                    current_branch_name = label.get_text()

                    item_checkout_branch = Gio.MenuItem.new(f"Checkout {current_branch_name}", "win.action-checkout-branch")
                    item_checkout_branch.set_attribute_value("target", GLib.Variant("s", current_branch_name))
                    menu.append_item(item_checkout_branch)

                    item_checkout_commit = Gio.MenuItem.new("Checkout commit", "win.action-checkout-commit")
                    item_checkout_commit.set_attribute_value("target", GLib.Variant("s", item.hex))
                    menu.append_item(item_checkout_commit)

                    item_merge_branch = Gio.MenuItem.new(f"Merge {current_branch_name}", "win.action-merge-branch")
                    item_merge_branch.set_attribute_value("target", GLib.Variant("s", current_branch_name))
                    menu.append_item(item_merge_branch)

                    item_rebase_branch = Gio.MenuItem.new(f"Rebase onto {current_branch_name}", "win.action-rebase-branch")
                    item_rebase_branch.set_attribute_value("target", GLib.Variant("s", current_branch_name))
                    menu.append_item(item_rebase_branch)

                    popover.set_menu_model(menu)
                    popover.set_parent(label)
                    popover.popup()
                gesture = Gtk.GestureClick()
                gesture.connect("pressed", _gesture_released)
                gesture.set_button(3)
                label_branch.add_controller(gesture)
                box.prepend(label_branch)

        if item.hex == self.current_hex:
            last_child.set_markup(f"<b>{message}</b>")
        else:
            last_child.set_label(message)

    @Gtk.Template.Callback()
    def _column_author_setup_handler(self, factory, listitem):
        label = Gtk.Label()
        label.set_halign(Gtk.Align.START)
        listitem.set_child(label)

    @Gtk.Template.Callback()
    def _column_author_bind_handler(self, factory, listitem):
        item = listitem.get_item()
        label = listitem.get_child()
        if item.hex == self.current_hex:
            label.set_markup(f"<b>{item.author}</b>")
        else:
            label.set_label(item.author)

    @Gtk.Template.Callback()
    def _column_date_setup_handler(self, factory, listitem):
        label = Gtk.Label()
        listitem.set_child(label)

    @Gtk.Template.Callback()
    def _column_date_bind_handler(self, factory, listitem):
        item = listitem.get_item()
        label = listitem.get_child()
        if item.hex == self.current_hex:
            label.set_markup(f"<b>{item.date}</b>")
        else:
            label.set_label(item.date)


if __name__ == "__main__":
    TurtleApp(LogWindow).run()
