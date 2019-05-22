'''
Base task class

GK 05/07/2019
'''

import time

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
        return {'inputs' : self.teensy.get_input_data(),
                'outputs' : self.teensy.get_output_data()}
