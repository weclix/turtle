""" push dialog """
import os
from datetime import datetime
import gi
from turtlegit.turtle_app import TurtleApp
from turtlegit.dialogs.base import DialogBase

gi.require_version("Gtk", "4.0")
gi.require_version("Adw", "1")
from gi.repository import Adw
from gi.repository import Gtk, Gio, GObject


class LogListModelEntry(GObject.Object):
    """ an entry in the push model, which represents a single commit """
    date = None
    hash = None
    message = None
    author = None

    def __init__(self, hash, message, author, date):
        GObject.Object.__init__(self)
        self.hash = hash
        # strip potential newlines from message
        self.message = message.strip()
        self.message = self.message.split("\n")[0]
        self.author = author
        timestamp = datetime.utcfromtimestamp(date)
        time_diff = datetime.now() - timestamp
        if time_diff.days < 1:
            self.date = timestamp.strftime("%H:%M")
        elif time_diff.days < 7:
            self.date = timestamp.strftime("%a, %H:%M")
        else:
            self.date = timestamp.strftime("%Y-%m-%d")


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

    def __init__(self, path):
        Adw.ApplicationWindow.__init__(self)
        DialogBase.__init__(self, path)

        name = self.turtle.get_repo_name()
        self.set_title("repo: " + name)

        self.__refresh()

    def _on_cancel_clicked(self):
        self.close()

    def _on_refresh_clicked(self):
        self.__refresh()

    def __refresh(self):
        self.model = LogListModel()
        self.selection_model.set_model(self.model)

        commit_list = self.turtle.log()

        for commit in commit_list:
            self.model.append(LogListModelEntry(
                hash=commit.short_id,
                message=commit.message,
                author=commit.author.name,
                date=commit.commit_time))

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

    @Gtk.Template.Callback()
    def _column_author_setup_handler(self, factory, listitem):
        label = Gtk.Label()
        label.set_halign(Gtk.Align.START)
        listitem.set_child(label)

    @Gtk.Template.Callback()
    def _column_author_bind_handler(self, factory, listitem):
        item = listitem.get_item()
        label = listitem.get_child()
        label.set_label(item.author)

    @Gtk.Template.Callback()
    def _column_date_setup_handler(self, factory, listitem):
        label = Gtk.Label()
        listitem.set_child(label)

    @Gtk.Template.Callback()
    def _column_date_bind_handler(self, factory, listitem):
        item = listitem.get_item()
        label = listitem.get_child()
        label.set_label(item.date)


if __name__ == "__main__":
    TurtleApp(LogWindow).run()
