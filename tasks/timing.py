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


class ActiveTiming(Task):

    def __init__(self, teensy, session_label="", delay=1.25, epoch_times=900, p_opto_trial=0.0, opto_pre_delay=.375, opto_post_delay=1, opto_post_response=0.2, opto_stim_freq=50, opto_pulse_dur=5, error_threshold=.5, reward=250):
        super().__init__(teensy)

        self.session_label = session_label
        self.epoch_times = epoch_times if type(epoch_times) is list else [epoch_times]
        self.epoch_times = np.cumsum(epoch_times)
        self.error_threshold = error_threshold
        self.reward = reward

        # argument check
        check = True
        n_epochs = len(self.epoch_times)
        if type(delay) is list:
            if len(delay) != n_epochs:
                check = False
        if type(p_opto_trial) is list:
            if len(p_opto_trial) != n_epochs:
                check = False
        if type(opto_pre_delay) is list:
            if len(opto_pre_delay) != n_epochs:
                check = False
        if type(opto_post_delay) is list:
            if len(opto_post_delay) != n_epochs:
                check = False
        if type(opto_post_response) is list:
            if len(opto_post_response) != n_epochs:
                check = False
        if type(opto_stim_freq) is list:
            if len(opto_stim_freq) != n_epochs:
                check = False
        if type(opto_pulse_dur) is list:
            if len(opto_puse_dur) != n_epochs:
                check = False
        if not check:
            raise Exception('Arguments have incorrect lengths!')

        self.delay = delay if type(delay) is list else [delay for n in range(n_epochs)]
        self.p_opto_trial = p_opto_trial if type(p_opto_trial) is list else [p_opto_trial for n in range(n_epochs)]
        self.opto_pre_delay = opto_pre_delay if type(opto_pre_delay) is list else [opto_pre_delay for n in range(n_epochs)]
        self.opto_post_delay = opto_post_delay if type(opto_post_delay) is list else [opto_post_delay for n in range(n_epochs)]
        self.opto_post_response = opto_post_response if type(opto_post_response) is list else [opto_post_response for n in range(n_epochs)]
        self.opto_stim_freq = opto_stim_freq if type(opto_stim_freq) is list else [opto_stim_freq for n in range(n_epochs)]
        self.opto_pulse_dur = opto_pulse_dur if type(opto_pulse_dur) is list else [opto_pulse_dur for n in range(n_epochs)]

        self.states = np.array(["delay", "response"])
        self.move_to_state("response")
        self.state_entry = 0
        self.epoch = 0
        self.this_opto_trial = False
        self.laser_on = False
        self.laser_response = False

        self.lick_times = [0]
        self.reward_times = []
        self.error_times = []
        self.response_time = []
        self.opto_trial = []
        self.iri = []
        self.delay_at_response = []
        self.n_rewards = 0
        self.n_errors = 0
        self.last_lick = 0

    def deliver_reward(self):
        self.teensy.write('water', [self.reward])

    def count_response(self):
        self.response_time.append(self.cur_time)
        self.iri.append(self.cur_time-self.lick_times[-1])
        self.delay_at_response.append(self.delay[self.epoch])
        self.opto_trial.append(self.this_opto_trial)

    def loop(self):

        '''
        Control sequence for uncued timing:
        1) if in delay state, wait for delay and move to response. if lick, move to delay
        2) if in response state, deliver reward and move to delay on lick
        '''

        self.cur_time = time.time()-self.start_time
        read = self.teensy.read(-1)

        if self.states[self.state] == "delay":

            if (read['lick'] == 1) and (self.last_lick == 0):
                if self.cur_time-self.lick_times[-1] > self.error_threshold:
                    self.count_response()
                    self.error_times.append(self.cur_time)
                    self.n_errors += 1
                self.lick_times.append(self.cur_time)
                if self.laser_on:
                    self.laser_response = True
                self.move_to_state("delay")
            elif (self.laser_response) and (self.cur_time-self.state_entry > self.opto_post_response[self.epoch]):
                self.teensy.write('opto_ttl', [0,0,0])
                self.laser_on = False
                self.laser_response = False
            elif (self.this_opto_trial) and (not self.laser_on) and (self.cur_time-self.state_entry > self.delay[self.epoch]-self.opto_pre_delay[self.epoch]):
                self.teensy.write('opto_ttl', [int(self.opto_stim_freq[self.epoch]), int(self.opto_pulse_dur[self.epoch]), int(2e6)])
                self.laser_on = True
            elif self.cur_time-self.state_entry > self.delay[self.epoch]:
                self.move_to_state("response")

        elif self.states[self.state] == "response":

            if (self.laser_on) and (self.cur_time-self.state_entry > self.opto_post_delay[self.epoch]):
                self.teensy.write('opto_ttl', [0, 0, 0])
                self.laser_on = False

            if read['lick'] == 1:
                self.deliver_reward()
                self.count_response()
                if self.laser_on:
                    self.laser_response = True
                self.lick_times.append(self.cur_time)
                self.reward_times.append(self.cur_time)
                self.n_rewards += 1
                self.move_to_state("delay")
                self.this_opto_trial = np.random.random() < self.p_opto_trial[self.epoch]

        self.last_lick = read['lick']

        print_info = {'time' : round(self.cur_time, 1),
                      'interval' : self.delay[self.epoch],
                      'state' : self.states[self.state],
                      'state_time' : round(self.cur_time-self.state_entry,1),
                      'lick' : int(self.teensy.read(input='lick')),
                      'rewards' : self.n_rewards,
                      'errors' : self.n_errors,
                      'opto_trial' : int(self.this_opto_trial)}

        if self.cur_time > self.epoch_times[self.epoch]:
            self.epoch += 1

        if self.epoch < len(self.epoch_times):
            return True, print_info
        else:
            return False, print_info

    def get_data(self):
        return {'session_label' : self.session_label,
                'start_time' : self.start_time,
                'delay' : np.array(self.delay),
                'epoch_times' : np.array(self.epoch_times),
                'p_opto_trial' : np.array(self.p_opto_trial),
                'opto_pre_delay' : np.array(self.opto_pre_delay),
                'opto_post_delay' : np.array(self.opto_post_delay),
                'opto_post_response' : np.array(self.opto_post_response),
                'opto_stim_freq' : np.array(self.opto_stim_freq),
                'opto_pulse_dur' : np.array(self.opto_pulse_dur),
                'error_threshold' : self.error_threshold,
                'session_time' : self.teensy.read(input='time')-self.start_time,
                'lick_times' : np.array(self.lick_times[1:]),
                'reward_times' : np.array(self.reward_times),
                'error_times' : np.array(self.error_times),
                'response_time' : np.array(self.response_time),
                'iri' : np.array(self.iri),
                'delay_at_response' : np.array(self.delay_at_response),
                'opto_trial' : np.array(self.opto_trial)}


