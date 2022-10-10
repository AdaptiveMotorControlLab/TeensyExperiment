'''
GUI to run teensy experiments
    - system setup information taken from system_setup.json (which is written by system_setup.py)

GK 05/07/2019
'''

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
from helpers import *
from teensy import Teensy
from gui_elements import *
from task_spec import *


class TeensyExperimentGUI(object):

    def __init__(self):

        ### load configuration from json file
        self.value_labels = None
        self.info_labels = None
        self.next_row = None
        self.rig = None
        self.setup_name = None
        self.setup_list = get_setup_list()
        self.setup = self.load_setup()
        self.window = self.create_gui()

        self.teensy = None
        self.gui_on = True

        self.saved_ok = False
        self.task_spec = TaskSpec()

    def load_setup(self, name=None):

        if name is None:
            setup = {}
        else:
            setup_file = get_setup_file_name(name)
            if not os.path.isfile(setup_file):
                if hasattr(self, "window"):
                    messagebox.showerror("Setup does not exist!",
                                         "This setup file does not exist, "
                                         "please create a new setup file with this name.",
                                         parent=self.window)
                    self.setup_name.set("")
                    self.remove_setup(name)
                return {}

            setup = json.load(open(setup_file, 'r'))

        # import tasks and load task_list
        if 'task_dir' not in setup:
            setup['task_dir'] = ''
        if hasattr(self.task_spec, 'task_dir'):
            self.task_spec.task_dir.set(setup['task_dir'])
        self.update_tasks(setup['task_dir'])

        # get rig info
        if 'rigs' not in setup:
            setup['rigs'] = {}
        if hasattr(self, "rig_entry"):
            self.rig_entry['values'] = tuple(setup['rigs'].keys()) + ('Add New Rig',)
            self.rig.set("" if len(setup['rigs'].keys()) == 0 else list(setup['rigs'].keys())[0])

        if 'subjects' not in setup:
            setup['subjects'] = []
        if hasattr(self, "subject_entry"):
            self.subject_entry['values'] = tuple(setup['subjects'])

        if 'out_dir' not in setup:
            setup['out_dir'] = []
        if hasattr(self, "out_dir_entry"):
            self.out_dir_entry['values'] = tuple(setup['out_dir']) + ('Browse',)
            self.out_dir.set(setup['out_dir'][0] if len(setup['out_dir']) > 0 else "")

        return setup

    def save_setup(self, setup=None, setup_name=None, notify=False):
        setup = self.setup if setup is None else setup
        setup_name = self.setup_name.get() if setup_name is None else setup_name
        json.dump(setup, open(get_setup_file_name(setup_name), 'w'))
        if notify:
            messagebox.showinfo("Config Saved", "Configuration file has been saved.", parent=self.window)

    def reset_setup(self, name):
        self.save_setup({}, name)

    def change_setup(self, event=None):
        ret = True
        if self.setup_name.get() == 'Create New Setup':
            ret = self.create_new_setup()
        if ret:
            self.setup = self.load_setup(self.setup_name.get())
        else:
            self.setup_name.set("")

    def create_new_setup(self):

        # get new setup name
        new_name = simpledialog.askstring("", "Please enter a name (no special characters).", parent=self.window)

        if new_name:
            if new_name not in self.setup_list:
                self.setup_list.append(new_name)
                self.setup_entry['values'] = tuple(self.setup_list) + ('Create New Setup',)
                self.setup_name.set(new_name)
                self.reset_setup(new_name)
            return True
        else:
            return False

    def remove_setup(self, name=None):

        if name is None:
            name = self.setup_name.get()
        delete_setup = messagebox.askyesnocancel("Delete Setup Permanently?",
                                                 "Would you like to delete the setup permanently (yes),\n"
                                                 "remove the setup from the list for this session (no),\n"
                                                 "or neither (cancel).",
                                                 parent=self.window)
        if delete_setup is not None:
            if delete_setup:
                os.remove(get_setup_file_name(name))
            self.setup_list.remove(name)
            self.setup_entry['values'] = tuple(self.setup_list) + ('Create New Setup',)
            self.setup_name.set("")
            # TODO :: reset to default drop down boxes!

    def update_tasks(self, task_dir):

        if task_dir:
            if hasattr(self.task_spec, "task_module"):
                sys.path.remove(sys.path[0])

            new_path = os.path.normpath(os.path.dirname(task_dir))
            if new_path not in sys.path:
                sys.path.insert(0, new_path)

            new_mod = os.path.basename(task_dir)
            if new_mod in sys.modules:
                del sys.modules[new_mod]

            task_import = importlib.util.find_spec(os.path.basename(task_dir))
            try:
                self.task_spec.task_module = importlib.util.module_from_spec(task_import)
                task_import.loader.exec_module(self.task_spec.task_module)
                task_list = [t for t in dir(self.task_spec.task_module) if '__' not in t]
            except AttributeError:
                if hasattr(self, "window"):
                    messagebox.showerror("Failed to load tasks!",
                                         "Failed to load tasks from directory = " + task_dir + ".\n"
                                                                                               "Please select a different directory.",
                                         parent=self.window)
                task_list = []
        else:
            task_list = []

        self.task_spec.task_params = {}
        for t in task_list:
            obj = getattr(self.task_spec.task_module, t)
            args = inspect.signature(obj)
            self.task_spec.task_params[t] = {}
            for i in range(2, len(args[0])):
                self.task_spec.task_params[t][args[0][i]] = args[3][i - 2]

        if hasattr(self.task_spec, 'task_entry'):
            self.task_spec.task_name.set("")
            self.task_spec.task_entry['values'] = tuple(self.task_params.keys())

    def add_sub_to_cfg(self):
        self.setup['subjects'].append(self.subject.get())
        self.subject_entry['values'] = tuple(self.setup['subjects'])
        self.save_setup()

    def rm_sub_from_cfg(self):
        self.setup['subjects'].remove(self.subject.get())
        self.subject_entry['values'] = tuple(self.setup['subjects'])
        self.subject.set("")
        self.save_setup()

    def browse_out_dir(self, event=None):
        if self.out_dir.get() == "Browse":
            new_dir = filedialog.askdirectory(parent=self.window, title="Select Save Directory")
            if new_dir:
                self.setup['out_dir'].append(new_dir)
                self.out_dir_entry['values'] = tuple(self.setup['out_dir']) + ('Browse',)
                self.out_dir.set(new_dir)
                self.save_setup()
            else:
                self.out_dir.set("")

    def rm_out_dir(self):
        self.setup['out_dir'].remove(self.out_dir.get())
        self.out_dir_entry['values'] = tuple(self.setup['out_dir']) + ('Browse',)
        self.out_dir.set("")
        self.save_setup()

    def browse_task_dir(self):
        new_dir = filedialog.askdirectory(parent=self.window, title="Select Task Directory")
        if new_dir:
            if new_dir != self.task_spec.task_dir.get():
                self.setup['task_dir'] = new_dir
                self.task_spec.task_dir.set(new_dir)
                self.update_tasks(new_dir)
                self.save_setup()

    def submit_params(self, window, entries):
        index = 0
        for key, value in self.task_params[self.task_name.get()].items():
            if value != None:
                convert_type = type(value) if type(value) is not list else type(value[0])
                split_entries = entries[index].get().split(',')
                if (len(split_entries) > 1) or (type(value) is list):
                    if convert_type is bool:
                        self.task_params[self.task_name.get()][key] = np.array([strtobool(s) for s in split_entries],
                                                                               dtype=convert_type).tolist()
                    else:
                        self.task_params[self.task_name.get()][key] = np.array(split_entries,
                                                                               dtype=convert_type).tolist()
                else:
                    if convert_type is bool:
                        self.task_params[self.task_name.get()][key] = convert_type(strtobool(split_entries[0]))
                    else:
                        self.task_params[self.task_name.get()][key] = convert_type(split_entries[0])
                index += 1
        window.quit()
        window.destroy()

    def create_param_gui(self):
        window = Toplevel(self.window)
        window.title(self.task_name.get() + " -- enter parameters")

        cur_row = 0
        cur_col = 0
        cur_col = 0
        entry_vars = []
        entries = []
        for key, value in self.task_params[self.task_name.get()].items():
            if value is not None:
                if (cur_row + 1) % 15 == 0:
                    cur_col += 2
                    cur_row = 0
                entry_vars.append(StringVar())
                Label(window, text=key + ": ").grid(sticky="n", row=cur_row, column=cur_col)
                entries.append(Entry(window, textvariable=entry_vars[-1]))
                if type(value) is list:
                    entries[-1].insert(END, ','.join([str(v) for v in value]))
                else:
                    entries[-1].insert(END, str(value))
                entries[-1].grid(sticky="nsew", row=cur_row, column=cur_col + 1)
                cur_row += 1

        Button(window, text="Submit", command=lambda: self.submit_params(window, entries)).grid(sticky="nsew",
                                                                                                row=cur_row,
                                                                                                column=cur_col,
                                                                                                columnspan=2)
        return window

    def dump_data(self, data_to_save, filename):
        pickle.dump(data_to_save, open(filename, 'wb'))
        messagebox.showinfo("File Saved", "File saved to %s" % filename, parent=self.window)
        self.saved_ok = True

    def add_note(self):
        add_note_window = Toplevel(self.window)
        note = StringVar(add_note_window)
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
            directory = self.out_dir.get()
            if not os.path.isdir(directory):
                os.makedirs(directory)
            sub = self.subject.get()
            date = datetime.datetime.today()
            yyyy = str(date.year)
            mm = str(date.month) if date.month >= 10 else '0' + str(date.month)
            dd = str(date.day) if date.day >= 10 else '0' + str(date.day)
            filename = os.path.normpath(
                directory + '/' + sub + '_' + yyyy + '-' + mm + '-' + dd + '_' + self.attempt.get() + '.pickle')
            data_to_save = self.task.get_data()
            # data_to_save.update(session_note=note)
            if os.path.isfile(filename):
                if not messagebox.askyesno("File Already Exists",
                                           "File %s already exists!\nWould you like to overwrite this file?\n"
                                           "If no, you can change attempt number and click save again." % filename,
                                           parent=self.window):
                    return
            self.dump_data(data_to_save, filename)

            if self.unity_task:
                tmp_file = os.path.normpath(get_default_path() + '/tmp/unity_video.avi')
                if os.path.isfile(tmp_file):
                    video_file = filename.replace('.pickle', '_video.avi')
                    shutil.move(tmp_file, video_file)

    def check_close(self):
        if self.task_on.get():
            messagebox.showerror("Task Open", "Task is currently open. Please stop task before closing.",
                                 parent=self.window)
        else:
            if not self.saved_ok:
                if messagebox.askokcancel("Exit", "ARE YOU SURE YOU SAVED YOUR Data?"):
                    self.gui_on = False

    def close_window(self):
        try:
            if self.teensy:
                self.teensy.close()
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

        # select cfg file
        if len(self.setup_list) > 0:
            _ParamsGui.initial_setup = self.setup_list[0]
        gui_config_window(self, _ParamsGui)
        if os.path.isfile(get_setup_file_name(_ParamsGui.initial_setup)):
            self.change_setup(_ParamsGui.initial_setup)
        empty_line()

        # connect to rig
        if len(self.setup['rigs'].keys()) > 0:
            _ParamsGui.initial_rig = list(self.setup['rigs'].keys())[0]
        gui_rig_window(self, _ParamsGui)
        gui_current_rig_window(self, _ParamsGui)
        empty_line()

        # select subject
        gui_subject_window(self, _ParamsGui)

        # select attempt
        gui_attempt_window(self, _ParamsGui)

        # select data directory
        gui_save_dir_window(self, _ParamsGui)
        # 2 empty lines
        empty_line()
        empty_line()

        # select and initialize task
        gui_task_window(self, _ParamsGui)
        empty_line()

        # start and stop task
        gui_start_stop_window(self, _ParamsGui)
        empty_line()

        # save data
        gui_save_data(self, _ParamsGui)
        empty_line()
        empty_line()

        # close
        gui_close(self, _ParamsGui)

        # configure size of empty rows
        col_count, row_count = _ParamsGui.window.grid_size()
        for r in range(row_count):
            _ParamsGui.window.grid_rowconfigure(r, minsize=20)
        self.next_row = _ParamsGui.cur_row + 1
        return _ParamsGui.window

    def run_experiment(self):

        print_delay = .01
        last_print = time.time()

        while self.gui_on:
            curr_time = time.time()
            if self.task_spec.task_on_button:
                if curr_time - last_print > print_delay:
                    check_task_progress(self.task_spec.task, self.info_labels, self.value_labels,
                                        self.window, self.next_row)
                    last_print = curr_time
            elif self.task_spec.task_on.get() == 1:
                self.task_spec.task_on.set(0)
                if self.task_spec.gui_task:
                    self.task_spec.task.window.destroy()

            self.window.update()
        self.close_window()

    def add_new_rig(self):
        pass
