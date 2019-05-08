'''
Base task class

GK 05/07/2019
'''

import time

class Task(object):

    def __init__(self, teensy):
        self.teensy = teensy


    def start(self):
        self.teensy.write('start')
        self.start_time = time.time()

    def stop(self):
        self.teensy.write('stop')

    def loop(self):
        pass

    def get_data(self):
        pass
