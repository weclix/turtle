""" turtle plugin for nautilus """
import os
import pygit2
from gi.repository import Nautilus, GObject


class TurtleGitMenuProvider(GObject.GObject, Nautilus.MenuProvider, Nautilus.InfoProvider):
    """ menu provider class for nautilus """

    def __init__(self):
        pass

    def __open_turtlegit(self, module, path):
        os.system('turtlegit_cli ' + module + ' ' + path + ' &')

    def _menu_activate_cb(self, menu, module, path):
        self.__open_turtlegit(module, path)

    def __create_menu_entries(self, path):
        commit = Nautilus.MenuItem(name='TurtleGitMenuProvider::Commit',
                                   label='Commit',
                                   tip='',
                                   icon='')
        commit.connect('activate', self._menu_activate_cb, "commit", path)

        sync = Nautilus.MenuItem(name='TurtleGitMenuProvider::Sync',
                                 label='Sync',
                                 tip='',
                                 icon='')
        sync.connect('activate', self._menu_activate_cb, "sync", path)

        return [commit, sync]

    def __create_submenu(self, path, non_repo=False):
        turtlegit = Nautilus.MenuItem(name='TurtleGitMenuProvider::TurtleGit',
                                      label='TurtleGit',
                                      tip='',
                                      icon='')
        submenu = Nautilus.Menu()
        turtlegit.set_submenu(submenu)

        if not non_repo:
            log = Nautilus.MenuItem(name='TurtleGitMenuProvider::Log',
                                    label='Log',
                                    tip='',
                                    icon='')
            log.connect('activate', self._menu_activate_cb, "log", path)
            submenu.append_item(log)

            push = Nautilus.MenuItem(name='TurtleGitMenuProvider::Push',
                                    label='Push',
                                    tip='',
                                    icon='')
            push.connect('activate', self._menu_activate_cb, "push", path)
            submenu.append_item(push)

            pull = Nautilus.MenuItem(name='TurtleGitMenuProvider::Pull',
                                    label='Pull',
                                    tip='',
                                    icon='')
            pull.connect('activate', self._menu_activate_cb, "pull", path)
            submenu.append_item(pull)

        settings = Nautilus.MenuItem(name='TurtleGitMenuProvider::Settings',
                                     label='Settings',
                                     tip='',
                                     icon='')
        settings.connect('activate', self._menu_activate_cb, "settings", path)
        submenu.append_item(settings)

        about = Nautilus.MenuItem(name='TurtleGitMenuProvider::About',
                                  label='About',
                                  tip='',
                                  icon='')
        about.connect('activate', self._menu_activate_cb, "about", path)
        submenu.append_item(about)

        return turtlegit

    def __create_menus(self, file):
        menu_items = []
        try:
            path = file.get_location().get_path()
            pygit2.Repository(path)
            menu_entries = self.__create_menu_entries(path)
            submenu = self.__create_submenu(path)
            menu_items = menu_entries + [submenu]
        except Exception:
            submenu = self.__create_submenu(path, non_repo=True)
            menu_items = [submenu]

        return menu_items

    def get_file_items(self, files):
        if len(files) == 1:
            items = self.__create_menus(files[0])

            return items

    def get_background_items(self, file):
        items = self.__create_menus(file)

        return items

    def update_file_info(self, file):
        try:
            # TODO for now only show a question icon in git repositories
            path = file.get_location().get_path()
            pygit2.Repository(path)
            file.add_emblem("emblem-dialog-question")
        except Exception:
            pass
