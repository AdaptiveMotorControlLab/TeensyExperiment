'''
Base task class

GK 05/07/2019
'''

import time
import numpy as np

class Task(object):

    def __init__(self, teensy):
        self.teensy = teensy
        self.teensy.reset()

        self.states = []
        self.state = None
        self.state_entries = []
        self.state_session = []

        self.cur_time = 0

    def start(self):
        self.teensy.write('start')
        self.task_on = True
        time.sleep(.01)
        self.start_time = time.time()

    def move_to_state(self, state):
        state_num = np.where(np.array(self.states) == state)[0][0]
        self.state = state_num
        self.state_entry = self.cur_time
        self.state_entries.append(self.cur_time)
        self.state_session.append(state)

    def uniform_random(self, mean, range):
        return mean + 2*range*(np.random.random()-0.5)

    def loop(self):
        pass

    def get_info(self):
        return {}

    def stop(self):
        self.teensy.write('stop')

    def get_data(self):
        input_data = self.teensy.get_input_data()
        input_dict = {}
        for i in range(len(self.teensy.inputs)):
            input_dict[self.teensy.inputs[i]] = np.array([x[i] for x in input_data])
        return {'inputs' : input_dict,
                'outputs' : self.teensy.get_output_data()}

class GuiTask(Task):

    def __init__(self, teensy):
        super().__init__(teensy)

    def create_gui(self, parent):
        raise NotImplementedError

    def close_gui(self):
        raise NotImplementedError
