'''
GUI to run teensy experiments
    - system setup information taken from system_setup.json (which is written by system_setup.py)

GK 05/07/2019
'''

import os
import json
import pickle
from tkinter import Tk, Label, Button, Entry, Radiobutton, END, LEFT, IntVar, StringVar
from tkinter.ttk import Combobox
import numpy as np
import importlib
import inspect
import threading
import datetime
import time

import system_setup
from teensy import Teensy

class TeensyExperimentGUI(object):

    def __init__(self):

        # load system setup from json file
        setup_file = os.path.normpath(os.path.dirname(os.path.realpath(__file__)) + '/system_setup.json')
        self.setup = json.load(open(setup_file, 'r'))
        self.get_default_task_parameters()
        self.window = self.create_gui()
        self.task = None
        self.task_label = None
        self.connect = False

    def get_default_task_parameters(self):
        mod = importlib.import_module("tasks")
        for t in self.setup['tasks']:
            obj = getattr(mod, self.setup['tasks'][t]['object'])
            args = inspect.getargspec(obj)
            self.setup['tasks'][t]['params'] = {}
            for i in range(2, len(args[0])):
                self.setup['tasks'][t]['params'][args[0][i]] = args[3][i-2]

    def connect_teensy(self):
        if not self.connect:
            teensy_info = self.setup['rigs'][self.rig.get()]
            self.teensy = Teensy(teensy_info['port'], teensy_info['baudrate'], teensy_info['inputs'], teensy_info['outputs'])
            self.rig_button['text'] = "Connected to Rig %s" % self.rig.get()
            self.connect = True
        else:
            already_connect = Tk()
            Label(already_connect, text="Teensy already connected, must exit program to disconnect.").pack()
            Button(already_connect, text="Ok", command=lambda: already_connect.quit()).pack()
            already_connect.mainloop()
            already_connect.destroy()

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
        if self.task_name.get():
            param_gui = self.create_param_gui()
            param_gui.mainloop()
        else:
            no_task_gui = Tk()
            Label(no_task_gui, text="No task selected. Please select a task!").pack()
            Button(no_task_gui, text="Close", command=no_task_gui.quit)
            no_task_gui.mainloop()
            no_task_gui.destroy()

    def init_task(self):
        task_info = self.setup['tasks'][self.task_name.get()]
        task_module = importlib.import_module("tasks")
        task_object = getattr(task_module, task_info['object'])
        self.task = task_object(self.teensy, **task_info['params'])
        if self.task_label is None:
            self.task_label = Label(self.window, text="Task :: %s" % self.task_name.get())
            self.task_label.grid(row=self.init_task_button.grid_info()['row']+1, column=1)
        else:
            self.task_label['text'] = "Task :: %s" % self.task_name.get()

        try:
            self.reset_progress_labels()
        except:
            pass
        finally:
            self.info_labels=[]
            self.value_labels=[]

    def print_task_progress(self, info):
        index = 0
        if len(self.info_labels)==0:
            for k, v in info.items():
                self.info_labels.append(Label(self.window, text=k+': '))
                self.info_labels[-1].grid(row=self.next_row+index, column=0)
                self.value_labels.append(Label(self.window, text=str(v)))
                self.value_labels[-1].grid(row=self.next_row+index, column=1)
                index += 1
        else:
            for k, v in info.items():
                self.value_labels[index]['text'] = str(v)
                index += 1

    def reset_progress_labels(self):
        index = 0
        while index < len(self.info_labels):
            self.info_labels[index].destroy()
            self.value_labels[index].destroy()
            index += 1

    def run_task_on_thread(self):
        self.task.start()
        task_start = time.time()
        next_print = task_start + .01
        continue_task = True
        while continue_task and self.task_on.get():
            continue_task, info = self.task.loop()
            if time.time()>next_print:
                self.print_task_progress(info)
                next_print += .01

        self.task.stop()
        self.task_on.set(0)

    def no_task_window(self, start_button=True):
        self.task_on.set(0)
        no_task_window = Tk()
        if start_button:
            txt = "No task has not been initialized.\nPlease select a task before starting the session."
        else:
            txt = "No task has not been initialized.\nPlease select a task and run a session before trying to save data."
        Label(no_task_window, text=txt).pack()
        Button(no_task_window, text="Close", command=lambda: no_task_window.quit()).pack()
        no_task_window.mainloop()
        no_task_window.destroy()

    def run_task(self):
        if self.task is None:
            self.no_task_window()
        else:
            self.task_thread = threading.Thread(target=self.run_task_on_thread).start()

    def dump_data(self, data_to_save, filename, window):
        pickle.dump(data_to_save, open(filename, 'wb'))
        Label(window, text="File saved to %s" % filename).pack()
        Button(window, text="Close", command=lambda: window.quit()).pack()

    def add_note(self):
        add_note_window = Tk()
        note = StringVar()
        Label(add_note_window, txt="Session Note:").pack()
        Entry(add_note_window, textvariable=note).pack()
        Button(add_note_window, text="Submit", command=lambda: add_note_window.quit()).pack()
        add_note_window.mainloop()
        note = note.get()
        add_note_window.destroy()
        return note

    def save_data(self):
        if self.task is None:
            self.no_task_window(False)
        else:
            dir = self.setup['out_dir']
            if not os.path.isdir(dir):
                os.makedirs(dir)
            sub = self.subject.get()
            date = datetime.datetime.today()
            yyyy = str(date.year)
            mm = str(date.month) if date.month >= 10 else '0'+str(date.month)
            dd = str(date.day) if date.day >= 10 else '0'+str(date.day)
            filename = os.path.normpath(dir+'/'+sub+'_'+yyyy+'-'+mm+'-'+dd+'_'+self.attempt.get()+'.pickle')
            data_to_save = self.task.get_data()
            #data_to_save.update(session_note=note)
            file_window = Tk()
            if os.path.isfile(filename):
                Label(file_window, text="File %s already exists!\nOverwrite, change attempt number, or cancel?" % filename).pack()#grid(row=0,column=0,rowspan=2,columnspan=2)
                Button(file_window, text="Overwrite", command=lambda: self.dump_data(data_to_save, filename, file_window)).pack()#grid(row=2,column=0,columnspan=2)
                Button(file_window, text="Cancel", command=lambda: file_window.quit()).pack()
            else:
                self.dump_data(data_to_save, filename, file_window)
            file_window.mainloop()
            file_window.destroy()

    def close_window(self):

        if self.task_on.get():
            task_open_window = Tk()
            Label(task_open_window, text="Task is currently open. Please stop task before closing.").pack()
            Button(task_open_window, text="Ok", command=lambda: task_open_window.quit()).pack()
            task_open_window.mainloop()
            task_open_window.destroy()
        else:
            try:
                self.teensy.stop()
            except Exception as e:
                print(e)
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

        self.rig_button = Button(window, text="Connect To Rig", command=self.connect_teensy)
        self.rig_button.grid(sticky="nsew", row=cur_row, column=1, columnspan=1)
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
        Label(window, text="Attempt: ").grid(sticky="n", row=cur_row, column=0)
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

        self.init_task_button = Button(window, text="Initialize Task", command=self.init_task)
        self.init_task_button.grid(sticky="nsew", row=cur_row, column=1, columnspan=1)
        cur_row += 1

        # Empty line
        Label(window, text="").grid(row=cur_row, column=0)
        Label(window, text="").grid(row=cur_row+1, column=0)
        cur_row += 2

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

        self.next_row = cur_row + 1
        return window

    def run_gui(self):
        self.window.mainloop()

if __name__ == "__main__":
    exp = TeensyExperimentGUI()
    exp.run_gui()
