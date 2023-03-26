import os
from gi.repository import Nautilus, GObject, Gio, Gtk
import pygit2

class TurtleGitMenuProvider(GObject.GObject, Nautilus.MenuProvider, Nautilus.InfoProvider):
  def __init__(self):
    pass

  def __open_turtlegit(self, module, path):
    os.system('turtlegit-cli ' + module + ' ' + path + ' &')
      
  def menu_activate_cb(self, menu, module, path):
    self.__open_turtlegit(module, path)

  def menu_background_activate_cb(self, menu, path):
    self.__open_turtlegit(path)

  def __create_menu_entries(self, path):
    commit = Nautilus.MenuItem(name='TurtleGitMenuProvider::Commit',
                                label='Commit',
                                tip='',
                                icon='')
    commit.connect('activate', self.menu_activate_cb, "commit", path)

    push = Nautilus.MenuItem(name='TurtleGitMenuProvider::Push',
                                label='Push',
                                tip='',
                                icon='')
    push.connect('activate', self.menu_activate_cb, "push", path)

    pull = Nautilus.MenuItem(name='TurtleGitMenuProvider::Pull',
                                label='Pull',
                                tip='',
                                icon='')
    pull.connect('activate', self.menu_activate_cb, "pull", path)

    return [ commit, pull, push ]
  
  def __create_submenu(self, path):
    turtlegit = Nautilus.MenuItem(name='TurtleGitMenuProvider::TurtleGit',
                                label='TurtleGit',
                                tip='',
                                icon='')
    submenu = Nautilus.Menu()
    turtlegit.set_submenu(submenu)

    log = Nautilus.MenuItem(name='TurtleGitMenuProvider::Log',
                                label='Log',
                                tip='',
                                icon='')
    log.connect('activate', self.menu_activate_cb, "log", path)
    submenu.append_item(log)

    settings = Nautilus.MenuItem(name='TurtleGitMenuProvider::Settings',
                                label='Settings',
                                tip='',
                                icon='')
    settings.connect('activate', self.menu_activate_cb, "settings", path)
    submenu.append_item(settings)

    about = Nautilus.MenuItem(name='TurtleGitMenuProvider::About',
                                label='About',
                                tip='',
                                icon='')
    about.connect('activate', self.menu_activate_cb, "about", path)
    submenu.append_item(about)

    return turtlegit

  def __create_menus(self, file):
    menu_items = []
    try:
      path = file.get_location().get_path()
      repo = pygit2.Repository(path)
      menu_entries = self.__create_menu_entries(path)
      submenu = self.__create_submenu(path)
      menu_items = menu_entries + [ submenu ]
    except Exception as e:
      menu_items = []

    return menu_items

  def get_file_items(self, files):
    if len(files) == 1:
      items = self.__create_menus(files[0])

      return items

  def get_background_items(self, file):
    items = self.__create_menus(file)

    return items

  def update_file_info(self, item):
    try:
      # TODO for now only show a question icon in git repositories
      path = item.get_location().get_path()
      repo = pygit2.Repository(path)
      item.add_emblem("emblem-dialog-question")
    except:
      pass