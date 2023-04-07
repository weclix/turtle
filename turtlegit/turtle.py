""" turtle """
import pygit2
import tempfile
import pathlib
import turtlegit
from enum import Enum

class PullAction(Enum):
    """ enum type for pull actions """
    FETCH_ONLY = 0
    FETCH_AND_MERGE = 1
    FETCH_AND_REBASE = 2

class TurtleCallbacks(pygit2.RemoteCallbacks):
    """ callback class for remote actions """

    push_result_callback = None

    def push_update_reference(self, refname, message):
        self.push_result_callback(message)


class Turtle():
    """ turtle who takes care of the git stuff """
    repo = None

    def __init__(self, path):
        self.repo = pygit2.Repository(path)

    def get_repo_name(self):
        """ get the repository name (basically the local folder name) """
        # TODO is this the best way to find the "repository name"?
        try:
            name = self.repo.path
            name = name.removesuffix("/.git/")
            pieces = name.split("/")
            name = pieces[-1]
        except Exception:
            name = ""

        return name

    def get_current_commit_hex(self):
        """ get hex of the currently checked out commit """
        return self.repo.head.target.hex

    def get_current_branch_name(self):
        """ get name of the currently checked out branch """
        return self.repo.head.shorthand

    def get_commit_info(self, show_unversioned, show_ignored, amend):
        """ get relevant commit info """

        try:
            branch_name = self.repo.head.shorthand
        except Exception:
            # we do not have a branch name if there is no commit yet in a fresh repo
            branch_name = "-"
        message = None

        untracked_files = "all"
        if not show_unversioned:
            untracked_files = "no"

        if amend:
            branch = self.repo[self.repo.head.target]
            message = branch.message

        status = self.repo.status(
            untracked_files=untracked_files, ignored=show_ignored)

        return status, branch_name, message

    def commit(self, message, amend, files, deleted_file):
        """ commit files """
        try:
            ref = self.repo.head.name
            parents = [self.repo.head.target]
        except Exception:
            ref = "HEAD"
            parents = []
            amend = False

        index = self.repo.index
        total = len(files)
        for file in files:
            index.add(file)

        total_deleted = len(deleted_file)
        for file in deleted_file:
            index.remove(file)

        if total > 0 or total_deleted > 0:
            index.write()

            try:
                tree = index.write_tree()

                signature = turtlegit.get_author(self.repo)

                if amend:
                    commit = self.repo[self.repo.head.target]
                    self.repo.amend_commit(
                        commit, "HEAD", None, signature, None, tree)
                else:
                    self.repo.create_commit(
                        ref, signature, signature, message, tree, parents)
            except Exception:
                total = -1

        return total

    def get_push_info(self):
        """ get relevant push info """
        try:
            current_branch_name = self.repo.head.shorthand
        except Exception:
            current_branch_name = None

        try:
            current_branch = self.repo.branches.local[current_branch_name]
        except Exception:
            current_branch = None

        try:
            current_remote = current_branch.upstream.remote_name
        except Exception:
            current_remote = None

        return current_remote, current_branch_name, self.repo.branches.local, self.repo.remotes

    def get_commits_for_push(self, branch_name, remote_name):
        """ get commits to be pushed """

        commit_list = []

        upstream_name = None
        if remote_name is not None and branch_name is not None:
            upstream_name = remote_name + "/" + branch_name

        try:
            branch = self.repo.branches.get(branch_name)

            latest_commit_id = branch.target
            latest_commit = self.repo.revparse_single(latest_commit_id.hex)

            if upstream_name:
                commit_list = self.repo.walk(
                    latest_commit.id, pygit2.GIT_SORT_TIME)
                upstream = self.repo.branches.remote.get(upstream_name)
                if upstream:
                    first_commit_id = upstream.target
                    first_commit = self.repo.revparse_single(first_commit_id.hex)

                    commit_list.hide(first_commit.id)
        except Exception:
            pass

        return commit_list

    def push(self, branch_name, remote_name, result_callback):
        """ push branch to remote """
        remote = self.repo.remotes[remote_name]
        branch = self.repo.branches[branch_name]
        refspec = f"{branch.name}:{branch.name}"
        keypair = turtlegit.get_keypair()
        callbacks = TurtleCallbacks(credentials=keypair)
        callbacks.push_result_callback = result_callback
        remote.push([refspec], callbacks)

    def get_branch_upstream(self, branch_name):
        """ get the upstream branch to local branch, i.e. to check if it can be pulled """
        branch = self.repo.branches[branch_name]
        return branch.upstream

    def pull(self, branch_name, remote_name, pull_action):
        """ pull a branch from remote """
        remote = self.repo.remotes[remote_name]
        keypair = turtlegit.get_keypair()
        callbacks = TurtleCallbacks(credentials=keypair)
        callbacks.pull_result_callback = None
        remote.fetch(callbacks=callbacks)

        if pull_action is not PullAction.FETCH_ONLY:
            branch = self.repo.branches[branch_name]
            merge_result, _ = self.repo.merge_analysis(branch.upstream.target)
            if merge_result & pygit2.GIT_MERGE_ANALYSIS_UP_TO_DATE:
                return

            elif merge_result & pygit2.GIT_MERGE_ANALYSIS_FASTFORWARD:
                self.repo.checkout_tree(self.repo.get(branch.upstream.target))
                branch.set_target(branch.upstream.target)
                self.repo.head.set_target(branch.upstream.target)

            elif merge_result & pygit2.GIT_MERGE_ANALYSIS_NORMAL:
                if pull_action is PullAction.FETCH_AND_REBASE:
                    pass # TODO rebase
                else:
                    self.repo.merge(branch.upstream.target)

                    if self.repo.index.conflicts is None:
                        signature = turtlegit.get_author(self.repo)
                        tree = self.repo.index.write_tree()
                        self.repo.create_commit(
                            "HEAD",
                            signature,
                            signature,
                            f"Merge remote branch {branch.upstream.shorthand} into branch {branch.shorthand}",
                            tree,
                            [self.repo.head.target, branch.upstream.target])
                        self.repo.state_cleanup()

            else:
                pass # error

    def log(self):
        """ get commit log of current branch """
        latest_commit_id = self.repo.head.target
        latest_commit = self.repo.revparse_single(latest_commit_id.hex)
        commit_list = self.repo.walk(latest_commit.id, pygit2.GIT_SORT_TIME)

        return commit_list

    def get_full_file_path(self, file):
        """ get the full file path for a file in the repo """
        return pathlib.Path(self.repo.workdir) / file

    def get_file_from_head(self, file):
        """ store content of file from head into a tmp file and return temp file object """
        file_path = file.split("/")[-1]
        temp = tempfile.NamedTemporaryFile(suffix=f"__HEAD_{file_path}")

        index = self.repo.index
        index.read()
        try:
            id = index[file].id
            blob = self.repo[id]

            temp.write(blob.data)
            temp.flush()
        except Exception:
            temp.close()

        return temp

    def get_file_from_commit(self, hex, file):
        """ store content of file from a commit into a tmp file and return temp file object """

        temp = None
        try:
            index = pygit2.Index()
            commit = self.repo.revparse_single(hex)

            file_path = file.split("/")[-1]
            temp = tempfile.NamedTemporaryFile(suffix=f"__{commit.short_id}_{file_path}")

            index.read_tree(commit.tree)
            id = index[file].id
            blob = self.repo[id]

            temp.write(blob.data)
            temp.flush()
        except Exception:
            if temp:
                temp.close()

        return temp

    def get_branch_commit_dictionary(self):
        """ get a dictionary [commit] = branch """
        branch_dict = {}
        for branch_name in self.repo.branches:
            branch = self.repo.branches[branch_name]
            if not isinstance(branch.target, str):
                if branch.target.hex in branch_dict:
                    branch_dict[branch.target.hex].append(branch_name)
                else:
                    branch_dict[branch.target.hex] = [branch_name]

        return branch_dict