class Go(Task):

    def __init__(self, teensy, active=1, cue_time=0.6, cue_range=0.0, response_window=0.5, adapt_window=0, min_delay=0.0, late_buffer=4.0, iti=4.0, iti_range=1.0, rew_freq=4000, error_freq=8000, reward=100, max_time=1800):
        super().__init__(teensy)

        self.active = active
        self.cue_time = cue_time
        self.cue_range = cue_range
        self.response_window = response_window if self.active else 0.0
        self.adapt_window = adapt_window if self.active else 0
        self.min_delay = min_delay
        self.late_buffer = late_buffer
        self.iti = iti
        self.iti_range = iti_range
        self.rew_freq = rew_freq
        self.error_freq = error_freq
        self.reward = reward
        self.max_time = max_time

        self.cur_time = 0
        self.states = np.array(["delay", "target", "late", "omit", "iti", "timeout"])
        self.move_to_state("delay")

        self.trials = 0
        self.delay_error = 0
        self.n_rewards = 0
        self.late_error = 0
        self.omission_error = 0

        self.delay_cue = False
        self.last_iti = False
        self.last_timeout = False
        self.reward_delivered = False
        self.last_lick = 0

        self.cue_durs = []
        self.go_times = []
        self.response_windows = []
        self.lick_times = []
        self.reward_times = []

    def deliver_reward(self, give_water=True):
        if give_water:
            self.teensy.write('water', [self.reward])
        self.teensy.write('tone', [self.rew_freq, 250])
        self.reward_times.append(self.cur_time)
        self.last_reward_time = self.cur_time
        if self.adapt_window:
            self.response_window -= .01

    def commit_error(self, adapt=False):
        self.teensy.write('tone', [self.error_freq, 100])
        if adapt:
            self.response_window += .01

    def loop(self):

        # get time of session and joystick location
        self.cur_time = time.time()-self.start_time
        read = self.teensy.read(-1)

        if (read['lick']==1) and (self.last_lick==0):
            self.lick_times.append(self.cur_time)
            self.reward_delivered = False

        '''
        control sequence
        '''

        if self.states[self.state] == "delay":

            if not self.delay_cue:
                self.cue_durs.append(self.uniform_random(self.cue_time, self.cue_range))
                self.teensy.write('led_right', [int(2e6)])
                self.go_times.append(self.cur_time)
                self.response_windows.append(self.response_window)
                self.delay_cue = True
                self.trials += 1

            if (self.cur_time-self.state_entry > (self.cue_durs[-1]-self.cue_durs[-1]*self.response_window)) and (self.cur_time-self.state_entry > self.min_delay):
                self.move_to_state("target")

            if (self.active) and (read['lick']==1):
                self.commit_error(self.adapt_window)
                self.move_to_state("timeout")
                self.delay_error += 1

        if self.states[self.state] == "target":

            if not self.active:
                self.deliver_reward(not self.reward_delivered)
                self.move_to_state("iti")
                self.reward_delivered = True
            else:
                if read['lick']==1:
                    self.deliver_reward()
                    self.move_to_state("iti")
                    self.n_rewards += 1

                if self.cur_time-self.state_entry > (2*self.cue_durs[-1]*self.response_window):
                    self.move_to_state("late")

        if self.states[self.state] == "late":

            if read['lick']==1:
                self.late_error += 1
                self.commit_error(self.adapt_window)
                self.move_to_state("timeout")

            if self.cur_time-self.state_entry > self.late_buffer*self.cue_durs[-1]*self.response_window:
                self.move_to_state("omit")

        if self.states[self.state] == "omit":

            if read['lick']==1:
                self.omission_error += 1
                self.commit_error()
                self.move_to_state("timeout")

        if self.states[self.state] == "iti":

            if self.delay_cue:
                self.teensy.write('led_right', [0])
                self.delay_cue = False

            if not self.last_iti:
                self.this_iti = self.uniform_random(self.iti, self.iti_range)
                self.last_iti = True

            if self.cur_time-self.state_entry > self.this_iti:
                self.move_to_state("delay")
                self.last_iti = False

        if self.states[self.state] == "timeout":

            if self.delay_cue:
                self.teensy.write('led_right', [0])
                self.delay_cue = False

            if not self.last_timeout:
                self.this_timeout = self.uniform_random(self.iti, self.iti_range)
                self.last_timeout = True

            if self.cur_time-self.state_entry > self.this_timeout:
                self.move_to_state("iti")
                self.last_timeout = False


        self.last_lick = read['lick']

        if self.active:
            print_info = {'time' : round(self.cur_time, 1),
                          'state' : self.states[self.state],
                          'state time' : round(self.cur_time-self.state_entry, 1),
                          'lick' :self.teensy.read(input='lick'),
                          'response_window' : round(self.response_window, 2),
                          'trials' : self.trials,
                          'rewards' : self.n_rewards,
                          'delay errors' : self.delay_error,
                          'late errors' : self.late_error,
                          'omission errors' : self.omission_error}
        else:
            print_info = {'time' : round(self.cur_time, 1),
                          'state' : self.states[self.state],
                          'state time' : round(self.cur_time-self.state_entry, 1),
                          'lick' :self.teensy.read(input='lick'),
                          'trials' : self.trials}


        if self.cur_time < self.max_time:
            return True, print_info
        else:
            return False, print_info

    def get_data(self):
        return {'start_time' : self.start_time,
                'cue_time' : self.cue_time,
                'cue_range' : self.cue_range,
                'response_window' : self.response_windows,
                'iti' : self.iti,
                'iti_range' : self.iti_range,
                'late_buffer' : self.late_buffer,
                'reward' : self.reward,
                'n_rewards' : self.n_rewards,
                'delay_errors' : self.delay_error,
                'late_errors' : self.late_error,
                'omission_errors' : self.omission_error,
                'session_time' : self.teensy.read(input='time')-self.start_time,
                'go_times' : self.go_times,
                'cue_durs' : self.cue_durs,
                'lick_times' : self.lick_times,
                'states' : self.state_session,
                'state_times' : self.state_entries}


