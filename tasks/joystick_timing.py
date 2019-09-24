'''
joystick FR1 task

GK 05/22/2019
'''

from . import Task, Joystick
import numpy as np
import time

class JoystickTiming(Task):

    def __init__(self, teensy, target_y=5, hold_time=[0.5,0], release=False, reward=100, timeout_reward=0, max_rewards=500, max_time=1800):
        super().__init__(teensy)
        self.target_y = target_y
        self.joystick = Joystick(self.teensy, locations = np.array([[-1000,1000,-1000,target_y],[-1000,1000,target_y,1000]]))
        self.locations = ["base", "target"]
        self.release = release
        self.reward_location = 0 if self.release else 1
        self.hold_time = np.array(hold_time)
        self.location = 0
        self.location_time = 0
        self.rew_delivered = False
        self.last_location = 0
        self.reward = reward
        self.n_rewards = 0
        self.max_rewards = max_rewards
        self.max_time = max_time
        self.timeout_reward = timeout_reward if timeout_reward > 0 else np.Inf
        self.timeout_rewards = 0
        self.time_since_reward = 0
        self.last_reward_time = 0

    def loop(self):

        cur_time = time.time()-self.start_time
        self.location, self.location_time = self.joystick.get_location(np.max(self.hold_time))
        self.time_since_reward = cur_time - self.last_reward_time

        if (self.location == self.reward_location) & (self.location_time >= self.hold_time[self.location]):
            if not self.rew_delivered:
                self.rew_delivered = True
                self.teensy.write('water', [self.reward])
                self.teensy.write('led', [self.reward])
                self.last_reward_time = cur_time
                self.n_rewards += 1
                self.last_reward_time = cur_time
        elif self.time_since_reward > self.timeout_reward:
            self.teensy.write('water', [self.reward])
            self.teensy.write('led', [self.reward])
            self.last_reward_time = cur_time
            self.timeout_rewards += 1
            self.last_reward_time = cur_time
        elif (self.location == (not self.reward_location)) & (self.location_time >= self.hold_time[self.location]):
            self.rew_delivered = False

        print_info = {'time' : round(cur_time, 1),
                      'joystick_y' : self.teensy.read(input='joystick_y'),
                      'location' : self.locations[self.location],
                      'location time' : round(self.location_time, 1),
                      'rewards' : self.n_rewards,
                      'timeout_rewards' : self.timeout_rewards,
                      'lick' : self.teensy.read(input='lick')}

        if (self.n_rewards < self.max_rewards) & (cur_time < self.max_time):
            return True, print_info
        else:
            return False, print_info

    def get_data(self):
        input_data = self.teensy.get_input_data()
        input_dict = {}
        for i in range(len(self.teensy.inputs)):
            input_dict[self.teensy.inputs[i]] = np.array([x[i] for x in input_data])
        return {'start_time' : self.start_time,
                'target_value' : self.target_y,
                'hold_time' : self.hold_time,
                'release' : self.release,
                'reward' : self.reward,
                'timeout_reward' : self.timeout_reward,
                'n_rewards' : self.n_rewards,
                'timeout_rewards' : self.timeout_rewards,
                'session_time' : self.teensy.read(input='time')-self.start_time,
                'inputs' : input_dict,
                'outputs' : self.teensy.get_output_data()}
