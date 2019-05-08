'''
GUI to run teensy experiments
    - system setup information taken from system_setup.json (which is written by system_setup.py)

GK 05/07/2019
'''

import system_setup
import os
import json
from tkinter import Tk, Label, Button, Entry, Radiobutton, END, IntVar, StringVar
from tkinter.ttk import Combobox
import numpy as np
import importlib
import threading
import datetime
from teensy import Teensy

class TeensyExperimentGUI(object):

    def __init__(self):

        # load system setup from json file
        setup_file = os.path.normpath(os.path.dirname(os.path.realpath(__file__)) + '/system_setup.json')
        self.setup = json.load(open(setup_file, 'r'))
        self.window = self.create_gui()

    def connect_teensy(self):
        teensy_info = self.setup['rigs'][self.rig.get()]
        self.teensy = Teensy(teensy_info['port'], teensy_info['baudrate'], teensy_info['inputs'], teensy_info['outputs'])
        print("connected to rig %s" % self.rig.get())

    def submit_params(self, window, entries):
        index = 0
        for key, value in self.setup['tasks'][self.task_name.get()]['params'].items():
            convert_type = type(value) if type(value) is not list else type(value[0])
            split_entries = entries[index].get().split(',')
            if (len(split_entries) > 1) or (type(value) is list):
                self.setup['tasks'][self.task_name.get()]['params'][key] = np.array(split_entries, dtype=convert_type).tolist()
            else:
                self.setup['tasks'][self.task_name.get()]['params'][key] = convert_type(split_entries[0])
            index += 1
        window.quit()
        window.destroy()

    def create_param_gui(self):
        window = Tk()
        window.title(self.task_name.get() + " -- enter parameters")

        cur_row = 0
        entry_vars = []
        entries = []
        for key, value in self.setup['tasks'][self.task_name.get()]['params'].items():
            entry_vars.append(StringVar())
            Label(window, text=key+": ").grid(sticky="n", row=cur_row, column=0)
            entries.append(Entry(window, textvariable=entry_vars[-1]))
            if type(value) is list:
                entries[-1].insert(END, ','.join([str(v) for v in value]))
            else:
                entries[-1].insert(END, str(value))
            entries[-1].grid(sticky="nsew", row=cur_row, column=1)
            cur_row += 1

        Button(window, text="Submit", command=lambda: self.submit_params(window, entries)).grid(sticky="nsew", row=cur_row, column=0, columnspan=2)

        return window

    def edit_task(self):
        param_gui = self.create_param_gui()
        param_gui.mainloop()

    def init_task(self):
        task_info = self.setup['tasks'][self.task_name.get()]
        task_module_name = "tasks." + self.task_name.get()
        print(task_module_name)
        task_module = importlib.import_module(task_module_name)
        task_object = getattr(task_module, task_info['object'])
        self.task = task_object(self.teensy, **task_info['params'])

    def run_task_on_thread(self):
        print("starting task...")
        self.task.start()
        continue_task = True
        while continue_task and self.task_on.get():
            continue_task = self.task.loop()
        self.task.stop()
        print("task stopped!")

    def run_task(self):
        threading.Thread(target=self.run_task_on_thread).start()

    def save_data(self):
        dir = self.setup['tasks'][self.task_name.get()]['out_dir']
        sub = self.subject.get()
        date = datetime.datetime.today()
        yyyy = str(date.year)
        mm = str(date.month) if date.month >= 10 else '0'+str(date.month)
        dd = str(date.day) if date.day >= 10 else '0'+str(date.day)
        filename = os.path.normpath(dir+'/'+sub+'_'+yyyy+'-'+mm+'-'+dd+'_'+self.attempt.get())
        json.dump(open(filename,'w'), self.task.get_data())

    def close_window(self):
        try:
            self.teensy.stop()
        except:
            pass
        finally:
            self.window.quit()
            self.window.destroy()

    def create_gui(self):
        window = Tk()
        window.title("Teensy Experiment")
        cur_row = 0

        # connect to rig
        Label(window, text="Rig #: ").grid(sticky="n", row=cur_row, column=0)
        self.rig = StringVar()
        self.rig_entry = Combobox(window, textvariable=self.rig)
        self.rig_entry['values'] = tuple(self.setup['rigs'].keys())
        self.rig_entry.current(0)
        self.rig_entry.grid(sticky="nsew", row=cur_row, column=1)
        cur_row += 1

        Button(window, text="Connect To Rig", command=self.connect_teensy).grid(sticky="nsew", row=cur_row, column=1, columnspan=1)
        cur_row += 1

        # Empty line
        Label(window, text="").grid(row=cur_row, column=0)
        cur_row += 1

        # select subject
        Label(window, text="Subject: ").grid(sticky="n", row=cur_row, column=0)
        self.subject = StringVar()
        self.subject_entry = Combobox(window, textvariable=self.subject)
        self.subject_entry['values'] = tuple(self.setup['subjects'])
        self.subject_entry.grid(sticky="nsew", row=cur_row, column=1)
        cur_row += 1

        # select attmept
        Label(window, text="Atempt: ").grid(sticky="n", row=cur_row, column=0)
        self.attempt = StringVar()
        self.attempt_entry = Combobox(window, textvariable=self.attempt)
        self.attempt_entry['values'] = tuple(range(1,10))
        self.attempt_entry.current(0)
        self.attempt_entry.grid(sticky="nsew", row=cur_row, column=1)
        cur_row += 1

        # Empty line
        Label(window, text="").grid(row=cur_row, column=0)
        cur_row += 1

        # select and initialize task
        Label(window, text="Task: ").grid(sticky="n", row=cur_row, column=0)
        self.task_name = StringVar()
        self.task_entry = Combobox(window, textvariable=self.task_name)
        self.task_entry['values'] = tuple(self.setup['tasks'].keys())
        self.task_entry.grid(sticky="nsew", row=cur_row, column=1)
        cur_row += 1

        Button(window, text="Edit Task Parameters", command=self.edit_task).grid(sticky="nsew", row=cur_row, column=1, columnspan=1)
        cur_row += 1

        Button(window, text="Initialize Task", command=self.init_task).grid(sticky="nsew", row=cur_row, column=1, columnspan=1)
        cur_row += 1

        # Empty line
        Label(window, text="").grid(row=cur_row, column=0)
        cur_row += 1

        # start and stop task
        self.task_on = IntVar(value=0)
        Radiobutton(window, text="Start", indicatoron=0, variable=self.task_on, value=1, command=self.run_task).grid(sticky="nsew", row=cur_row, column=1)
        cur_row += 1
        Radiobutton(window, text="Stop", indicatoron=0, variable=self.task_on, value=0).grid(sticky="nsew", row=cur_row, column=1)
        cur_row += 1

        # Empty line
        Label(window, text="").grid(row=cur_row, column=0)
        cur_row += 1

        # save data
        Button(window, text="Save Task Data", command=self.save_data).grid(sticky="nsew", row=cur_row, column=1, columnspan=1)
        cur_row +=1

        # Empty line
        Label(window, text="").grid(row=cur_row, column=0)
        cur_row += 1

        # close
        Button(window, text="Close", command=self.close_window).grid(sticky="nsew", row=cur_row, column=1, columnspan=1)

        return window

    def run_gui(self):
        self.window.mainloop()

if __name__ == "__main__":
    exp = TeensyExperimentGUI()
    exp.run_gui()
