""" about dialog """
import gi
gi.require_version("Gtk", "4.0")
from gi.repository import Gtk
gi.require_version("Adw", "1")
from gi.repository import Adw


class About():
  """ about dialog """
  window = None

  def __init__(self):
    self.window = Adw.AboutWindow()

    authors = [ "Philipp Unger" ]

    self.window.set_application_name("TurtleGit")
    self.window.set_developers(authors)
    self.window.set_application_icon("")
    self.window.set_license_type(Gtk.License.GPL_3_0)

def on_activate(app):
  about = About()
  window = about.window
  app.add_window(window)
  window.set_visible(True)

if __name__ == "__main__":
  app = Adw.Application()
  app.connect('activate', on_activate)
  app.run()