import gi
import os
import pygit2

gi.require_version("Gtk", "4.0")
from gi.repository import Gtk, Gdk, GLib, Gio, GObject
gi.require_version("Adw", "1")
from gi.repository import Adw


@Gtk.Template(filename=f"{os.path.dirname(os.path.abspath(__file__))}/ui/settings.ui")
class SettingsWindow(Adw.PreferencesWindow):
  __gtype_name__ = "SettingsWindow"

  git_name = Gtk.Template.Child()
  git_mail = Gtk.Template.Child()
  
  def __init__(self):
    Adw.PreferencesWindow.__init__(self)

    self.gitconfig_toggled_handler(None, False)

  @Gtk.Template.Callback()
  def gitconfig_toggled_handler(self, widget, state):
    self.git_name.set_sensitive(not state)
    self.git_mail.set_sensitive(not state)


def on_activate(app):
  window = SettingsWindow()
  app.add_window(window)
  window.set_visible(True)

if __name__ == "__main__":
  app = Adw.Application()
  app.connect('activate', on_activate)
  app.run()
