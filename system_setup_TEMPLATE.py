"""
define system setup:
    - subjects : subjects to be tested on rig
    - rigs: dictionary with keys = rig; values = dictionary with the following fields:
        port
        baudrate
        inputs = tuple with names of inputs for teensy commands
        outputs = dictionary with keys = command id, value = dictionary with two fields:
            command = command to send to teensy
            params = dictionary of parameters to send with command, where key = paramter name; value = default value
    - tasks: dictionary with keys = task id; values = dictionary with the fields:
        object = name of task object
        params = dictionary of parameters for task, with key = parameter name and value = default value
        out_dir = default directory to save data

GK 05/07/2019
"""

import json
import numpy as np
import os

subjects = np.load('C:/data/datajoint/dropdownMenu6.npy').item()['Mouse']


inputs = ('left_velocity', 'right_velocity')

outputs = {'start' : {'command' : 'A', 'params' : []},
           'stop' : {'command' : 'Z', 'params' : []},
           'left_velocity' : {'command' : 'L', 'params' : ['velocity (int rpm)']},
           'right_velocity' : {'command' : 'R', 'params' : ['velocity (int rpm)']}}

rigs = {'8' : {'port' : 'COM9',
               'baudrate' : 115200,
               'inputs' : inputs,
               'outputs' : outputs}}

tasks = {'split_belt_treadmill' : {'object' : 'SplitBeltTreadmill',
                                   'params' : {'left_velocity': [10],
                                               'right_velocity': [10],
                                               'epoch_start_times': [0],
                                               'session_time': 600},
                                   'out_dir' : 'C:/Users/mathis-rig-6/Desktop'}}

system_setup = {'subjects' : subjects,
                'rigs' : rigs,
                'tasks' : tasks}

out = os.path.realpath(__file__).replace('.py','.json')
json.dump(system_setup, open(out, 'w'))
