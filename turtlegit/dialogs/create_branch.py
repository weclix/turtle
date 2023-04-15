""" create branch dialog """
from turtlegit.turtle_app import TurtleApp
from turtlegit.dialogs.create import CreateWindow, CreateType


if __name__ == "__main__":
    app = TurtleApp(CreateWindow, CreateType.BRANCH).run()
