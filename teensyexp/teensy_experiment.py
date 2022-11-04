'''
GUI to run teensy experiments
    - system setup information taken from system_setup.json (which is written by system_setup.py)

GK 05/07/2019
'''
import os
import shutil
import json
import pickle
import copy
import numpy as np
import importlib.util
import inspect
import threading
import datetime
import time
from distutils.util import strtobool
import serial

from helpers import _get_default_path, _get_setup_file_name, Subject, Dir, Labels, Attempt
from rig import Rig
from setup import SetupSpec, update_tasks
from teensy import Teensy
from gui_elements import *
from task_spec import *


class TeensyExperimentGUI(object):
    """
    A class used to the experiment session with Gui interface
    ...
    Attributes
    ----------
    spec : Spec object
       ensemble of objects to exchange with gui
    next_row : int
        gui formatting
    setup_info : SetupSpec object
       keeps config input
    window : int
       gui main window
    gui_on : bool
    saved_ok : bool

    Methods
    -------
    dump_data(data_to_save, filename)
    add_note
    save_data
    check_close
    close_window
    create_gui
        creates gui main window with all components
    load_task_modules (debug)
    run_experiment_debug
    run_experiment
        core method : runs the experiment's task(s)

    """
    def __init__(self):
        """
        Class constructor
        Basic initialization of main components
        """
        ### load configuration from json file

        class Spec:
            """
            Inner class to keep together all external specifictions (gui input)
            ...
            Attributes
            ----------
            dir_spec : information about the directory
            attempt_spec : information about the attempts
            rig_spec : information about the rig
            task_spec : information about the spec
            teensy_spec : information about the teensy
            labels_spec : information about the labels
            """
            dir_spec = Dir()
            attempt_spec = Attempt()
            subject_spec = Subject()
            rig_spec = Rig()
            task_spec = TaskSpec()
            teensy_spec = Teensy()
            labels_spec = Labels()
        self.spec = Spec()

        self.next_row = None

        self.setup_info = SetupSpec(self.spec)
        self.window = self.create_gui()

        self.gui_on = True
        self.saved_ok = False

    def dump_data(self, data_to_save, filename):
        pickle.dump(data_to_save, open(filename, 'wb'))
        messagebox.showinfo("File Saved", "File saved to %s" % filename, parent=self.window)
        self.saved_ok = True

    def add_note(self):
        add_note_window = Toplevel(self.window)
        note = StringVar(add_note_window)
        Label(add_note_window).pack()
        Entry(add_note_window, textvariable=note).pack()
        Button(add_note_window, text="Submit", command=lambda: add_note_window.quit()).pack()
        add_note_window.mainloop()
        note = note.get()
        add_note_window.destroy()
        return note

    def save_data(self):
        if self.spec.task_spec.task is None:
            self.spec.task_spec.no_task_window(False)
        else:
            directory = self.spec.dir_spec.out_dir.get()
            if not os.path.isdir(directory):
                os.makedirs(directory)
            sub = self.spec.subject_spec.subject
            date = datetime.datetime.today()
            yyyy = str(date.year)
            mm = str(date.month) if date.month >= 10 else '0' + str(date.month)
            dd = str(date.day) if date.day >= 10 else '0' + str(date.day)
            filename = os.path.normpath(
                directory + '/' + sub + '_' + yyyy + '-' + mm + '-' + dd + '_' + self.spec.attempt_spec.attempt + '.pickle')
            data_to_save = self.spec.task_spec.task.get_data()
            # data_to_save.update(session_note=note)
            if os.path.isfile(filename):
                if not messagebox.askyesno("File Already Exists",
                                           "File %s already exists!\nWould you like to overwrite this file?\n"
                                           "If no, you can change attempt number and click save again." % filename,
                                           parent=self.window):
                    return
            self.dump_data(data_to_save, filename)

            if self.spec.task_spec.unity_task:
                tmp_file = os.path.normpath(_get_default_path() + '/tmp/unity_video.avi')
                if os.path.isfile(tmp_file):
                    video_file = filename.replace('.pickle', '_video.avi')
                    shutil.move(tmp_file, video_file)

    def check_close(self):
        if self.spec.task_spec.task_on.get():
            messagebox.showerror("Task Open", "Task is currently open. Please stop task before closing.",
                                 parent=self.window)
        else:
            if not self.saved_ok:
                if messagebox.askokcancel("Exit", "ARE YOU SURE YOU SAVED YOUR Data?"):
                    self.gui_on = False

    def close_window(self):
        try:
            if self.spec.teensy_spec.connected:
                self.spec.teensy_spec.close()
        except Exception as e:
            print(e)
        finally:
            self.window.quit()
            self.window.destroy()

    def create_gui(self):
        class _ParamsGui:
            window = Tk()
            window.title("Teensy Experiment")
            cur_row = 0
            combobox_width = 15
            initial_setup = ""
            initial_rig = ""

        def empty_line():
            _ParamsGui.cur_row += 1


        # connect to rig
        if len(self.setup_info.setup['rigs'].keys()) > 0:
            _ParamsGui.initial_rig = list(self.setup_info.setup['rigs'].keys())[0]
        gui_rig_window(self.setup_info, self.spec.rig_spec, self.spec.teensy_spec, _ParamsGui)
        gui_current_rig_window(self.spec.rig_spec, self.spec.teensy_spec, _ParamsGui)
        empty_line()

        # select and initialize task
        gui_task_window(self.setup_info, self.spec.task_spec, _ParamsGui)
        empty_line()

        # start and stop task
        gui_start_stop_window(self.spec, self.next_row, _ParamsGui)
        empty_line()

        # close
        #gui_close(self.close_window(), _ParamsGui)

        # configure size of empty rows
        col_count, row_count = _ParamsGui.window.grid_size()
        for r in range(row_count):
            _ParamsGui.window.grid_rowconfigure(r, minsize=20)
        self.next_row = _ParamsGui.cur_row + 1

        return _ParamsGui.window

    def load_task_modules(self):
        task_dir = "/home/mariiapopova/anaconda3/envs/teensy_exp/Mouse_track/Mouse_track/teensy_tasks/wheels/"
        update_tasks(self.spec.task_spec, self.window)

    def run_experiment_debug(self):
        while self.gui_on:
            self.window.update()

    def run_experiment(self):
        """
        start the task and run it while gui is on
        """
        print_delay = .01
        last_print = time.time()

        self.spec.task_spec.init_task(self.spec, self.window, self.next_row) #add spec, + in gui
        self.spec.task_spec.run_task(self.spec, self.window, self.next_row)

        while self.gui_on:
            curr_time = time.time()
            if self.spec.task_spec.task_on_button:  # gui dependency
                if curr_time - last_print > print_delay:
                    check_task_progress(self.spec, self.window, self.next_row)

                    last_print = curr_time
            elif self.spec.task_spec.task_on.get() == 1:
                self.spec.task_spec.task_on.set(0)
                if self.spec.task_spec.gui_task:
                    self.spec.task_spec.task.window.destroy()

            self.window.update()
        self.close_window()
