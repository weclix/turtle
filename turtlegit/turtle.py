""" turtle """
import pygit2
import turtlegit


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

    def get_commit_info(self, show_unversioned, show_ignored, amend):
        """ get relevant commit info """

        try:
            branch_name = self.repo.head.shorthand
        except Exception:
            # we do not have a branch name if there is no commit yet in a fresh repo
            branch_name = "-"
        message = None

        show_unversioned = "all"
        if not show_unversioned:
            show_unversioned = "no"

        if amend:
            branch = self.repo[self.repo.head.target]
            message = branch.message

        status = self.repo.status(
            untracked_files=show_unversioned, ignored=show_ignored)

        return status, branch_name, message

    def commit(self, message, amend, files):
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

        if total > 0:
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
