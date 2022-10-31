import os
import sys
from distutils.util import strtobool
from tkinter import Toplevel, StringVar, Label, Entry, END, Button, filedialog

debug = True

import numpy as np


class Dir(object):
    def __init__(self):
        self.out_dir_entry = None
        self.out_dir = None

    def browse_out_dir(self, setup_info, window, event=None):
        if self.out_dir.get() == "Browse":
            new_dir = filedialog.askdirectory(parent=window, title="Select Save Directory")
            if new_dir:
                setup_info.setup['out_dir'].append(new_dir)
                self.out_dir_entry['values'] = tuple(setup_info.setup['out_dir']) + ('Browse',)
                self.out_dir.set(new_dir)
                setup_info.save_setup(window)
            else:
                self.out_dir.set("")

    def rm_out_dir(self, setup_info, window):
        setup_info.setup['out_dir'].remove(self.out_dir.get())
        self.out_dir_entry['values'] = tuple(setup_info.setup['out_dir']) + ('Browse',)
        self.out_dir.set("")
        setup_info.save_setup(window)



class Labels(object):
    def __init__(self):
        self.info_labels = None
        self.value_labels = None
        self.value_labels = None
        self.info_labels = None


class Attempt(object):
    def __init__(self):
        self.attempt = None
        self.attempt_entry = None


class Subject(object):
    def __init__(self):
        self.subject = None
        self.subject_entry = None

    def add_sub_to_cfg(self, setup_info, window):
        debug_print("add_sub_to_cfg", self.subject)
        setup_info.setup['subjects'].append(self.subject)
        self.subject_entry['values'] = setup_info.setup['subjects']

        setup_info.save_setup(window)

    def rm_sub_from_cfg(self, setup_info, window):
        setup_info.setup['subjects'].remove(self.subject)
        self.subject_entry['values'] = setup_info.setup['subjects']
        self.subject = ""
        setup_info.save_setup(window)

def debug_print(f, ret):
    if debug:
        if isinstance(ret, dict):
            out = ""
            print("DEBUG___________________[" + f + "]: \n")
            for i in ret:
                out += i + " " + str(ret[i]) + "\n"
            print(out + "\n----------------------")
        else:
            print("DEBUG___________________[" + f + "]: \n" + str(ret) + \
                  "\n----------------------")


def_path = "/home/mariiapopova/Documents/teensyexp"
setup_filename = "/home/mariiapopova/Documents/teensyexp/cfg/teensy_exp_live.json"


def check_paths():
    global def_path, setup_filename
    ### check if default path exists
    def_path = _get_default_path()
    setup_filename = _get_setup_file_name('')  # TODO filename?
    if not os.path.isdir(def_path):
        os.mkdir(def_path)
    if not os.path.isdir(os.path.dirname(setup_filename)):
        os.mkdir(os.path.normpath(def_path + '/cfg'))

    debug_print("check_paths", [def_path, setup_filename])


def _get_default_path():
    if sys.platform in ["linux", "darwin"]:
        home_folder = os.environ['HOME']
    else:
        home_folder = os.environ['USERPROFILE']
    ret = os.path.normpath(home_folder + '/Documents/teensyexp')
    return def_path  # ret


def _get_setup_file_name(name=""):  # TODO ok arg
    return setup_filename  # "#os.path.normpath(_get_default_path() + '/cfg/' + name + '.json')


def get_setup_list():
    cfg_files = os.listdir(os.path.dirname(_get_setup_file_name()))
    return [os.path.splitext(f)[0] for f in cfg_files]  # os.listdir(os.path.dirname(get_setup_file_name()))]


#################################################
def submit_params(window, task_spec, entries):
    index = 0
    for key, value in task_spec.task_params[task_spec.task_name.get()].items():
        if value is not None:
            convert_type = type(value) if type(value) is not list else type(value[0])
            split_entries = entries[index].get().split(',')
            if (len(split_entries) > 1) or (type(value) is list):
                if convert_type is bool:
                    task_spec.task_params[task_spec.task_name.get()][key] = np.array(
                        [strtobool(s) for s in split_entries],
                        dtype=convert_type).tolist()
                else:
                    task_spec.task_params[task_spec.task_name.get()][key] = np.array(split_entries,
                                                                                     dtype=convert_type).tolist()
            else:
                if convert_type is bool:
                    task_spec.task_params[task_spec.task_name.get()][key] = convert_type(strtobool(split_entries[0]))
                else:
                    task_spec.task_params[task_spec.task_name.get()][key] = convert_type(split_entries[0])
            index += 1
    window.quit()
    window.destroy()


def create_param_gui(window, task_spec):
    window = Toplevel(window)
    window.title(task_spec.task_name.get() + " -- enter parameters")

    cur_row = 0
    cur_col = 0
    cur_col = 0
    entry_vars = []
    entries = []
    for key, value in task_spec.task_params[task_spec.task_name.get()].items():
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

    Button(window, text="Submit", command=lambda: submit_params(window, task_spec, entries)).grid(sticky="nsew",
                                                                                                  row=cur_row,
                                                                                                  column=cur_col,
                                                                                                  columnspan=2)
    return window


def reset_progress_labels(info_labels, value_labels):
    index = 0
    while index < len(info_labels):
        info_labels[index].destroy()
        value_labels[index].destroy()
        index += 1
