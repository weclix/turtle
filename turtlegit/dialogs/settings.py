""" settings dialog """
import os
import gi
import pygit2
gi.require_version("Gtk", "4.0")
from gi.repository import Gtk
gi.require_version("Adw", "1")
from gi.repository import Adw


@Gtk.Template(filename=f"{os.path.dirname(os.path.abspath(__file__))}/ui/settings.ui")
class SettingsWindow(Adw.PreferencesWindow):
  """ settings dialog """
  __gtype_name__ = "SettingsWindow"

  git_group = Gtk.Template.Child()
  git_name = Gtk.Template.Child()
  git_mail = Gtk.Template.Child()

  in_repo = False
  repo = None

  def __init__(self, path=None):
    Adw.PreferencesWindow.__init__(self)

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
      self.git_group.set_title("Git [disabled, not opened from a repository]")
      self.git_name.set_sensitive(False)
      self.git_mail.set_sensitive(False)

def on_activate(app):
  from sys import argv
  from optparse import OptionParser
  parser = OptionParser()
  (options, args) = parser.parse_args(argv)

  window = SettingsWindow(args[1] if len(args) > 1 else None)
  app.add_window(window)
  window.set_visible(True)

if __name__ == "__main__":
  app = Adw.Application()
  app.connect('activate', on_activate)
  app.run()