class SetGo(Task):

    def __init__(self, teensy, active=1, cue_time=0.6, cue_range=0.0, response_window=0.5, adapt_window=0, min_delay=0.0, set_time=0.2, adapt_set=0, min_set=0.15, late_buffer=4.0, iti=4.0, iti_range=1.0, rew_freq=4000, error_freq=8000, reward=100, max_time=1800):
        super().__init__(teensy)

        self.active = active
        self.cue_time = cue_time
        self.cue_range = cue_range
        self.response_window = response_window if self.active else 0.0
        self.adapt_window = adapt_window if self.active else 0
        self.set_time = set_time
        self.adapt_set = adapt_set if self.active else 0
        self.min_set = min_set
        self.min_delay = min_delay
        self.late_buffer = late_buffer
        self.iti = iti
        self.iti_range = iti_range
        self.rew_freq = rew_freq
        self.error_freq = error_freq
        self.reward = reward
        self.max_time = max_time

        self.states = np.array(["set", "delay", "target", "late", "omit", "iti", "timeout"])
        self.state = 0
        self.state_entry = 0

        self.trials = 0
        self.set_error = 0
        self.delay_error = 0
        self.n_rewards = 0
        self.late_error = 0
        self.omission_error = 0

        self.set_cue = False
        self.delay_cue = False
        self.last_iti = False
        self.last_timeout = False
        self.reward_delivered = False
        self.last_lick = 0

        self.cue_durs = []
        self.set_times = []
        self.go_times = []
        self.response_windows = []
        self.lick_times = []
        self.reward_times = []

    def deliver_reward(self, give_water=True):
        if give_water:
            self.teensy.write('water', [self.reward])
        self.teensy.write('tone', [self.rew_freq, 1000])
        self.reward_times.append(self.cur_time)
        self.last_reward_time = self.cur_time
        if self.adapt_window:
            self.response_window -= .01

    def commit_error(self, adapt=False):
        self.teensy.write('tone', [self.error_freq, 200])
        if adapt:
            self.response_window += .01

    def loop(self):

        # get time of session and joystick location
        self.cur_time = time.time()-self.start_time
        read = self.teensy.read(-1)

        if (read['lick']==1) and (self.last_lick==0):
            self.lick_times.append(self.cur_time)
            self.reward_delivered = False

        '''
        control sequence
        '''

        if self.states[self.state] == "set":

            if not self.set_cue:
                self.cue_durs.append(self.uniform_random(self.cue_time, self.cue_range))
                if not self.adapt_set:
                    self.set_time = self.cue_durs[-1]
                self.teensy.write('led_center', [int(2e6)])
                self.set_times.append(self.cur_time)
                self.set_cue = True
                self.trials += 1

            if self.cur_time-self.state_entry > self.set_time:
                self.move_to_state("delay")

            if read['lick']==1:
                self.commit_error()
                self.move_to_state("timeout")
                self.set_error += 1
                if self.adapt_set:
                    self.set_time -= .01

        if self.states[self.state] == "delay":

            if not self.delay_cue:
                self.teensy.write('led_right', [int(2e6)])
                self.go_times.append(self.cur_time)
                self.response_windows.append(self.response_window)
                self.delay_cue = True

            if (self.cur_time-self.state_entry > (self.cue_durs[-1]-self.cue_durs[-1]*self.response_window)) and (self.cur_time-self.state_entry > self.min_delay):
                self.move_to_state("target")

            if (self.active) and (read['lick']==1):
                self.commit_error(self.adapt_window)
                self.move_to_state("timeout")
                self.delay_error += 1

        if self.states[self.state] == "target":

            if not self.active:
                self.deliver_reward(not self.reward_delivered)
                self.move_to_state("iti")
                self.reward_delivered = True
            else:
                if read['lick']==1:
                    self.deliver_reward()
                    if self.adapt_set:
                        if self.set_time > self.min_set:
                            self.set_time += .01
                    self.move_to_state("iti")
                    self.n_rewards += 1

                if self.cur_time-self.state_entry > (2*self.cue_durs[-1]*self.response_window):
                    self.move_to_state("late")

        if self.states[self.state] == "late":

            if read['lick']==1:
                self.late_error += 1
                self.commit_error(self.adapt_window)
                self.move_to_state("timeout")

            if self.cur_time-self.state_entry > self.late_buffer*self.cue_durs[-1]*self.response_window:
                self.move_to_state("omit")

        if self.states[self.state] == "omit":

            if read['lick']==1:
                self.omission_error += 1
                self.commit_error()
                self.move_to_state("timeout")

        if self.states[self.state] == "iti":

            if self.set_cue:
                self.teensy.write('led_center', [0])
                self.set_cue = False

            if self.delay_cue:
                self.teensy.write('led_right', [0])
                self.delay_cue = False

            if not self.last_iti:
                self.this_iti = self.uniform_random(self.iti, self.iti_range)
                self.last_iti = True

            if self.cur_time-self.state_entry > self.this_iti:
                self.move_to_state("set")
                self.last_iti = False

        if self.states[self.state] == "timeout":

            if self.set_cue:
                self.teensy.write('led_center', [0])
                self.set_cue = False

            if self.delay_cue:
                self.teensy.write('led_right', [0])
                self.delay_cue = False

            if not self.last_timeout:
                self.this_timeout = self.uniform_random(self.iti, self.iti_range)
                self.last_timeout = True

            if self.cur_time-self.state_entry > self.this_timeout:
                self.move_to_state("iti")
                self.last_timeout = False


        self.last_lick = read['lick']

        if self.active:
            print_info = {'time' : round(self.cur_time, 1),
                          'state' : self.states[self.state],
                          'state time' : round(self.cur_time-self.state_entry, 1),
                          'lick' :self.teensy.read(input='lick'),
                          'response_window' : round(self.response_window, 2),
                          'set time' : round(self.set_time, 2),
                          'trials' : self.trials,
                          'rewards' : self.n_rewards,
                          'set errors' : self.set_error,
                          'delay errors' : self.delay_error,
                          'late errors' : self.late_error,
                          'omission errors' : self.omission_error}
        else:
            print_info = {'time' : round(self.cur_time, 1),
                          'state' : self.states[self.state],
                          'state time' : round(self.cur_time-self.state_entry, 1),
                          'lick' :self.teensy.read(input='lick'),
                          'trials' : self.trials,
                          'set errors' : self.set_error}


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
                'cue_time' : self.cue_time,
                'cue_range' : self.cue_range,
                'response_window' : self.response_windows,
                'iti' : self.iti,
                'iti_range' : self.iti_range,
                'late_buffer' : self.late_buffer,
                'reward' : self.reward,
                'n_rewards' : self.n_rewards,
                'set_errors' : self.set_error,
                'delay_errors' : self.delay_error,
                'late_errors' : self.late_error,
                'omission_errors' : self.omission_error,
                'session_time' : self.teensy.read(input='time')-self.start_time,
                'cue_durs' : self.cue_durs,
                'go_times' : self.go_times,
                'lick_times' : self.lick_times,
                'states' : self.state_session,
                'state_times' : self.state_entries,
                'inputs' : input_dict,
                'outputs' : self.teensy.get_output_data()}


