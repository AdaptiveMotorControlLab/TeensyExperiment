'''
Split belt treadmill task

GK 05/07/2019
'''

from  .task import Task
import numpy as np
import time

class SplitBeltTreadmill(Task):

    def __init__(self, teensy, left_velocity=30, right_velocity=30, epoch_times=0):
        super().__init__(teensy)
        self.left_velocity = np.array(left_velocity) if type(left_velocity) is list else np.array([left_velocity])
        self.right_velocity = np.array(right_velocity) if type(right_velocity) is list else np.array([right_velocity])
        self.epoch_times = np.cumsum(np.array(epoch_times)) if type(epoch_times) is list else np.array([epoch_times])
        self.switch_times = np.insert(self.epoch_times[:-1], 0, 0)
        self.last_epoch = -1
        self.epoch = 0

    def loop(self):

        cur_time = time.time()-self.start_time
        self.epoch = np.where(cur_time>=self.switch_times)[0][-1]
        if self.epoch > self.last_epoch:
            self.teensy.write('left_velocity', params=[self.left_velocity[self.epoch]])
            self.teensy.write('right_velocity', params=[self.right_velocity[self.epoch]])
            self.last_epoch = self.epoch + 0.

        read = self.teensy.read()
        print_info = {'time' : round(read['time']-self.start_time,1),
                      'desired_left_velocity' : self.left_velocity[self.epoch],
                      'desired_right_velocity' : self.right_velocity[self.epoch],
                      'left_velocity' : read['left_velocity'],
                      'right_velocity' : read['right_velocity']}

        if cur_time > self.epoch_times[-1]:
            return False, print_info
        else:
            return True, print_info

    def stop(self):
        self.teensy.write('left_velocity', params=[0])
        self.teensy.write('right_velocity', params=[0])
        super().stop()

    def get_data(self):
        raw_input = self.teensy.get_input_data()
        dat = {'time' : raw_input[:,0],
               'left_velocity' : raw_input[:,np.where(np.array(self.teensy.inputs) == 'left_velocity')[0][0]+1],
               'right_velocity' : raw_input[:,np.where(np.array(self.teensy.inputs) == 'right_velocity')[0][0]+1],
               'commands' : self.teensy.get_output_data()}
        return dat
