""" turtle plugin for nautilus """
import os
from pathlib import Path
import pygit2
from gi.repository import Nautilus, GObject
import turtlegit


class TurtleGitMenuProvider(GObject.GObject, Nautilus.MenuProvider, Nautilus.InfoProvider):
    """ menu provider class for nautilus """

    repo = None
    file = None
    settings = None

    def __init__(self):
        self.settings = turtlegit.get_settings()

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

        if non_repo:
            log = Nautilus.MenuItem(name='TurtleGitMenuProvider::Clone',
                                    label='Clone',
                                    tip='',
                                    icon='')
            log.connect('activate', self._menu_activate_cb, "clone", path)
            submenu.append_item(log)
        else:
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
            self.repo = pygit2.Repository(path)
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

    def update_file_info_full(self, provider, handle, closure, file):
        if self.settings and not self.settings.get_boolean("show-emblems"):
            return Nautilus.OperationResult.COMPLETE

        try:
            path = file.get_location().get_path()
            self.repo = pygit2.Repository(path)

            try:
                file_path = path.removeprefix(self.repo.workdir)

                if os.path.isfile(path):
                    status = self.repo.status_file(file_path)
                    self._set_emblem_for_status(file, status)
                    return Nautilus.OperationResult.COMPLETE
                else:
                    # calculate folder emblem recursively in a thread
                    self.file = file
                    # TODO use real thread to avoid nautilus freeze
                    GObject.timeout_add(0, self._check_folder_async, provider, handle, closure)
                    return Nautilus.OperationResult.IN_PROGRESS
            except Exception:
                pass
        except Exception:
            pass

        return Nautilus.OperationResult.COMPLETE

    def _check_folder_async(self, provider, handle, closure):
        result = Nautilus.OperationResult.COMPLETE

        try:
            path = self.file.get_location().get_path()
            status = pygit2.GIT_STATUS_CURRENT

            if Path(path) == Path(self.repo.workdir):
                repo_status = self.repo.status()
            else:
                file_path = path.removeprefix(self.repo.workdir)
                repo_status = self.repo.status()
                repo_status = {k: v for k, v in repo_status.items() if k.startswith(file_path)}

            status = self.__check_specific_folder(repo_status=repo_status)

            self._set_emblem_for_status(self.file, status)
        except Exception:
            pass

        Nautilus.info_provider_update_complete_invoke(
            closure,
            provider,
            handle,
            result
        )

    def __check_specific_folder(self, repo_status):
        status = pygit2.GIT_STATUS_CURRENT

        status_modified = [
            pygit2.GIT_STATUS_CONFLICTED,
            pygit2.GIT_STATUS_INDEX_TYPECHANGE,
            pygit2.GIT_STATUS_WT_TYPECHANGE,
            pygit2.GIT_STATUS_INDEX_MODIFIED,
            pygit2.GIT_STATUS_WT_MODIFIED
        ]

        # status_added = [
        #     pygit2.GIT_STATUS_INDEX_NEW,
        #     pygit2.GIT_STATUS_WT_NEW
        # ]

        if any(status in status_modified for status in repo_status.values()):
            status = pygit2.GIT_STATUS_INDEX_MODIFIED
        # TODO we have to check if there are only new/ignored items in the folder to set the emblem
        # elif any(status in status_added for status in repo_status):
        #     status = pygit2.GIT_STATUS_INDEX_NEW
        # elif pygit2.GIT_STATUS_IGNORED in repo_status:
        #     status = pygit2.GIT_STATUS_IGNORED

        return status


    def _set_emblem_for_status(self, file, status):
        match status:
            case pygit2.GIT_STATUS_CURRENT:
                file.add_emblem("emblem-default")
            case pygit2.GIT_STATUS_INDEX_NEW:
                file.add_emblem("emblem-new")
            case pygit2.GIT_STATUS_INDEX_MODIFIED:
                file.add_emblem("emblem-danger")
            case pygit2.GIT_STATUS_INDEX_DELETED:
                file.add_emblem("emblem-unreadable")
            case pygit2.GIT_STATUS_INDEX_RENAMED:
                file.add_emblem("emblem-symbolic-link")
            case pygit2.GIT_STATUS_INDEX_TYPECHANGE:
                file.add_emblem("emblem-dialog-question")
            case pygit2.GIT_STATUS_WT_NEW:
                file.add_emblem("emblem-dialog-question")
            case pygit2.GIT_STATUS_WT_MODIFIED:
                file.add_emblem("emblem-danger")
            case pygit2.GIT_STATUS_WT_DELETED:
                file.add_emblem("emblem-dialog-question")
            case pygit2.GIT_STATUS_WT_TYPECHANGE:
                file.add_emblem("emblem-dialog-question")
            case pygit2.GIT_STATUS_WT_RENAMED:
                file.add_emblem("emblem-symbolic-link")
            case pygit2.GIT_STATUS_WT_UNREADABLE:
                file.add_emblem("emblem-readonly")
            case pygit2.GIT_STATUS_IGNORED:
                file.add_emblem("emblem-dropbox-selsync")
            case pygit2.GIT_STATUS_CONFLICTED:
                file.add_emblem("emblem-dialog-question")
