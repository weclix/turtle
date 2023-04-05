""" settings dialog """
import os
import gi
import pygit2
import turtlegit
from turtlegit.turtle_app import TurtleApp

gi.require_version("Gtk", "4.0")
gi.require_version("Adw", "1")
from gi.repository import Adw
from gi.repository import Gtk, Gio


@Gtk.Template(filename=f"{os.path.dirname(os.path.abspath(__file__))}/ui/settings.ui")
class SettingsWindow(Adw.PreferencesWindow):
    """ settings dialog """
    __gtype_name__ = "SettingsWindow"

    git_group = Gtk.Template.Child()
    git_name = Gtk.Template.Child()
    git_mail = Gtk.Template.Child()
    nautilus_show_emblems = Gtk.Template.Child()

    in_repo = False
    repo = None
    settings = None

    def __init__(self, path=None):
        Adw.PreferencesWindow.__init__(self)

        schemas = Gio.Settings.list_schemas()
        if turtlegit.SCHEMA_ID in schemas:
            self.settings = Gio.Settings(schema_id=turtlegit.SCHEMA_ID)

        try:
            if path is not None:
                self.in_repo = True
                self.repo = pygit2.Repository(path)
        except Exception:
            self.in_repo = False

        if self.in_repo:
            self.git_name.set_text(self.repo.default_signature.name)
            self.git_mail.set_text(self.repo.default_signature.email)
        else:
            self.git_group.set_title(
                "Git [disabled, not opened from a repository]")
            self.git_name.set_sensitive(False)
            self.git_mail.set_sensitive(False)

        self._init_settings()

    def _init_settings(self):
        if self.settings:
            self.settings.bind("show-emblems",
                               self.nautilus_show_emblems,
                               "active",
                               Gio.SettingsBindFlags.DEFAULT)


if __name__ == "__main__":
    TurtleApp(SettingsWindow).run()
