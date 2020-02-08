'''
uncued and cued lick timing tasks

GK 07/02/2019
'''

from . import Task
import numpy as np
import time

class PassiveTiming(Task):

    def __init__(self, teensy, interval=10, interval_range=2, rew_tone=1, rew_freq=4000, reward=100, max_time=600):
        super().__init__(teensy)

        self.interval = interval
        self.interval_range = interval_range
        self.rew_tone = rew_tone
        self.rew_freq = rew_freq
        self.reward = reward
        self.max_time = max_time

        self.states = np.array(["reward", "delay"])
        self.cur_time = 0
        self.move_to_state("reward")
        self.last_lick = 0

        self.lick_times = []
        self.rew_times = []
        self.n_consumed = 0
        self.reward_delivered = False

    def deliver_reward(self, give_reward=True):
        if give_reward:
            self.teensy.write('water', [self.reward])
        if self.rew_tone:
            self.teensy.write('tone', [self.rew_freq, 250])
        self.rew_times.append(self.cur_time)


    def loop(self):

        # get time of session
        self.cur_time = time.time()-self.start_time
        read = self.teensy.read(-1)

        if (read["lick"] == 1) and (self.last_lick == 0):
            self.lick_times.append(self.cur_time)
            if self.reward_delivered:
                self.n_consumed += 1
            self.reward_delivered = False

        if self.states[self.state] == "reward":

            if not self.reward_delivered:
                self.deliver_reward()
                self.reward_delivered = True
            else:
                self.deliver_reward(False)

            self.this_delay = self.uniform_random(self.interval, self.interval_range)
            self.move_to_state("delay")

        elif self.states[self.state] == "delay":

            if self.cur_time-self.state_entry > self.this_delay:
                self.move_to_state("reward")


        self.last_lick = read['lick']

        print_info = {'time' : round(self.cur_time, 1),
                      'state' : self.states[self.state],
                      'state time' : round(self.cur_time-self.state_entry, 1),
                      'lick' :self.teensy.read(input='lick'),
                      'rewards' : len(self.rew_times),
                      'consumed' : self.n_consumed}

        if self.cur_time < self.max_time:
            return True, print_info
        else:
            return False, print_info

    def get_data(self):
        return {'start_time' : self.start_time,
                'interval' : self.interval,
                'interval_range' : self.interval_range,
                'reward times' : self.rew_times,
                'lick_times' : self.lick_times,
                'states' : self.state_session,
                'state_times' : self.state_entries}
