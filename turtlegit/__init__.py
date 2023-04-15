""" turtlegit module

This file is part of TurtleGit.

TurtleGit is free software: you can redistribute it and/or modify
it under the terms of the GNU General Public License as published by
the Free Software Foundation, either version 3 of the License, or
(at your option) any later version.

TurtleGit is distributed in the hope that it will be useful,
but WITHOUT ANY WARRANTY; without even the implied warranty of
MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE. See the
GNU General Public License for more details.

You should have received a copy of the GNU General Public License
along with TurtleGit. If not, see <https://www.gnu.org/licenses/>. 
"""
import os
import sys
import subprocess
import pygit2
from gi.repository import Gio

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

delta_status_map = {
    pygit2.GIT_DELTA_ADDED: "added",
    pygit2.GIT_DELTA_CONFLICTED: "conflicted",
    pygit2.GIT_DELTA_COPIED: "copied",
    pygit2.GIT_DELTA_DELETED: "deleted",
    pygit2.GIT_DELTA_IGNORED: "ignored",
    pygit2.GIT_DELTA_MODIFIED: "modified",
    pygit2.GIT_DELTA_RENAMED: "renamed",
    pygit2.GIT_DELTA_TYPECHANGE: "typechange",
    pygit2.GIT_DELTA_UNMODIFIED: "unmodified",
    pygit2.GIT_DELTA_UNREADABLE: "unreadable",
    pygit2.GIT_DELTA_UNTRACKED: "untracked",
}

VERSION = "0.0"
SCHEMA_ID = "org.gnome.gitlab.philippun1.turtlegit"

def get_full_version():
    """ get full version string of turtlegit """
    try:
        repo = pygit2.Repository(os.path.realpath(__file__))
        return f"{VERSION}-{repo.get(repo.head.target.hex).short_id}"
    except Exception:
        pass
    return VERSION

def launch_dialog(module, args):
    """ helper function to launch a turtle dialog """
    basedir, _ = os.path.split(os.path.dirname(os.path.realpath(__file__)))
    path = os.path.join(basedir, "turtlegit", "dialogs", module + ".py")

    executable = sys.executable
    if os.path.exists(path):
        if "PYTHON" in list(os.environ.keys()):
            executable = os.environ["PYTHON"]
        subprocess.run([executable, path] + args, cwd=basedir, check=False)

    else:
        path = os.path.join(basedir, "turtlegit", "dialogs", "__init__.py")
        if os.path.exists(path):
            subprocess.run([executable, path, "turtlegit module '" +
                           module + "' not available"], cwd=basedir, check=False)


def get_author(repo):
    """ get the author signature """
    if isinstance(repo, pygit2.Repository):
        return repo.default_signature


def get_keypair():
    """ get the ssh keypair """
    settings = get_settings()
    if settings:
        key = settings.get_string("ssh-key")
        if len(key) > 0 and os.path.exists(key):
            return pygit2.Keypair("git", f"{key}.pub", key, "")

    raise UserWarning("no ssh key specified")

def get_settings():
    """ get the gio settings object """
    schemas = Gio.Settings.list_schemas()
    if SCHEMA_ID in schemas:
        return Gio.Settings(schema_id=SCHEMA_ID)

    return None
