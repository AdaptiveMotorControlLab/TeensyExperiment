'''
joystick FR1 task

GK 05/22/2019
'''

from . import Task
import numpy as np
import time

class LickTiming(Task):

    def __init__(self, teensy, delay=1, error_threshold=.25, reward=100, timeout_reward=0, max_rewards=500, max_time=1800):
        super().__init__(teensy)

        self.reward = reward
        self.n_rewards = 0
        self.max_rewards = max_rewards
        self.max_time = max_time
        self.timeout_reward = timeout_reward if timeout_reward > 0 else np.Inf
        self.timeout_rewards = 0
        self.time_since_reward = 0
        self.last_reward_time = 0

        self.delay = delay
        self.error_threshold = error_threshold
        self.states = np.array(["delay", "response"])
        self.state = 0
        self.state_entry = 0

        self.lick_times = [0]
        self.reward_times = []
        self.errors = 0

    def deliver_reward(self):
        self.teensy.write('water', [self.reward])
        self.teensy.write('led', [self.reward])
        self.last_reward_time = self.cur_time

    def move_to_state(self, state):
        state_num = np.where(self.states == state)[0][0]
        self.state = state_num
        self.state_entry = self.cur_time

    def loop(self):

        self.cur_time = time.time()-self.start_time
        read = self.teensy.read(-1)
        self.time_since_reward = self.cur_time - self.last_reward_time

        if self.time_since_reward > self.timeout_reward:
            self.deliver_reward()
            self.reward_times.append(self.cur_time)
            self.move_to_state("delay")
            self.timeout_rewards += 1
        elif self.states[self.state] == "delay":
            if self.cur_time-self.state_entry > self.delay:
                self.move_to_state("response")
            elif read['lick'] == 1:
                if self.cur_time-self.lick_times[-1] > self.error_threshold:
                    self.errors += 1
                self.lick_times.append(self.cur_time)
                self.move_to_state("delay")
        elif self.states[self.state] == "response":
            if read['lick'] == 1:
                self.lick_times.append(self.cur_time)
                self.reward_times.append(self.cur_time)
                self.deliver_reward()
                self.n_rewards += 1
                self.move_to_state("delay")

        print_info = {'time' : round(self.cur_time, 1),
                      'state' : self.states[self.state],
                      'state_time' : round(self.cur_time-self.state_entry,1),
                      'rewards' : self.n_rewards,
                      'errors' : self.errors,
                      'timeout_rewards' : self.timeout_rewards,
                      'lick' : self.teensy.read(input='lick')}

        if (self.n_rewards < self.max_rewards) & (self.cur_time < self.max_time):
            return True, print_info
        else:
            return False, print_info

    def get_data(self):
        input_data = self.teensy.get_input_data()
        input_dict = {}
        for i in range(len(self.teensy.inputs)):
            input_dict[self.teensy.inputs[i]] = np.array([x[i] for x in input_data])
        return {'start_time' : self.start_time,
                'timeout_reward' : self.timeout_reward,
                'n_rewards' : self.n_rewards,
                'timeout_rewards' : self.timeout_rewards,
                'errors' : self.errors,
                'session_time' : self.teensy.read(input='time')-self.start_time,
                'lick_times' : self.lick_times[1:],
                'reward_times' : self.reward_times,
                'inputs' : input_dict,
                'outputs' : self.teensy.get_output_data()}
