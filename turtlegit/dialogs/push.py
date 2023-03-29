""" push dialog """
import os
from datetime import datetime
import pygit2
import gi
from turtlegit.turtle_app import TurtleApp
from turtlegit.dialogs.notification import Notification
from turtlegit.dialogs.dialogbase import DialogBase

gi.require_version("Gtk", "4.0")
from gi.repository import Gtk, Gio, GObject
gi.require_version("Adw", "1")
from gi.repository import Adw

class PushListModelEntry(GObject.Object):
  """ an entry in the push model, which represents a single commit """
  date = None
  hash = None
  message = None

  def __init__(self, date, hash, message):
    GObject.Object.__init__(self)
    timestamp = datetime.utcfromtimestamp(date)
    time_diff = datetime.now() - timestamp
    if time_diff.days < 1:
      self.date = timestamp.strftime("%H:%M")
    elif time_diff.days < 7:
      self.date = timestamp.strftime("%a, %H:%M")
    else:
      self.date = timestamp.strftime("%Y-%m-%d")
    self.hash = hash
    # strip potential newlines from message
    self.message = message.strip()
    self.message = self.message.split("\n")[0]

class PushListModel(Gio.ListStore):
  """ push model contains commits to push """
  def __init__(self):
    Gio.ListStore.__init__(self)

@Gtk.Template(filename=f"{os.path.dirname(os.path.abspath(__file__))}/ui/push.ui")
class PushWindow(Adw.ApplicationWindow, DialogBase):
  """ push window """
  __gtype_name__ = "PushWindow"

  push_button = Gtk.Template.Child()
  branch = Gtk.Template.Child()
  upstream = Gtk.Template.Child()

  branch_model = Gtk.Template.Child()
  upstream_model = Gtk.Template.Child()
  selection_model = Gtk.Template.Child()

  model = None
  is_updating = False

  def __init__(self, path):
    Adw.ApplicationWindow.__init__(self)
    DialogBase.__init__(self)

    self.repo = pygit2.Repository(path)

    try:
      # TODO is this the best way to find the "repository name"?
      name = self.repo.path
      name = name.removesuffix("/.git/")
      pieces = name.split("/")
      name = pieces[-1]
      self.set_title("repo: " + name)
    except Exception:
      pass

    self.__update()


  def _on_cancel_clicked(self):
    self.close()

  def _on_refresh_clicked(self):
    self.__update()

  def __update(self):
    self.is_updating = True
    self.push_button.set_sensitive(False)

    index = 0
    i = 0
    current_branch_name = self.repo.head.shorthand
    current_branch = self.repo.branches.local[current_branch_name]
    while self.branch_model.get_n_items() > 0:
      self.branch_model.remove(0)
    for branch in self.repo.branches.local:
      if branch == current_branch_name:
        index = i
      self.branch_model.append(branch)
      i += 1

    self.branch.set_selected(index)

    index = 0
    i = 0
    try:
      current_remote = current_branch.upstream.remote_name
    except Exception:
      current_remote = None

    while self.upstream_model.get_n_items() > 0:
      self.upstream_model.remove(0)
    for remote in self.repo.remotes:
      if remote.name == current_remote:
        index = i
      self.upstream_model.append(remote.name)
      i += 1

    self.upstream.set_selected(index)

    self.__update_commits(push_button_disabled=True)

    self.push_button.set_sensitive(True)
    self.is_updating = False

  def __update_commits(self, push_button_disabled=False):
    self.push_button.set_sensitive(False)

    try:
      branch_name = self.branch.get_selected_item().get_string()
    except Exception:
      branch_name = None
    try:
      remote_name = self.upstream.get_selected_item().get_string()
    except Exception:
      remote_name = None

    upstream_name = None
    if remote_name is not None and branch_name is not None:
      upstream_name = remote_name + "/" + branch_name

    branch = self.repo.branches.get(branch_name)

    latest_commit_id = branch.target
    latest_commit = self.repo.revparse_single(latest_commit_id.hex)

    if upstream_name:
      self.model = PushListModel()
      self.selection_model.set_model(self.model)

      walker = self.repo.walk(latest_commit.id, pygit2.GIT_SORT_TIME)
      upstream = self.repo.branches.remote.get(upstream_name)
      if upstream:
        first_commit_id = upstream.target
        first_commit = self.repo.revparse_single(first_commit_id.hex)

        walker.hide(first_commit.id)

        for commit in walker:
          self.model.append(PushListModelEntry(date=commit.commit_time, hash=commit.short_id, message=commit.message))
      else:
        self.model = None
        self.selection_model.set_model(None)

    if not push_button_disabled:
      self.push_button.set_sensitive(True)

  def __push(self):
    summary = "Nothing pushed."

    notification = Notification(summary, self)
    notification.present()
    notification.connect("response", self._on_close)

  def _on_close(self, widget, response):
    self.close()

  @Gtk.Template.Callback()
  def _ok_clicked(self, widget):
    self.__push()

  @Gtk.Template.Callback()
  def _refresh_clicked(self, widget):
    self.__update()

  @Gtk.Template.Callback()
  def _branch_changed_handler(self, widget, property):
    if not self.is_updating:
      self.__update_commits()

  @Gtk.Template.Callback()
  def _upstream_changed_handler(self, widget, property):
    if not self.is_updating:
      self.__update_commits()

  @Gtk.Template.Callback()
  def _column_date_setup_handler(self, factory, listitem):
    label = Gtk.Label()
    listitem.set_child(label)

  @Gtk.Template.Callback()
  def _column_date_bind_handler(self, factory, listitem):
    item = listitem.get_item()
    label = listitem.get_child()
    label.set_label(item.date)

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


def on_activate(app):
  from sys import argv
  from optparse import OptionParser
  parser = OptionParser()
  (options, args) = parser.parse_args(argv)

  if len(args) > 1:
    try:
      window = PushWindow(args[1])
    except Exception as exc:
      error = "Push not possible: " + str(exc)
      window = Notification(error)

    app.add_window(window)
    window.set_visible(True)
  else:
    pass

if __name__ == "__main__":
  TurtleApp(PushWindow).run()