class ReadyGo(Task):

    def __init__(self, teensy, cue_time=0.6, response_window=0.5, adapt_window=0, ready_time=.5, ready_time_range=.25, min_delay=0.0, iti=4.0, iti_range=1.0, rew_freq=4000, error_freq=8000, reward=100, max_time=1800):
        super().__init__(teensy)

        self.cue_time = cue_time
        self.response_window = response_window
        self.adapt_window = adapt_window
        self.ready_time = ready_time
        self.ready_time_range = ready_time_range
        self.min_delay = min_delay
        self.iti = iti
        self.iti_range = iti_range
        self.rew_freq = rew_freq
        self.error_freq = error_freq
        self.reward = reward
        self.max_time = max_time

        self.states = np.array(["ready", "delay", "target", "late", "omit", "iti", "timeout"])
        self.state = 0
        self.state_entry = 0

        self.trials = 0
        self.delay_error = 0
        self.n_rewards = 0
        self.late_error = 0
        self.omission_error = 0

        self.ready_cue = False
        self.delay_cue = False
        self.last_iti = False
        self.last_timeout = False
        self.last_lick = 0

        self.ready_times = []
        self.go_times = []
        self.response_windows = []
        self.lick_times = []
        self.reward_times = []

    def deliver_reward(self):
        self.teensy.write('water', [self.reward])
        self.teensy.write('tone', [self.rew_freq, 1000])
        self.reward_times.append(self.cur_time)
        self.last_reward_time = self.cur_time
        if self.adapt_window:
            self.response_window -= .01

    def commit_error(self, adapt=False):
        self.teensy.write('tone', [self.error_freq, 200])
        if adapt:
            self.response_window += .01

    def loop(self):

        # get time of session and joystick location
        self.cur_time = time.time()-self.start_time
        read = self.teensy.read(-1)

        '''
        control sequence
        '''

        if self.states[self.state] == "ready":
            if not self.ready_cue:
                self.this_ready = self.uniform_random(self.ready_time, self.ready_time_range)
                self.teensy.write('led_left', [int(2e6)])
                self.ready_times.append(self.cur_time)
                self.ready_cue = True
                self.trials += 1

            if (self.cur_time-self.state_entry > self.this_ready):
                self.move_to_state("delay")

            if (read["lick"]==1) and (self.last_lick==0):
                self.lick_times.append(self.cur_time)

        elif self.states[self.state] == "delay":

            if not self.delay_cue:
                self.teensy.write('led_right', [int(2e6)])
                self.go_times.append(self.cur_time)
                self.response_windows.append(self.response_window)
                self.delay_cue = True

            if (self.cur_time-self.state_entry > (self.cue_time-self.cue_time*self.response_window)) and (self.cur_time-self.state_entry > self.min_delay):
                self.move_to_state("target")

            if read['lick']==1:
                self.lick_times.append(self.cur_time)
                self.commit_error(self.adapt_window)
                self.move_to_state("timeout")
                self.delay_error += 1

        if self.states[self.state] == "target":

            if read['lick']==1:
                self.lick_times.append(self.cur_time)
                self.deliver_reward()
                self.move_to_state("iti")
                self.n_rewards += 1

            if self.cur_time-self.state_entry > (2*self.cue_time*self.response_window):
                self.move_to_state("late")

        if self.states[self.state] == "late":

            if read['lick']==1:
                self.lick_times.append(self.cur_time)
                self.late_error += 1
                self.commit_error(self.adapt_window)
                self.move_to_state("timeout")

            if self.cur_time-self.state_entry < 2*self.cue_time*self.response_window:
                self.move_to_state("omit")

        if self.states[self.state] == "omit":

            if read['lick']==1:
                self.lick_times.append(self.cur_time)
                self.omission_error += 1
                self.commit_error()
                self.move_to_state("timeout")

        if self.states[self.state] == "iti":

            if self.ready_cue:
                self.teensy.write('led_left', [0])
                self.ready_cue = False
            if self.delay_cue:
                self.teensy.write('led_right', [0])
                self.delay_cue = False

            if not self.last_iti:
                self.this_iti = self.uniform_random(self.iti, self.iti_range)
                self.last_iti = True

            if self.cur_time-self.state_entry > self.this_iti:
                self.move_to_state("ready")
                self.last_iti = False

            if (read['lick']==1) and (self.last_lick==0):
                self.lick_times.append(self.cur_time)

        if self.states[self.state] == "timeout":

            if self.ready_cue:
                self.teensy.write('led_left', [0])
                self.ready_cue = False
            if self.delay_cue:
                self.teensy.write('led_right', [0])
                self.delay_cue = False

            if not self.last_timeout:
                self.this_timeout = self.uniform_random(self.iti, self.iti_range)
                self.last_timeout = True

            if self.cur_time-self.state_entry > self.this_timeout:
                self.move_to_state("iti")
                self.last_timeout = False

            if (read['lick']==1) and (self.last_lick==0):
                self.lick_times.append(self.cur_time)

        self.last_lick = read['lick']

        print_info = {'time' : round(self.cur_time, 1),
                      'state' : self.states[self.state],
                      'state time' : round(self.cur_time-self.state_entry, 1),
                      'lick' :self.teensy.read(input='lick'),
                      'response_window' : round(self.response_window, 2),
                      'trials' : self.trials,
                      'rewards' : self.n_rewards,
                      'delay errors' : self.delay_error,
                      'late errors' : self.late_error,
                      'omission errors' : self.omission_error}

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
                'cue_time' : self.cue_time,
                'response_window' : self.response_windows,
                'iti' : self.iti,
                'iti_range' : self.iti_range,
                'reward' : self.reward,
                'n_rewards' : self.n_rewards,
                'delay_errors' : self.delay_error,
                'late_errors' : self.late_error,
                'omission_errors' : self.omission_error,
                'session_time' : self.teensy.read(input='time')-self.start_time,
                'go_times' : self.go_times,
                'lick_times' : self.lick_times,
                'states' : self.state_session,
                'state_times' : self.state_entries,
                'inputs' : input_dict,
                'outputs' : self.teensy.get_output_data()}


