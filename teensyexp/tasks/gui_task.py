from . import Task

class GuiTask(Task):

    def __init__(self, teensy):
        super().__init__(teensy)

    def create_gui(self, parent):
        raise NotImplementedError

    def close_gui(self):
        raise NotImplementedError
