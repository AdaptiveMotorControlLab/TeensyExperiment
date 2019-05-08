'''
Split belt treadmill task

GK 05/07/2019
'''

from  .task import Task
import numpy as np
import time

class SplitBeltTreadmill(Task):

    def __init__(self, teensy, left_velocity=10, right_velocity=10, epoch_start_times=0, session_time=[600]):
        super().__init__(teensy)
        self.left_velocity = np.array(left_velocity) if type(left_velocity) is list else np.array([left_velocity])
        self.right_velocity = np.array(right_velocity) if type(right_velocity) is list else np.array([right_velocity])
        self.epoch_start_times = np.array(epoch_start_times) if type(epoch_start_times) is list else np.array([epoch_start_times])
        self.session_time = session_time
        self.last_epoch = -1
        self.epoch = 0

    def loop(self):

        cur_time = time.time()-self.start_time
        self.epoch = np.where(cur_time>=self.epoch_start_times)[0][-1]
        if self.epoch > self.last_epoch:
            self.teensy.write('left_velocity', params=[self.left_velocity[self.epoch]])
            self.teensy.write('right_velocity', params=[self.right_velocity[self.epoch]])
            self.last_epoch = self.epoch + 0.

        if cur_time > self.session_time:
            return False
        else:
            return True

    def stop(self):
        self.teensy.write('left_velocity', params=[0])
        self.teensy.write('right_velocity', params=[0])
        super().stop()

    def get_data(self):
        raw_input = self.teensy.get_input_data()
        left_ind = np.where(self.teensy.inputs is 'left_velocity')[0]
        right_ind = np.where(self.teensy.inputs is 'right_velocity')[0]
        dat = {'time' : raw_input[:,0],
               'left_velocity' : raw_input[:,left_ind],
               'right_velocity' : raw_input[:,right_ind]}
        return dat
