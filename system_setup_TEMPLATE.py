"""
define system setup:
    - subjects : subjects to be tested on rig
    - rigs: dictionary with keys = rig; values = dictionary with the following fields:
        port
        baudrate
        inputs = list with names of inputs for teensy commands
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

subjects = np.load('D:/data/datajoint/dropdownMenu6.npy').item()['Mouse']

inputs = ['lick']

outputs = {'start' : {'command' : 'A', 'params' : []},
           'stop' : {'command' : 'Z', 'params' : []},
           'water' : {'command' : 'W', 'params' : ['time (ms)']},
           'tone' : {'command' : 'T', 'params' : ['frequency (Hz)', 'time (ms)']},
           'led_center' : {'command' : 'C', 'params' : ['time (ms)']},
           'led_left' : {'command' : 'L', 'params' : ['time (ms)']},
           'led_right' : {'command' : 'R', 'params' : ['time (ms)']},
           'opto_ttl' : {'command' : 'O', 'params' : ['pulse frequency (Hz)', 'pulse duration (ms)', 'stimulation time (ms)']},
           'ephys_ttl' : {'command' : 'E', 'params' : ['time (ms)']}}

rigs = {'7' : {'port' : 'COM10',
               'baudrate' : 2000000,
               'inputs' : inputs,
               'outputs' : outputs}}

tasks = {'prime_water' : {'object' : 'PrimeWater'},
         'active_timing' : {'object' : 'ActiveTiming'}}

system_setup = {'subjects' : subjects,
                'rigs' : rigs,
                'tasks' : tasks,
                'out_dir' : 'C:/Users/mathis-rig-6/Desktop/RIG6_DATA/data'}

out = os.path.realpath(__file__).replace('.py','.json')
json.dump(system_setup, open(out, 'w'))
