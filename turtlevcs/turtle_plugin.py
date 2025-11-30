""" turtle plugin base

This file is part of Turtle.

Turtle is free software: you can redistribute it and/or modify
it under the terms of the GNU General Public License as published by
the Free Software Foundation, either version 3 of the License, or
(at your option) any later version.

Turtle is distributed in the hope that it will be useful,
but WITHOUT ANY WARRANTY; without even the implied warranty of
MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE. See the
GNU General Public License for more details.

You should have received a copy of the GNU General Public License
along with Turtle. If not, see <https://www.gnu.org/licenses/>. 
"""
import os
import time
import subprocess
import pygit2
from gi.repository import Gio
import turtlevcs
from turtlevcs.service import TurtleServiceConnector


class TurtlePlugin(TurtleServiceConnector):
    """ turtle plugin """

    repo_files = None
    repo_background = None

    menu_item_creator = None
    menu_creator = None

    handles = {}

    settings = None

    repo_time = 0

    def __init__(
            self,
            menu_item_creator, menu_creator,
            info_provider_update_complete_invoke,
            is_test=False):
        self.menu_item_creator = menu_item_creator
        self.menu_creator = menu_creator
        self.info_provider_update_complete_invoke = info_provider_update_complete_invoke

        self.is_test = is_test
        if not is_test:
            self.settings = turtlevcs.get_settings()

        try:
            self._get_bus()
        except Exception as ex:
            print(f"cannot connect to dbus service: {str(ex)}")

    def _create_repository(self, path, is_background):
        if is_background:
            try:
                new_repo_time = time.time()
                diff_time = new_repo_time - self.repo_time

                # update the repo status once repo folder is left or after 3 seconds to enforce
                # a status update in service even if we do not leave repo folder, i.e. on F5 refresh
                if not self.repo_background or self.repo_background.workdir != path + "/" or diff_time > 3:
                    self.repo_time = new_repo_time
                    self.repo_background = pygit2.Repository(path)
                    if self.settings.get_boolean("show-emblems"):
                        self._set_path(path)
            except Exception as ex:
                self.repo_background = None
                raise ex

            return self.repo_background
        else:
            try:
                if self.repo_background and path.startswith(self.repo_background.workdir):
                    self.repo_files = self.repo_background
                else:
                    self.repo_files = pygit2.Repository(path)
            except Exception as ex:
                self.repo_files = None
                raise ex

            return self.repo_files

    def _show_emblems(self):
        if self.is_test:
            return True, True, True

        show_emblems = self.settings.get_boolean("show-emblems")
        show_status_emblem = self.settings.get_boolean("show-status-emblem")
        show_turtle_emblem = self.settings.get_boolean("show-turtle-emblem")

        return show_emblems, show_status_emblem, show_turtle_emblem

    def _valid_folder(self, path):
        if self.is_test:
            return True

        restrict_to_home = self.settings.get_boolean("restrict-to-home")

        if restrict_to_home:
            if not path.startswith("/home/") and not path.startswith("/var/home/"):
                return False

        return True

    def _open_turtle(self, module, path):
        subprocess.Popen(["turtle_cli", module, path])

    def _menu_activate_cb(self, menu, module, path):
        self._open_turtle(module, path)

    def __create_menu_entries(self, path, additional, repo, is_file=False, file_list=[]):
        commit_label = "Commit"
        try:
            show_branch = self.settings.get_boolean("show-branch-in-menu")
            if show_branch:
                head_name = repo.head.shorthand
                head_name = head_name.replace("_", "__")
                commit_label = f"Commit to \"{head_name}\""
        except Exception as _ex:
            pass

        commit = self.menu_item_creator(
            name=self.__create_menu_item_name("Commit", additional),
            label=commit_label,
            tip="Commit current changes")
        if len(file_list) > 0:
            path = ",".join(f.get_location().get_path() for f in file_list)
        commit.connect("activate", self._menu_activate_cb, "commit", path)

        sync = self.menu_item_creator(
            name=self.__create_menu_item_name("Sync", additional),
            label="Sync",
            tip="Sync with remote")
        sync.connect("activate", self._menu_activate_cb, "sync", path)

        entries = [commit, sync]
        if is_file:
            status = repo.status()
            file = path.removeprefix(repo.workdir)
            if file in status:
                if status[file] & pygit2.enums.FileStatus.WT_MODIFIED > 0:
                    diff_file = self.menu_item_creator(
                        name=self.__create_menu_item_name("Diff", additional),
                        label="Diff",
                        tip="Show diff of a file")
                    diff_file.connect("activate", self._menu_activate_cb, "diff_file", path)

                    entries.append(diff_file)

        return entries

    def __create_submenu(self, path, additional, repo, is_file=False, non_repo=False):
        turtle_menu = self.menu_item_creator(
            name=self.__create_menu_item_name("Turtle", additional),
            label="Turtle",
            tip="Turtle submenu",
            icon="de.philippun1.turtle-symbolic")
        submenu = self.menu_creator()
        try:
            turtle_menu.set_submenu(submenu)
        except Exception as _ex:
            # fallback to set_menu mode for thunar
            turtle_menu.set_menu(submenu)

        if non_repo:
            init = self.menu_item_creator(
                name=self.__create_menu_item_name("Init", additional),
                label="Init",
                tip="Init repository")
            init.connect("activate", self._menu_activate_cb, "init", path)
            submenu.append_item(init)

            clone = self.menu_item_creator(
                name=self.__create_menu_item_name("Clone", additional),
                label="Clone",
                tip="Clone repository")
            clone.connect("activate", self._menu_activate_cb, "clone", path)
            submenu.append_item(clone)
        else:
            diff = self.menu_item_creator(
                name=self.__create_menu_item_name("Diff", additional),
                label="Diff",
                tip="Show diffs")
            diff.connect("activate", self._menu_activate_cb, "diff", path)
            submenu.append_item(diff)

            log = self.menu_item_creator(
                name=self.__create_menu_item_name("Log", additional),
                label="Log",
                tip="Show commit log")
            log.connect("activate", self._menu_activate_cb, "log", path)
            submenu.append_item(log)

            add = self.menu_item_creator(
                name=self.__create_menu_item_name("Add", additional),
                label="Add",
                tip="Add files to index")
            add.connect("activate", self._menu_activate_cb, "add", path)
            submenu.append_item(add)

            if is_file:
                # for files we check if we can actually revert or (un)stage
                status = repo.status()
                file = path.removeprefix(repo.workdir)
                if file in status:
                    has_wt_status, _ = turtlevcs.has_worktree_status(status[file])
                    has_index_status, _ = turtlevcs.has_index_status(status[file])

                    if has_wt_status:
                        revert = self.menu_item_creator(
                            name=self.__create_menu_item_name("Revert", additional),
                            label="Revert",
                            tip="Revert changes")
                        revert.connect("activate", self._menu_activate_cb, "revert", path)
                        submenu.append_item(revert)

                        stage = self.menu_item_creator(
                            name=self.__create_menu_item_name("Stage", additional),
                            label="Stage",
                            tip="Stage parts of files")
                        stage.connect("activate", self._menu_activate_cb, "stage", path)
                        submenu.append_item(stage)

                    if has_index_status:
                        unstage = self.menu_item_creator(
                            name=self.__create_menu_item_name("Unstage", additional),
                            label="Unstage",
                            tip="Unstage files")
                        unstage.connect("activate", self._menu_activate_cb, "unstage", path)
                        submenu.append_item(unstage)
            else:
                # always show revert for non files
                revert = self.menu_item_creator(
                    name=self.__create_menu_item_name("Revert", additional),
                    label="Revert",
                    tip="Revert working tree changes")
                revert.connect("activate", self._menu_activate_cb, "revert", path)
                submenu.append_item(revert)

            clean = self.menu_item_creator(
                name=self.__create_menu_item_name("Clean", additional),
                label="Clean",
                tip="Clean repository")
            clean.connect("activate", self._menu_activate_cb, "clean", path)
            submenu.append_item(clean)

            push = self.menu_item_creator(
                name=self.__create_menu_item_name("Push", additional),
                label="Push",
                tip="Push commits")
            push.connect("activate", self._menu_activate_cb, "push", path)
            submenu.append_item(push)

            pull = self.menu_item_creator(
                name=self.__create_menu_item_name("Pull", additional),
                label="Pull",
                tip="Pull commits")
            pull.connect("activate", self._menu_activate_cb, "pull", path)
            submenu.append_item(pull)

            merge = self.menu_item_creator(
                name=self.__create_menu_item_name("Merge", additional),
                label="Merge",
                tip="Merge into current branch")
            merge.connect("activate", self._menu_activate_cb, "merge", path)
            submenu.append_item(merge)

            checkout = self.menu_item_creator(
                name=self.__create_menu_item_name("Checkout", additional),
                label="Checkout",
                tip="Checkout a branch or commit")
            checkout.connect("activate", self._menu_activate_cb, "checkout", path)
            submenu.append_item(checkout)

            create_branch = self.menu_item_creator(
                name=self.__create_menu_item_name("CreateBranch", additional),
                label="Create Branch",
                tip="Create new branch at a specific commit")
            create_branch.connect("activate", self._menu_activate_cb, "create_branch", path)
            submenu.append_item(create_branch)

            create_tag = self.menu_item_creator(
                name=self.__create_menu_item_name("CreateTag", additional),
                label="Create Tag",
                tip="Create new tag at a specific commit")
            create_tag.connect("activate", self._menu_activate_cb, "create_tag", path)
            submenu.append_item(create_tag)

            resolve = self.menu_item_creator(
                name=self.__create_menu_item_name("Resolve", additional),
                label="Resolve",
                tip="Resolve conflicts")
            resolve.connect("activate", self._menu_activate_cb, "resolve", path)
            submenu.append_item(resolve)

            reset = self.menu_item_creator(
                name=self.__create_menu_item_name("Reset", additional),
                label="Reset",
                tip="Reset to a specific commit")
            reset.connect("activate", self._menu_activate_cb, "reset", path)
            submenu.append_item(reset)

            references = self.menu_item_creator(
                name=self.__create_menu_item_name("References", additional),
                label="References",
                tip="Show references")
            references.connect("activate", self._menu_activate_cb, "references", path)
            submenu.append_item(references)

            remotes = self.menu_item_creator(
                name=self.__create_menu_item_name("Remotes", additional),
                label="Remotes",
                tip="Show remotes")
            remotes.connect("activate", self._menu_activate_cb, "remotes", path)
            submenu.append_item(remotes)

            submodules = self.menu_item_creator(
                name=self.__create_menu_item_name("Submodules", additional),
                label="Submodules",
                tip="Manage submodules")
            submodules.connect("activate", self._menu_activate_cb, "submodules", path)
            submenu.append_item(submodules)

        settings = self.menu_item_creator(
            name=self.__create_menu_item_name("Settings", additional),
            label="Settings",
            tip="Turtle settings",
            icon="emblem-system-symbolic")
        settings.connect("activate", self._menu_activate_cb, "settings", path)
        submenu.append_item(settings)

        about = self.menu_item_creator(
            name=self.__create_menu_item_name("About", additional),
            label="About",
            tip="About Turtle",
            icon="help-about-symbolic")
        about.connect("activate", self._menu_activate_cb, "about", path)
        submenu.append_item(about)

        return turtle_menu

    def create_menus(self, files, additional):
        """ create menu entries """
        menu_items = []
        file = files[0]
        path = file.get_location().get_path()
        uri = file.get_uri()

        # only use local files for now
        if uri.startswith("file://") and self._valid_folder(path):
            try:
                try:
                    is_file = file.get_file_type() == Gio.FileType.REGULAR
                except Exception as _ex:
                    # TODO fallback for thunar
                    is_file = not file.is_directory()

                repo = self._create_repository(path, additional == "background")
                menu_entries = self.__create_menu_entries(path, additional, repo, is_file, files)
                submenu = self.__create_submenu(path, additional, repo, is_file)
                menu_items = menu_entries + [submenu]
            except Exception as _ex:
                if self.is_test or self.settings.get_boolean("enable-everywhere"):
                    submenu = self.__create_submenu(path, additional, None, non_repo=True)
                    menu_items = [submenu]

        return menu_items

    def update_file_info(self, provider, handle, closure, file):
        """ update_file_info from Nautilus.InfoProvider """
        finished = True

        try:
            path = file.get_location().get_path()
            uri = file.get_uri()

            try:
                is_file = file.get_file_type() == Gio.FileType.REGULAR
            except Exception as _ex:
                # TODO fallback for thunar
                is_file = not file.is_directory()

            # only use local files for now
            if uri.startswith("file://") and self._valid_folder(path):
                try:
                    show_emblems, show_status_emblem, show_turtle_emblem = self._show_emblems()

                    if show_emblems:
                        if not is_file or self.repo_background:
                            if not self.is_test and os.path.exists(path + "/.git"):
                                if show_turtle_emblem:
                                    file.add_emblem("de.philippun1.turtle-symbolic")
                                if not show_status_emblem:
                                    return True

                            key = id(file)
                            self.handles[key] = (provider, handle, closure, file)

                            finished = self._status_for_path_from_service(
                                key,
                                path,
                                self._check_folder_async_finished,
                                self._check_folder_async_error)
                except Exception as _ex:
                    pass
        except Exception as _ex:
            pass

        return finished

    def _check_folder_async_finished(self, key, status):
        try:
            (provider, handle, closure, file) = self.handles.pop(key, None)

            show_emblems, _show_status_emblem, _show_turtle_emblem = self._show_emblems()

            if show_emblems and file is not None:
                status = int(status)
                if status > -1:
                    self._set_emblem_for_status(file, status)

            self.info_provider_update_complete_invoke(
                closure,
                provider,
                handle,
                0
            )
        except Exception as _ex:
            pass

    def _check_folder_async_error(self, error):
        print(f"check folder async error: {error}")

    def _set_emblem_for_status(self, file, status):
        try:
            emblem = turtlevcs.status_icon_map[status]
        except Exception as _ex:
            # special case if file has WT and INDEX status
            emblem = "emblem-important"

        file.add_emblem(emblem)

    def __create_menu_item_name(self, name, additional=""):
        item_name = "TurtleMenuProvider::"
        if len(additional) > 0:
            item_name += additional + "::"

        item_name += name

        return item_name
