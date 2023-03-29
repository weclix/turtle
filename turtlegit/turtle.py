""" turtle """
import pygit2

class Turtle():
  """ turtle who takes care of the git stuff """
  repo = None

  def __init__(self, path):
    self.repo = pygit2.Repository(path)

  def get_commit_info(self, show_unversioned, show_ignored, amend):
    """ get relevant commit info """

    branch_name = self.repo.head.shorthand
    message = None

    show_unversioned = "all"
    if not show_unversioned:
      show_unversioned = "no"

    if amend:
      branch = self.repo[self.repo.head.target]
      message = branch.message

    status = self.repo.status(untracked_files=show_unversioned, ignored=show_ignored)

    return status, branch_name, message
