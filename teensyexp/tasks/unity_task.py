import os
import sys
import time

import cv2
import numpy as np
# import cv2
from torchvision.io import write_video

from . import Task

from mlagents_envs.environment import UnityEnvironment
from mlagents_envs.side_channel.float_properties_channel import FloatPropertiesChannel

from abc import ABC, abstractmethod


class UnityTask(Task):
    """
        Abstract class heritates Task abstract class and
        represents the basic Unity Task object
        ...
        Attributes
        ----------

        Methods
        -------
        set_channel
            [abstract method]

       """
    def __init__(self, env,
                 agent_group=0,
                 monitor=1, fullscreen=1, write_video=False, fps=60.0,
                 epochs=[1e5], epoch_trials=True):

        super().__init__()
        self.reward = None
        self.obs_dim = None
        self.vis_obs_ind = None
        self.vec_obs_ind = None
        self.vid_writer = None
        self.agent_spec = None
        self.agent = None
        self.env = None
        self.env_path = env
        self.display_args = ["-monitor", str(monitor), "-fullscreen", str(fullscreen)]
        self.agent_group = agent_group
        self.agent_num = 0
        self.channel = FloatPropertiesChannel()

        self.epochs = np.cumsum(self.as_list(epochs))
        self.epoch_trials = epoch_trials
        self.epoch = 0
        self.episode = 0
        self.step = 0
        self.ep_reward = 0
        self.terminal = False
        self.cur_time = 0
        self.episode_start_time = 0

        self.episode_vec = []
        self.step_vec = []
        self.time_vec = []
        self.state_vec = []
        self.action_vec = []
        self.reward_vec = []
        self.terminal_vec = []
        self.channel_dict = {}

    def start(self, teensy, fps=None):

        ### start unity game ###
        self.set_channel()
        self.env = UnityEnvironment(file_name=self.env_path, base_port=5004, args=self.display_args,
                                    side_channels=[self.channel])
        self.env.reset()

        self.agent = self.env.get_agent_groups()[self.agent_group]
        self.agent_spec = self.env.get_agent_group_spec(self.agent)

        ### set up state observations and video (if necessary)
        obs_dim = [len(shape) for shape in self.agent_spec.observation_shapes]
        self.vec_obs_ind = np.where([d == 1 for d in obs_dim])[0][0]
        self.vis_obs_ind = np.where([d == 3 for d in obs_dim])[0]
        self.vis_obs_ind = self.vis_obs_ind[0] if len(self.vis_obs_ind) > 0 else None
        if self.vis_obs_ind:
            vis_obs_shape = np.array(self.agent_spec.observation_shapes)[self.vis_obs_ind]
            self.vid_writer = self.create_vid_writer(vis_obs_shape, fps) if write_video and vis_obs_shape else None
        step_result = self.get_step_result()
        self.state = step_result.obs[self.vec_obs_ind]
        self.episode = 1

        ### start Task ### + teensy communication
        return super().start(teensy)

    def as_list(self, val):
        return val if type(val) is list else [val]

    def get_epoch_value(self, name):
        vals = getattr(self, name)
        return vals[min(self.epoch, len(vals) - 1)]

    def create_vid_writer(self, im_shape, fps):

        home_folder = os.environ['USERPROFILE'] if 'win' in sys.platform else os.environ['HOME']
        tmp_dir = os.path.normpath(home_folder + '/Documents/teensyexp/tmp')
        if not os.path.isdir(tmp_dir):
            os.mkdir(tmp_dir)

        tmp_file = os.path.normpath(tmp_dir + '/unity_video.avi')
        im_shape = self.obs_dim[self.obs_dim == 3]
        return cv2.VideoWriter(tmp_file, cv2.VideoWriter_fourcc(*'DIVX'), fps, (im_shape[1], im_shape[0]))

    def get_step_result(self):
        batch_result = self.env.get_step_result(self.agent)
        step_result = batch_result.get_agent_step_result(self.agent_num)
        return step_result

    def get_state(self):
        step_result = self.env.get_step_result(self.agent)

    @abstractmethod
    def set_channel(self):
        pass

    def log_channel(self):

        props = self.channel.list_properties()

        if len(self.channel_dict) == 0:
            for prop in props:
                self.channel_dict[prop] = []

        for prop in props:
            self.channel_dict[prop].append(self.channel.get_property(prop))

    def get_action(self):
        dtype = np.float32 if self.agent_spec.action_type == 'continuous' else np.int32
        return np.zeros(self.agent_spec.action_size, dtype=dtype)

    def check_reward(self):
        pass

    def reset_environment(self):

        self.set_channel()
        self.log_channel()
        self.env.reset()
        self.agent_num += 1
        step_result = self.get_step_result()
        self.state = step_result.obs[self.vec_obs_ind]
        self.ep_reward = 0
        self.episode_start_time = self.cur_time

    def loop(self):

        self.step += 1

        self.cur_time = time.time() - self.start_time

        self.episode_vec.append(self.episode)
        self.step_vec.append(self.step)
        self.time_vec.append(self.cur_time)
        self.state_vec.append(self.state)

        ### get action ###
        self.action = self.get_action()
        self.action_vec.append(self.action)

        ### take step in environment ###
        self.env.set_actions(self.agent, self.action)
        self.env.step()

        ### get observations ###
        step_result = self.get_step_result()

        if self.vis_obs_ind is not None:
            self.vid_writer.write(step_result.obs[self.vis_obs_ind])

        self.reward = step_result.reward
        self.reward_vec.append(self.reward)
        self.ep_reward += self.reward

        self.terminal = step_result.done
        self.terminal_vec.append(self.terminal)
        self.check_reward()

        ### get info ###
        info = self.get_info()

        ### check reset, epochs, and condition to end session; update state ###
        if self.terminal:
            self.episode += 1
            if self.epoch_trials & (self.episode > self.epochs[self.epoch]):
                self.epoch += 1
                if self.epoch > len(self.epochs) - 1:
                    return False, info
            self.reset_environment()
            self.terminal = False

        if (not self.epoch_trials) & (self.cur_time - self.start_time > self.epochs[self.epoch]):
            self.epoch += 1
            if self.epoch > len(self.epochs) - 1:
                return False, info

        self.state = step_result.obs[self.vec_obs_ind]

        return True, info

    def get_info(self):

        return {'session time': round(self.cur_time - self.start_time, 1),
                'episode': self.episode,
                'episode_time': round(self.cur_time - self.episode_start_time, 1)}

    def get_data(self, teensy): #teensy???

        data_dict = {'start_time': self.start_time,
                     'episode': np.array(self.episode_vec),
                     'step': np.array(self.step_vec),
                     'step_time': np.array(self.time_vec),
                     'state': np.array(self.state_vec),
                     'action': np.array(self.action_vec),
                     'reward': np.array(self.reward_vec),
                     'terminal': np.array(self.terminal_vec)}

        data_dict.update(self.channel_dict)
        return data_dict

    def stop(self, teensy):
        super().stop(teensy)
        self.env.close()
