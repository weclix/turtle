""" turtlegit module """
import os
import sys
import subprocess
import pygit2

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

SCHEMA_ID = "org.gnome.gitlab.philippun1.turtlegit"


def launch_dialog(module, args):
    """ helper function to launch a turtle dialog """
    basedir, head = os.path.split(os.path.dirname(os.path.realpath(__file__)))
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
    # TODO do not use magic string
    return pygit2.Keypair(
        "git",
        f"{os.path.expanduser('~')}/.ssh/id_ed25519.pub",
        f"{os.path.expanduser('~')}/.ssh/id_ed25519",
        "")
