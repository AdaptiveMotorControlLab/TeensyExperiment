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

    def start(self):
        self.teensy.write('start')
        self.task_on = True
        self.start_time = time.time()

    def stop(self):
        self.teensy.write('stop')

    def loop(self):
        pass

    def get_data(self):
        input_data = self.teensy.get_input_data()
        input_dict = {}
        for i in range(len(self.teensy.inputs)):
            input_dict[self.teensy.inputs[i]] = np.array([x[i] for x in input_data])
        return {'inputs' : input_dict,
                'outputs' : self.teensy.get_output_data()}
