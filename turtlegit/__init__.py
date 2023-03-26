import os
import sys
import subprocess

def launch_dialog(module, args):
  basedir, head = os.path.split(os.path.dirname(os.path.realpath(__file__)))
  path = os.path.join(basedir, "turtlegit", "dialogs", module + ".py")

  if os.path.exists(path):
      executable = sys.executable
      if "PYTHON" in list(os.environ.keys()):
          executable = os.environ["PYTHON"]
      proc = subprocess.run([executable, path] + args, cwd=basedir)

  pass