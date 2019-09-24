'''
cued joystick timing task

GK 05/28/2019
'''

from . import Task, Joystick
import numpy as np
import time

class LickCued(Task):

    def __init__(self, teensy, active=0, cue_time=.75, cue_sd=.25, response_window=0.25, iti=3, iti_range=2, tone_freq=4000, reward=100, timeout_reward=0, max_time=1200):
        super().__init__(teensy)

        self.active = active
        self.cue_time = cue_time
        self.cue_sd = cue_sd
        self.response_window = response_window
        self.iti = iti
        self.iti_range = iti_range
        self.trial_time = self.iti
        self.tone_freq = tone_freq

        self.reward = reward
        self.n_rewards = 0
        self.max_time = max_time
        self.timeout_reward = timeout_reward if timeout_reward > 0 else np.Inf
        self.timeout_rewards = 0
        self.time_since_reward = 0
        self.last_reward_time = 0

        self.states = np.array(["cue", "delay", "response", "late", "iti"])
        self.state = 4
        self.state_entry = 0

        self.last_lick = 0
        self.cue_error = 0
        self.delay_error = 0
        self.late_error = 0
        self.omission_error = 0
        self.cue_number = 0
        self.cue_dur = []
        self.cue_times = [0]
        self.lick_times = [0]
        self.lick_state = []
        self.lick_cue_number = []
        self.reward_times = []

    def get_random_cue(self):
        new_cue = np.random.normal(self.cue_time, self.cue_sd)
        if new_cue > self.cue_time+2*self.cue_sd:
            new_cue = self.cue_time+2*self.cue_sd
        elif new_cue < self.cue_time-2*self.cue_sd:
            new_cue = self.cue_time-2*self.cue_sd
        return new_cue

    def deliver_reward(self):
        self.teensy.write('water', [self.reward])
        if self.active:
            self.teensy.write('led', [self.reward])
        self.last_reward_time = self.cur_time

    def move_to_state(self, state):
        state_num = np.where(self.states == state)[0][0]
        self.state = state_num
        self.state_entry = self.cur_time

    def loop(self):

        # get time of session and joystick location
        self.cur_time = time.time()-self.start_time
        read = self.teensy.read(-1)
        self.time_since_reward = self.cur_time - self.last_reward_time

        '''
        Control sequence:
        1) if reward timeout, deliver reward
        2) if in iti state, move to cue state after iti s. get new random cue on transition
        3) if in cue state, deliver tone upon entry, move to delay state after cue s. if lick, move to iti
        4) if in delay state, move to response state after (cue - response window) s. if lick, move to iti
        5) if in response state, if lick deliver reward and move to iti, move to iti after 2*response_window s
        '''

        if self.time_since_reward > self.timeout_reward:
            self.deliver_reward()
            self.timeout_rewards += 1

        if self.states[self.state] == "cue":
            if not self.cue_delivered:
                self.teensy.write('tone', [self.tone_freq, int(self.cue*1000)])
                self.cue_delivered = True
                self.cue_dur.append(round(self.cue, 3))
                self.cue_times.append(time.time()-self.start_time)
                self.cue_number += 1
            if self.cur_time-self.state_entry > self.cue:
                self.move_to_state("delay")
            if (read['lick']==1) and (self.last_lick==0):
                self.lick_times.append(time.time()-self.start_time)
                self.lick_state.append("cue")
                self.lick_cue_number.append(self.cue_number)
                self.cue_error += 1
                # self.move_to_state("iti")
        elif self.states[self.state] == "delay":
            if ((self.active) and (self.cur_time-self.state_entry > self.cue-self.response_window)) or ((not self.active) and (self.cur_time-self.state_entry > self.cue)):
                self.move_to_state("response")
            if (read['lick']==1) and (self.last_lick==0):
                self.lick_times.append(time.time()-self.start_time)
                self.lick_state.append("delay")
                self.lick_cue_number.append(self.cue_number)
                self.delay_error += 1
                if self.active:
                    self.move_to_state("iti")
        elif self.states[self.state] == "response":
            if not self.active:
                self.deliver_reward()
                self.n_rewards += 1
                self.trial_time = (self.cur_time-self.cue_times[-1]) + self.iti_range*np.random.random()+(self.iti-self.iti_range/2)
                self.move_to_state("iti")
            else:
                if read['lick']==1 and (self.last_lick==0):
                    self.lick_times.append(time.time()-self.start_time)
                    self.lick_state.append("response")
                    self.lick_cue_number.append(self.cue_number)
                    self.deliver_reward()
                    self.n_rewards += 1
                    self.move_to_state("iti")
                if self.cur_time-self.state_entry > 2*self.response_window:
                    self.move_to_state("late")
        elif self.states[self.state] == "late":
            if read['lick']==1:
                self.lick_times.append(time.time()-self.start_time)
                self.lick_state.append("late")
                self.lick_cue_number.append(self.cue_number)
                self.late_error += 1
                self.move_to_state("iti")
            elif self.cur_time-self.cue_times[-1] > self.trial_time:
                self.omission_error += 1
                self.move_to_state("iti")
        elif self.states[self.state] == "iti":
            if self.cur_time-self.cue_times[-1] > self.trial_time:
                self.move_to_state("cue")
                self.cue = self.get_random_cue()
                self.cue_delivered = False
            if (read['lick']==1) and (self.last_lick==0):
                self.lick_times.append(time.time()-self.start_time)
                self.lick_state.append("iti")
                self.lick_cue_number.append(self.cue_number)

        self.last_lick = read['lick']

        if self.active:
            print_info = {'time' : round(self.cur_time, 1),
                          'state' : self.states[self.state],
                          'state time' : round(self.cur_time-self.state_entry, 1),
                          'lick' :self.teensy.read(input='lick'),
                          'cues' : self.cue_number,
                          'rewards' : self.n_rewards,
                          'cue errors' : self.cue_error,
                          'delay errors' : self.delay_error,
                          'late errors' : self.late_error,
                          'omission errors' : self.omission_error,
                          'timeout_rewards' : self.timeout_rewards}
        else:
            print_info = {'time' : round(self.cur_time, 1),
                          'state' : self.states[self.state],
                          'state time' : round(self.cur_time-self.state_entry, 1),
                          'lick' :self.teensy.read(input='lick'),
                          'cues' : self.cue_number,
                          'rewards' : self.n_rewards}

        if self.cur_time < self.max_time:
            return True, print_info
        else:
            return False, print_info

    def get_data(self):
        input_data = self.teensy.get_input_data()
        input_dict = {}
        for i in range(len(self.teensy.inputs)):
            input_dict[self.teensy.inputs[i]] = np.array([x[i] for x in input_data])
        return {'start_time' : self.start_time,
                'active' : self.active,
                'cue_time' : self.cue_time,
                'cue_sd' : self.cue_sd,
                'response_window' : self.response_window,
                'iti' : self.iti,
                'iti_range' : self.iti_range,
                'trial_time' : self.trial_time,
                'tone_frequency' : self.tone_freq,
                'reward' : self.reward,
                'timeout_reward_time' : self.timeout_reward,
                'n_rewards' : self.n_rewards,
                'timeout_rewards' : self.timeout_rewards,
                'cue_errors' : self.cue_error,
                'delay_errors' : self.delay_error,
                'late_errors' : self.late_error,
                'omission_errors' : self.omission_error,
                'session_time' : self.teensy.read(input='time')-self.start_time,
                'cue_duration' : self.cue_dur,
                'cue_times' : self.cue_times[1:],
                'lick_times' : self.lick_times[1:],
                'lick_state' : self.lick_state,
                'lick_cue_number' : self.lick_cue_number,
                'inputs' : input_dict,
                'outputs' : self.teensy.get_output_data()}
