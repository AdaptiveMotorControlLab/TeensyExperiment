from . import Task

# interface!! create_gui need to implements, as well as passes from Task (subinterface of Task, or double inherition)

from abc import ABC, abstractmethod


class GuiTask(Task):

    def __init__(self):
        super().__init__()

    @abstractmethod
    def create_gui(self, parent): #TODO rise unimplemented
        pass
