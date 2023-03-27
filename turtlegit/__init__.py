import os
import sys
import subprocess
import pygit2
from gi.repository import GLib

def launch_dialog(module, args):
  basedir, head = os.path.split(os.path.dirname(os.path.realpath(__file__)))
  path = os.path.join(basedir, "turtlegit", "dialogs", module + ".py")

  executable = sys.executable
  if os.path.exists(path):
    if "PYTHON" in list(os.environ.keys()):
      executable = os.environ["PYTHON"]
    proc = subprocess.run([executable, path] + args, cwd=basedir)

  else:
    path = os.path.join(basedir, "turtlegit", "dialogs", "notification.py")
    if os.path.exists(path):
      proc = subprocess.run([executable, path, "turtlegit module '" + module + "' not available"], cwd=basedir)

def get_author(repo):
  if type(repo) is pygit2.Repository:
    return repo.default_signature
