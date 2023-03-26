import os
import sys
import subprocess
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

def get_author():
  # TODO just read author from .gitconfig for now
  try:
    file = GLib.KeyFile()
    if file.load_from_file("/home/phil/.gitconfig", GLib.KeyFileFlags.NONE):
      name = file.get_value("user", "name")
      mail = file.get_value("user", "email")
      return name, mail
  except Exception as e: pass

  return None, None


