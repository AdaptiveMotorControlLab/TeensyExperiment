'''
Base task class

GK 05/07/2019
'''
import time
import numpy as np

# interface!!! no instance !! Implementation should inplement Loop
from abc import ABC, abstractmethod


class Task(ABC):
    """
        Abstract class represents the basic Task object
        ...
        Attributes
        ----------
        start_time
        states
        state
        state_entries
        state_session
        Methods
        -------
        start(teensy)
        move_to_state(state, task_spec)
        uniform_random(mean, range)
        loop(self)
            [abstract method]
        stop(teensy)
        get_time_in_state()

    """
    def __init__(self):
        self.start_time = None
        self.states = []
        self.state = None
        self.state_entries = []
        self.state_session = []

        self.cur_time = 0

    def start(self, teensy):
        if teensy.connected:
            teensy.reset()
            teensy.write('start')
        time.sleep(.01)
        self.start_time = time.time()
        return True

    def move_to_state(self, state, task_spec):
        state_num = np.where(np.array(self.states) == state)[0][0]
        self.state = state_num
        task_spec.state_entry = self.cur_time
        self.state_entries.append(self.cur_time)
        self.state_session.append(state)

    def uniform_random(self, mean, range):
        return mean + 2 * range * (np.random.random() - 0.5)

    @abstractmethod
    def loop(self):
        pass

    def get_info(self):
        return {}

    def stop(self, teensy):
        if teensy.connected:
            teensy.write('stop')

    def get_data(self, teensy):  # pos or state or whatever from teensy
        if not teensy.connected:
            return {'inputs': {},
                    'outputs': {}}

        input_data = teensy.get_input_data()
        input_dict = {}

        for i in range(len(teensy.inputs)):
            input_dict[teensy.inputs[i]] = np.array([x[i] for x in input_data])

        return {'inputs': input_dict,
                'outputs': teensy.get_output_data()}

    def get_time_in_state(self):
        return self.cur_time - self.state_entry
