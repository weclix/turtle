""" log dialog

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
from datetime import datetime
import math
import gi
from turtlegit.turtle_app import TurtleApp
from turtlegit.dialogs.base import DialogBase, PopoverBase
from turtlegit.dialogs.commit_table import CommitTable
from turtlegit.dialogs import Notification, Question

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
    node = 0
    lines = []
    old_lines = []
    controller = None

    def __init__(self, short_id, hex, message, author, date):
        GObject.Object.__init__(self)
        self.short_id = short_id
        self.hex = hex
        # strip potential newlines from message
        self.message_full = message.strip()
        self.message = self.message_full.split("\n")[0]
        self.author = author
        if date:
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

    def set_lines(self, node, lines, old_lines):
        self.node = node
        self.lines = lines
        self.old_lines = old_lines


# TODO implement GListModel directly
class LogListModel(Gio.ListStore):
    """ push model contains commits to push """
    maximum = 0

    def __init__(self):
        Gio.ListStore.__init__(self)

@Gtk.Template(filename=f"{os.path.dirname(os.path.abspath(__file__))}/ui/log.ui")
class LogWindow(Adw.ApplicationWindow, DialogBase, PopoverBase):
    """ log window """
    __gtype_name__ = "LogWindow"
    __gsignals__ = {
        'commit-selected': (GObject.SignalFlags.RUN_FIRST, GObject.TYPE_NONE, ()),
    }

    select_button = Gtk.Template.Child()
    all_branches_button = Gtk.Template.Child()
    selection_model = Gtk.Template.Child()
    scrolled_window_commits = Gtk.Template.Child()

    commit_table = None

    current_hex = None
    current_branch = None
    branch_dict = {}

    select_mode = False

    model = None

    def __init__(self, path, select_button_visible=False):
        Adw.ApplicationWindow.__init__(self)
        DialogBase.__init__(self, path)
        PopoverBase.__init__(self)

        self.select_button.set_visible(select_button_visible)
        self.select_mode = select_button_visible

        self._add_action("action-checkout-branch", self._checkout_branch_from_popover)
        self._add_action("action-checkout-commit", self._checkout_commit_from_popover)
        self._add_action("action-merge-branch", self._merge_branch_from_popover)
        self._add_action("action-rebase-branch", self._rebase_branch_from_popover)
        self._add_action("action-create-branch-at", self._create_branch_at)
        self._add_action("delete-branch", self._delete_branch)

        name = self.turtle.get_repo_name()
        self.set_title("repo: " + name)

        self.commit_table = CommitTable(self.turtle)
        self.commit_table.column_selected.set_visible(False)
        self.scrolled_window_commits.set_child(self.commit_table)

        self.__refresh()

    def get_selected_commit(self):
        """ get the currently selected commit """
        selected = self.selection_model.get_selected()
        item = self.model.get_item(selected)
        return item

    def _checkout_branch_from_popover(self, widget, data):
        name = data.get_string()
        self.turtle.checkout(name=name)
        self.__refresh()

    def _checkout_commit_from_popover(self, widget, data):
        name = data.get_string()
        self.turtle.checkout(name=name, commit_instead_of_branch=True)
        self.__refresh()

    def _merge_branch_from_popover(self, widget, data):
        # TODO implement merge from log
        name = data.get_string()
        notification = Notification(f"merge from log not implemented yet", parent=self)
        notification.set_visible(True)

    def _rebase_branch_from_popover(self, widget, data):
        # TODO implement rebase from log
        name = data.get_string()
        notification = Notification(f"rebase from log not implemented yet", parent=self)
        notification.set_visible(True)

    def _create_branch_at(self, widget, data):
        # avoid circurlar dependency
        from turtlegit.dialogs.create_branch import CreateWindow
        # TODO implement rebase from log
        name = data.get_string()
        create_branch = CreateWindow(self.turtle.repo.workdir, commit=name)
        create_branch.set_transient_for(self)
        create_branch.set_modal(True)
        create_branch.connect("branch-created", self._create_branch_finished)
        create_branch.set_visible(True)

    def _create_branch_finished(self, widget):
        self.__refresh()

    def _delete_branch(self, widget, data):
        question = Question(
            f"Do you really want to delete the branch {data}?",
            self.__do_delete_branch,
            data=data.get_string(),
            parent=self)
        question.present()

    def __do_delete_branch(self, response, data):
        if response:
            self.turtle.delete_branch(data)
            self.__refresh()

    def _on_cancel_clicked(self):
        self.close()

    def _on_refresh_clicked(self):
        self.__refresh()

    def __refresh(self):
        self.current_hex = self.turtle.get_current_commit_hex()
        self.current_branch = self.turtle.get_current_branch_name()

        self.model = LogListModel()
        self.selection_model.set_model(self.model)

        status, _, _ = self.turtle.get_commit_info(
            show_unversioned=True,
            show_ignored=False,
            amend=False)

        if not self.select_mode:
            entry = LogListModelEntry(
                    short_id=None,
                    hex=None,
                    message="Current working changes",
                    author=None,
                    date=None)
            diff_list = []
            for file in status:
                diff_list.append((
                    status[file],
                    None,
                    None,
                    file,
                    None))
            entry.set_diff([diff_list])
            self.model.append(entry)

        all_branches = self.all_branches_button.get_active()
        commit_list = self.turtle.log(all_branches=all_branches)
        self.branch_dict = self.turtle.get_branch_commit_dictionary()

        revisions = []
        last_lines = []
        color = "#d3b9d3"
        for commit in commit_list:
            entry = LogListModelEntry(
                short_id=commit.short_id,
                hex=commit.hex,
                message=commit.message,
                author=commit.author.name,
                date=commit.commit_time)

            # get commit and file name of diff
            diff = None
            diff_list = []
            parent_hex = None
            if len(commit.parents) > 0:
                # TODO get diff from all parents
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

            # calculate graph data
            parents = []
            for parent in commit.parents:
                parents.append(parent)

            if commit not in revisions:
                revisions.append(commit)

            index = revisions.index(commit)
            next_revisions = revisions[:]

            parents_to_add = []
            for parent in parents:
                if parent not in next_revisions:
                    parents_to_add.append(parent)

            next_revisions[index : index + 1] = parents_to_add

            lines = []
            for i, revision in enumerate(revisions):
                if revision in next_revisions:
                    lines.append((i, next_revisions.index(revision), color))
                elif revision == commit:
                    for parent in parents:
                        lines.append((i, next_revisions.index(parent), color))

            node = (index, "#a9f9d2")

            entry.set_lines(node, lines, last_lines)
            revisions = next_revisions
            last_lines = lines

            if len(entry.lines) > self.model.maximum:
                self.model.maximum = len(entry.lines)

            self.model.append(entry)

        # trigger selection changed handler manually once
        self._log_selection_changed_handler(self.selection_model, 0, None)

    @Gtk.Template.Callback()
    def _all_branches_changed_handler(self, widget):
        self.__refresh()

    @Gtk.Template.Callback()
    def _log_selection_changed_handler(self, selection_model, position, data):
        item = self.get_selected_commit()
        self.commit_table.update_model_with_diff(item.diff)

    @Gtk.Template.Callback()
    def _select_clicked(self, widget):
        self.emit("commit-selected")

    @Gtk.Template.Callback()
    def _refresh_clicked(self, widget):
        self.__refresh()

    @Gtk.Template.Callback()
    def _column_graph_setup_handler(self, factory, listitem):
        area = Gtk.DrawingArea()
        area.set_hexpand(True)
        area.set_vexpand(True)
        listitem.set_child(area)

    @Gtk.Template.Callback()
    def _column_graph_bind_handler(self, factory, listitem):
        item = listitem.get_item()
        area = listitem.get_child()

        def draw_me(area, context, width, height, entry):
            context.set_line_width(2)
            context.set_source_rgba(0, 0, 255)
            try:
                # draw graph lines
                i = 0
                for start, end, _ in entry.old_lines:
                    start_point = start * 20 + 10
                    end_point = end * 20 + 10
                    if start != end:
                        distance = end_point - start_point
                        start_point = start_point + distance / 2
                    context.move_to(start_point, 0)
                    context.line_to(end_point, height / 2)
                    context.stroke()
                    i += 1

                i = 0
                for start, end, _ in entry.lines:
                    start_point = start * 20 + 10
                    end_point = end * 20 + 10
                    if start != end:
                        distance = end_point - start_point
                        end_point = start_point + distance / 2
                    context.move_to(start_point, height / 2)
                    context.line_to(end_point, height)
                    context.stroke()
                    i += 1

                # draw node circle
                context.set_source_rgba(255, 0, 0)
                index, _ = entry.node
                context.arc(index  * 20 + 10, height / 2, 4, 0, 2 * math.pi)
                context.fill()
            except Exception as exc:
                print(f"exc: {str(exc)}")

        area.set_content_width(20 * self.model.maximum)
        area.set_draw_func(draw_me, item)

    @Gtk.Template.Callback()
    def _column_hash_setup_handler(self, factory, listitem):
        label = Gtk.Label()
        listitem.set_child(label)

    @Gtk.Template.Callback()
    def _column_hash_bind_handler(self, factory, listitem):
        item = listitem.get_item()
        if item.short_id:
            label = listitem.get_child()
            if item.hex == self.current_hex:
                label.set_markup(f"<b>{item.short_id}</b>")
            else:
                label.set_label(item.short_id)

    @Gtk.Template.Callback()
    def _column_message_setup_handler(self, factory, listitem):
        super_box = Gtk.Box()
        box = Gtk.Box()
        box.set_orientation(Gtk.Orientation.HORIZONTAL)
        box.set_spacing(4)

        label = Gtk.Label()
        label.set_halign(Gtk.Align.START)
        box.append(label)
        super_box.append(box)

        listitem.set_child(super_box)

    @Gtk.Template.Callback()
    def _column_message_bind_handler(self, factory, listitem):
        item = listitem.get_item()
        super_box = listitem.get_child()
        box = super_box.get_first_child()
        box.set_tooltip_text(item.message_full)

        # remove all childs but the last one (contains the message)
        child = box.get_first_child()
        last_child = box.get_last_child()
        while child and child != last_child:
            box.remove(child)
            child = box.get_first_child()

        message = item.message

        if item.controller:
            super_box.remove_controller(item.controller)
            item.controller = None

        def gesture_pressed_row(gesture, n_press, x, y):
            super_box = gesture.get_widget()

            popover = None
            child = super_box.get_first_child()
            while child:
                if isinstance(child, Gtk.PopoverMenu):
                    popover = child
                    break
                child = child.get_next_sibling()

            self._create_popover(
                super_box,
                [
                    (f"Checkout {item.short_id}", "win.action-checkout-commit", item.hex),
                    (f"Create branch at {item.short_id}", "win.action-create-branch-at", item.hex),
                ],
                popover)

        item.controller = self._add_popover_gesture(super_box, gesture_pressed_row)

        if item.hex in self.branch_dict:
            for branch in self.branch_dict[item.hex]:
                color = "green" if branch == self.current_branch else "red"
                branch_text = f"<span background=\"{color}\">{branch}</span>"
                label_branch = Gtk.Label()
                label_branch.set_markup(branch_text)

                def gesture_pressed_branch(gesture, n_press, x, y):
                    label = gesture.get_widget()
                    current_branch_name = label.get_text()

                    self._create_popover(
                        label,
                        [
                            (f"Checkout {current_branch_name}", "win.action-checkout-branch", current_branch_name),
                            (f"Checkout {item.short_id}", "win.action-checkout-commit", item.hex),
                            (f"Merge {current_branch_name}", "win.action-merge-branch", current_branch_name),
                            (f"Rebase onto {current_branch_name}", "win.action-rebase-branch", current_branch_name),
                            (f"Delete branch {current_branch_name}", "win.delete-branch", current_branch_name),
                        ])

                self._add_popover_gesture(label_branch, gesture_pressed_branch)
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
        if item.author:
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
        if item.date:
            label = listitem.get_child()
            if item.hex == self.current_hex:
                label.set_markup(f"<b>{item.date}</b>")
            else:
                label.set_label(item.date)


if __name__ == "__main__":
    TurtleApp(LogWindow).run()
