import gi
import os
import pygit2

gi.require_version("Gtk", "4.0")
from gi.repository import Gtk, Gdk, GLib, Gio, GObject
gi.require_version("Adw", "1")
from gi.repository import Adw

import turtlegit
from turtlegit.dialogs.question import Question
from turtlegit.dialogs.notification import Notification
from turtlegit.dialogs.dialogbase import DialogBase

status_map = {
  pygit2.GIT_STATUS_CURRENT: "current",
  pygit2.GIT_STATUS_INDEX_NEW: "new",
  pygit2.GIT_STATUS_INDEX_MODIFIED: "modified",
  pygit2.GIT_STATUS_INDEX_DELETED: "deleted",
  pygit2.GIT_STATUS_INDEX_RENAMED: "renamed",
  pygit2.GIT_STATUS_INDEX_TYPECHANGE: "typechange",
  pygit2.GIT_STATUS_WT_NEW: "new",
  pygit2.GIT_STATUS_WT_MODIFIED: "modified",
  pygit2.GIT_STATUS_WT_DELETED: "deleted",
  pygit2.GIT_STATUS_WT_TYPECHANGE: "typechange",
  pygit2.GIT_STATUS_WT_RENAMED: "renamed",
  pygit2.GIT_STATUS_WT_UNREADABLE: "unreadable",
  pygit2.GIT_STATUS_IGNORED: "ignored",
  pygit2.GIT_STATUS_CONFLICTED: "conflicted",
}

class CommitListModelEntry(GObject.Object):
  selected = False
  path = None
  status = pygit2.GIT_STATUS_CURRENT

  def __init__(self, path, status):
    GObject.Object.__init__(self)
    self.path = path
    self.status = status
  
  def set_selected(self, widget):
    self.selected = widget.get_active()

class CommitListModel(Gio.ListStore):
  data = None

  def __init__(self, data):
    Gio.ListStore.__init__(self)

    # self.data = data

@Gtk.Template(filename=f"{os.path.dirname(os.path.abspath(__file__))}/ui/commit.ui")
class CommitWindow(Adw.ApplicationWindow, DialogBase):
  __gtype_name__ = "CommitWindow"

  commit_button = Gtk.Template.Child()
  amend = Gtk.Template.Child()
  message = Gtk.Template.Child()
  show_unversioned = Gtk.Template.Child()
  show_ignored = Gtk.Template.Child()
  listview = Gtk.Template.Child()
  selection_model = Gtk.Template.Child()

  original_message = ""
  
  def __init__(self, path):
    Adw.ApplicationWindow.__init__(self)
    DialogBase.__init__(self)

    self.repo = pygit2.Repository(path)
    self.__update()


  def _on_cancel_clicked(self):
    self.close()

  def _on_refresh_clicked(self):
    self.__update()

  def __update(self, amend_changed=False):
    self.commit_button.set_sensitive(False)

    self.set_title("branch: " + self.repo.head.shorthand)

    if amend_changed:
      if self.amend.get_active():
        self.original_message = self.message.get_text()
        branch = self.repo[self.repo.head.target]
        self.message.set_text(branch.message)
      else:
        self.message.set_text(self.original_message)

    show_unversioned = "all"
    if not self.show_unversioned.get_active():
      show_unversioned = "no"
    show_ignored = self.show_ignored.get_active()

    self.status = self.repo.status(untracked_files=show_unversioned, ignored=show_ignored)

    self.model = CommitListModel(self.status)
    self.selection_model.set_model(self.model)

    for file in self.status:
      self.model.append(CommitListModelEntry(path=file, status=self.status[file]))

    self.commit_button.set_sensitive(True)

  def __commit(self, response=True):
    if response:
      message = self.message.get_text()
      amend = self.amend.get_active()

      try:
        ref = self.repo.head.name
        parents = [self.repo.head.target]
      except:
        ref = "HEAD"
        parents = []
        amend = False

      index = self.repo.index
      count = self.model.get_n_items()
      i = 0
      total = 0
      while i < count:
        item = self.model.get_item(i)
        i += 1
        if item.selected:
          index.add(item.path)
          total += 1

      if total > 0:
        index.write()

        try:
          tree = index.write_tree()

          (name, mail) = turtlegit.get_author()
          signature = pygit2.Signature(name, mail)

          if amend:
            commit = self.repo[self.repo.head.target]
            self.repo.amend_commit(commit, "HEAD", None, signature, None, tree)
          else:
            self.repo.create_commit(ref, signature, signature, message, tree, parents)

          summary = "{} file(s) committed.".format(total)
        except Exception as e:
          summary = "Commit failed."
      else:
        summary = "No files committed."

      notification = Notification(summary, self)
      notification.present()
      notification.connect("response", self._on_close)

  def _on_close(self, widget, response):
    self.close()

  @Gtk.Template.Callback()
  def _ok_clicked(self, widget):
    if len(self.message.get_text()) == 0:
      question = Question("Empty commit message. Do you want to continue?", self.__commit, self)
      question.present()
    else:
      self.__commit()

  @Gtk.Template.Callback()
  def _refresh_clicked(self, widget):
    self.__update()

  @Gtk.Template.Callback()
  def amend_toggle_handler(self, widget, state):
    self.__update(amend_changed=True)

  @Gtk.Template.Callback()
  def show_unversioned_toggle_handler(self, widget, state):
    self.__update()

  @Gtk.Template.Callback()
  def show_ignored_toggle_handler(self, widget, state):
    self.__update()

  @Gtk.Template.Callback()
  def column_selected_setup_handler(self, factory, listitem):
    checkbox = Gtk.CheckButton()
    listitem.set_child(checkbox)

  @Gtk.Template.Callback()
  def column_selected_bind_handler(self, factory, listitem):
    item = listitem.get_item()
    checkbox = listitem.get_child()
    checkbox.set_active(item.selected)
    checkbox.connect("toggled", lambda widget: item.set_selected(widget))
  
  @Gtk.Template.Callback()
  def column_path_setup_handler(self, factory, listitem):
    label = Gtk.Label()
    label.set_halign(Gtk.Align.START)
    listitem.set_child(label)

  @Gtk.Template.Callback()
  def column_path_bind_handler(self, factory, listitem):
    item = listitem.get_item()
    label = listitem.get_child()
    label.set_label(item.path)
    
  @Gtk.Template.Callback()
  def column_status_setup_handler(self, factory, listitem):
    label = Gtk.Label()
    listitem.set_child(label)

  @Gtk.Template.Callback()
  def column_status_bind_handler(self, factory, listitem):
    item = listitem.get_item()
    label = listitem.get_child()
    if item.status in status_map:
      label.set_label(status_map[item.status])
    else:
      # if multiple status bits are set, chose the first one
      for status in status_map.keys():
        if status > 0 and item.status & status:
          label.set_label(status_map[status])
          break

def on_activate(app):
  from sys import argv
  from optparse import OptionParser
  parser = OptionParser()
  (options, args) = parser.parse_args(argv)

  if len(args) > 1:
    try:
      window = CommitWindow(args[1])
    except Exception as e:
      window = Adw.MessageDialog()
      error = "Commit not possible: " + str(e)
      window.set_body(error)
      window.add_response("ok", "Ok")
      raise e

    app.add_window(window)
    window.set_visible(True)
  else:
    pass

if __name__ == "__main__":
  app = Adw.Application()
  app.connect('activate', on_activate)
  app.run()