class ReadySetGo(Task):

    def __init__(self, teensy, cue_time=.6, cue_range=.2, response_window=0.5, adapt_window=0, iti=2, iti_range=1, timeout=2, timeout_range=1, hold_for_cue=1.25, hold_range=0.75, min_delay=0.2, reward=100, timeout_reward=0, max_time=1800, rew_freq=4000, error_freq=10000):
        super().__init__(teensy)

        self.cue_time = cue_time
        self.cue_range = cue_range
        self.response_window = response_window
        self.adapt_window = adapt_window
        self.iti = iti
        self.iti_range = iti_range
        self.timeout = timeout
        self.timeout_range = timeout_range
        self.hold_for_cue = hold_for_cue
        self.hold_range = hold_range
        self.min_delay = min_delay
        self.rew_freq = rew_freq
        self.error_freq = error_freq

        self.reward = reward
        self.rewards = 0
        self.max_time = max_time
        self.timeout_reward = timeout_reward if timeout_reward > 0 else np.Inf
        self.timeout_rewards = 0
        self.time_since_reward = 0
        self.last_reward_time = 0

        self.states = np.array(["ready", "set", "delay", "target", "late", "iti", "timeout"])
        self.state = 0
        self.state_entry = 0

        self.last_lick = 0
        self.set_error = 0
        self.delay_error = 0
        self.late_error = 0
        self.ready_error = 0
        self.timeout_error = 0
        self.omission_error = 0
        self.trial = 0
        self.ready_times = []
        self.hold_times = []
        self.set_times = [0]
        self.set_durs = []

        self.lick_times = [0]
        self.reward_times = []

        self.ready_on = False
        self.set_on = False
        self.delay_on = False
        self.new_iti = True
        self.new_timeout = True

    def get_random_hold(self):
        return self.hold_for_cue + 2*self.hold_range*(np.random.random()-0.5)

    def get_random_cue(self):
         return self.cue_time + 2*self.cue_range*(np.random.random()-0.5)

    def get_random_iti(self):
        return self.iti + 2*self.iti_range*(np.random.random()-0.5)

    def get_random_timeout(self):
        return self.timeout + 2*self.timeout_range*(np.random.random()-0.5)

    def deliver_reward(self):
        self.teensy.write('water', [self.reward])
        self.teensy.write('tone', [self.rew_freq, 1000])
        self.reward_times.append(self.cur_time)
        self.last_reward_time = self.cur_time
        if self.adapt_window:
            self.response_window -= .01

    def move_to_state(self, state):
        state_num = np.where(self.states == state)[0][0]
        self.state = state_num
        self.state_entry = self.cur_time

    def commit_error(self):
        self.teensy.write('tone', [self.error_freq, 100])
        if self.adapt_window:
            self.response_window += .01

    def loop(self):

        # get time of session and joystick location
        self.cur_time = time.time()-self.start_time
        read = self.teensy.read(-1)
        self.time_since_reward = self.cur_time - self.last_reward_time

        '''
        Control sequence for ready-set-go task:
        1) ready cue turns on, wait until mouse stops licking for 'hold_for_cue' s
        2) set cue turns on. if lick during set cue error recorded and move to iti else move to delay after 'cue' s.
        3) delay light turns on. if lick move to iti else move to target after 'cue'-'response_window' s
        4) if lick deliver reward and move to iti, else move to late after 2*'response_window' s
        5) if lick record error and move to iti else move to ready for next trial after 'trial_time'
        6) from iti, move to ready after 'trial_time'
        '''

        if self.time_since_reward > self.timeout_reward:
            self.deliver_reward()
            self.timeout_rewards += 1

        if self.states[self.state] == 'ready':
            if not self.ready_on:
                self.this_hold = self.get_random_hold()
                self.hold_times .append(self.this_hold)
                self.ready_times.append(self.cur_time)
                self.teensy.write('led_left', [int(2e6)])
                self.ready_on = True
            elif (self.cur_time-self.state_entry > self.this_hold):# and (self.cur_time-self.lick_times[-1] > self.this_hold):
                self.move_to_state('set')

            if (read['lick']==1) and (self.last_lick==0):
                self.lick_times.append(self.cur_time)
                self.ready_error += 1

        elif self.states[self.state] == 'set':

            if not self.set_on:
                self.trial += 1
                self.cue = self.get_random_cue()
                self.set_times.append(self.cur_time)
                self.set_durs.append(self.cue)
                self.teensy.write('led_center', [int(2e6)])
                self.set_on = True
            elif self.cur_time-self.state_entry > self.cue:
                self.move_to_state('delay')

            if (read['lick']==1) and (self.last_lick==0):
                self.lick_times.append(self.cur_time)
                self.commit_error()
                self.set_error += 1
                self.move_to_state('timeout')

        elif self.states[self.state] == 'delay':

            if not self.delay_on:
                self.teensy.write('led_right', [int(2e6)])
                self.delay_on = True
            if (self.cur_time-self.state_entry > self.cue-self.cue*self.response_window) and (self.cur_time-self.state_entry > self.min_delay):
                self.move_to_state('target')

            if (read['lick']==1) and (self.last_lick==0):
                self.lick_times.append(self.cur_time)
                self.commit_error()
                self.delay_error += 1
                self.move_to_state('timeout')

        elif self.states[self.state] == 'target':

            if (read['lick']==1) and (self.last_lick==0):
                self.lick_times.append(self.cur_time)
                self.deliver_reward()
                self.rewards += 1
                self.move_to_state('iti')
            elif self.cur_time - self.state_entry > 2*self.cue*self.response_window:
                self.move_to_state('late')

        elif self.states[self.state] == 'late':

            if read['lick']==1:
                self.lick_times.append(self.cur_time)
                self.commit_error()
                self.late_error += 1
                self.move_to_state('timeout')
            elif self.cur_time-self.set_times[-1] > 2*self.cue*self.response_window:
                self.omission_error += 1
                self.move_to_state('iti')

        elif self.states[self.state] == 'timeout':

            if self.new_timeout:
                self.this_timeout = self.get_random_timeout()
                self.new_timeout = False

            if self.ready_on:
                self.teensy.write('led_left', [0])
                self.ready_on = False
            if self.set_on:
                self.teensy.write('led_center', [0])
                self.set_on = False
            if self.delay_on:
                self.teensy.write('led_right', [0])
                self.delay_on = False

            if (self.cur_time-self.state_entry > self.this_timeout) and (self.cur_time-self.lick_times[-1] > self.this_timeout):
                self.move_to_state('iti')
                self.new_timeout = True

            if (read['lick']==1) and (self.last_lick==0):
                self.lick_times.append(self.cur_time)
                self.commit_error()
                self.timeout_error += 1

        elif self.states[self.state] == 'iti':

            if self.new_iti:
                self.this_iti = self.get_random_iti()
                self.new_iti = False

            if self.ready_on:
                self.teensy.write('led_left', [0])
                self.ready_on = False
            if self.set_on:
                self.teensy.write('led_center', [0])
                self.set_on = False
            if self.delay_on:
                self.teensy.write('led_right', [0])
                self.delay_on = False

            if (self.cur_time-self.state_entry > self.this_iti):
                self.move_to_state('ready')
                self.new_iti = True

            if (read['lick']==1) and (self.last_lick==0):
                self.lick_times.append(self.cur_time)


        self.last_lick = read['lick']

        print_info = {'time' : round(self.cur_time, 1),
                      'state' : self.states[self.state],
                      'state time' : round(self.cur_time-self.state_entry, 1),
                      'lick' :self.teensy.read(input='lick'),
                      'response_window' : round(self.response_window, 1),
                      'cues' : self.trial,
                      'rewards' : self.rewards,
                      'set errors' : self.set_error,
                      'delay errors' : self.delay_error,
                      'late errors' : self.late_error,
                      'omission errors' : self.omission_error,
                      'ready errors' : self.ready_error,
                      'timeout errors' : self.timeout_error,
                      'timeout rewards' : self.timeout_rewards}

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
                'cue_time' : self.cue_time,
                'cue_range' : self.cue_range,
                'response_window' : self.response_window,
                'iti' : self.iti,
                'iti_range' : self.iti_range,
                'hold_for_cue' : self.hold_for_cue,
                'hold_range' : self.hold_range,
                'reward' : self.reward,
                'timeout_reward_time' : self.timeout_reward,
                'n_rewards' : self.rewards,
                'timeout_rewards' : self.timeout_rewards,
                'set_errors' : self.set_error,
                'delay_errors' : self.delay_error,
                'late_errors' : self.late_error,
                'omission_errors' : self.omission_error,
                'ready_errors' : self.ready_error,
                'timeout_errors' : self.timeout_error,
                'session_time' : self.teensy.read(input='time')-self.start_time,
                'ready_times' : self.ready_times,
                'hold_times' : self.hold_times,
                'set_times' : self.set_times[1:],
                'set_durations' : self.set_durs,
                'lick_times' : self.lick_times[1:],
                'inputs' : input_dict,
                'outputs' : self.teensy.get_output_data()}
