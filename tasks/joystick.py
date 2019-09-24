'''
Base joystick class

GK 05/07/2019
'''

import time
import multiprocessing as mp
import numpy as np

class Joystick(object):

    def __init__(self, teensy, locations=np.array([-1000,1000,-1000,1000]), switch_time=.01):
        self.teensy = teensy
        self.locations = np.array(locations)
        self.loc = -1
        self.loc_time = 0
        self.switch_time = switch_time
        self.calibrate()

    def calibrate(self):
        self.teensy.write('calibrate')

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
            last_read_time = last_time + 0
            loc_time = read_time-last_time if loc == last_loc else 0
            index = -3
            loop_time = max_time if self.switch_time < max_time else self.switch_time + 1
            while (last_loc==loc) & (loc_time<max_time):
                last_loc, last_time = self.get_location_index(index)
                loc_time = read_time - last_time
                index -= 1
            return loc, loc_time
            #
            # if loc_time > self.switch_time:
            #     self.loc = loc
            #     self.loc_time = loc_time
            # else:
            #     self.loc_time = min(max_time, self.loc_time+(read_time-last_read_time))
            #
            #
            # return self.loc, self.loc_time

        except IndexError:
            return -1, 0
