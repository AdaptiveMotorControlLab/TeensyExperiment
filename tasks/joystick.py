'''
Base joystick class

GK 05/07/2019
'''

import time
import threading
import multiprocessing as mp
import numpy as np

class Joystick(object):

    def __init__(self, teensy, locations=np.array([-1000,1000,-1000,1000]), home_box=50):
        self.teensy = teensy
        self.locations = np.array(locations)
        self.last_location = -1
        self.location = -1
        self.location_time = 0

    def get_location_index(self, index=-1):
        read = self.teensy.read(index=index)
        for i in range(self.locations.shape[0]):
            if (read['joystick_x'] > self.locations[i,0]) and (read['joystick_x'] < self.locations[i,1]):
                if (read['joystick_y'] > self.locations[i,2]) and (read['joystick_y'] < self.locations[i,3]):
                    return i, read['time']
        return -1, read['time']

    def get_location(self, max_time=0):
        try:
            loc, read_time = self.get_location_index(-1)
            last_loc, last_time = self.get_location_index(-2)
            loc_time = read_time-last_time if loc == last_loc else 0
            index = -3
            while (last_loc==loc) & (loc_time<max_time):
                last_loc, last_time = self.get_location_index(index)
                loc_time = read_time - last_time
                index -= 1

            return loc, loc_time
        except IndexError:
            return -1, 0
