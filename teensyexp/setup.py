import importlib.util
import inspect
import json
import os
import sys
from tkinter import messagebox, simpledialog

from teensyexp.dynamic_module_load import update_tasks
from helpers import get_setup_list, _get_setup_file_name, debug_print, setup_filename


class SetupSpec(object):
    
    def __init__(self, spec):
        self.setup_entry = None
        self.setup_name = None
        self.setup_list = get_setup_list()  # from .json config file
        self.setup = self.load_setup(spec, window=None)

    def load_setup(self, spec, window, name=setup_filename):
        if name is None:
            setup = {}
        else:
            setup_file = setup_filename  # _get_setup_file_name(name)
            if not os.path.isfile(setup_file):
                debug_print("load_setup not path", setup_file)
                if window is not None:  # hasattr(self, "window"):
                    messagebox.showerror("Setup does not exist!",
                                         "This setup file does not exist, "
                                         "please create a new setup file with this name.",
                                         parent=window)
                    self.setup_name.set("")
                    self.remove_setup(window, name)
                return {}

            setup = json.load(open(setup_file, 'r'))
            debug_print("load_setup,json load", setup)

        # import tasks and load task_list
        if 'task_dir' not in setup:
            setup['task_dir'] = ''  # todo sens?

        if spec.task_spec.task_dir:
            spec.task_spec.task_dir = setup['task_dir']
        #update_tasks(spec.task_spec, window) to load?

        # get rig info
        if 'rigs' not in setup:
            setup['rigs'] = {}
        if spec.rig_spec.rig_entry:
            spec.rig_spec.rig_entry['values'] = tuple(setup['rigs'].keys()) + ('Add New Rig',)
            spec.rig_spec.rig.set("" if len(setup['rigs'].keys()) == 0 else list(setup['rigs'].keys())[0])

        # get subjects info
        if 'subjects' not in setup:
            setup['subjects'] = []
        if spec.subject_spec.subject_entry:
            spec.subject_spec.subject_entry['values'] = tuple(setup['subjects'])

        # get dir info
        if 'out_dir' not in setup:
            setup['out_dir'] = []
        if spec.dir_spec.out_dir_entry:
            spec.dir_spec.out_dir_entry['values'] = tuple(setup['out_dir']) + ('Browse',)
            spec.dir_spec.out_dir.set(setup['out_dir'][0] if len(setup['out_dir']) > 0 else "")

        debug_print("load_setup", setup)

        return setup

    def save_setup(self, window, setup=None, setup_name=None, notify=False):
        setup = self.setup if setup is None else setup
        setup_name = self.setup_name.get() if setup_name is None else setup_name
        json.dump(setup, open(_get_setup_file_name(setup_name), 'w'))
        if notify:
            messagebox.showinfo("Config Saved", "Configuration file has been saved.", parent=window)

    def reset_setup(self, name):
        self.save_setup({}, name)

    def upload_configfile(self, spec, window, event=None):
        ret = True
        config_file = self.setup_name.get()
        if config_file == 'Create New Setup':
            ret = self.add_new_configfile(window)
        if ret:
            self.setup = self.load_setup(spec, window, config_file)
        else:
            self.setup_name.set("")

    def add_new_configfile(self, window):
        # get new setup name
        new_name = simpledialog.askstring("", "Please enter a name (no special characters).", parent=window)

        if new_name:
            if new_name not in self.setup_list:
                self.setup_list.append(new_name)
                self.setup_entry['values'] = tuple(self.setup_list) + ('Create New Setup',)
                self.setup_name.set(new_name)
                self.reset_setup(new_name)
            return True
        else:
            return False
    #GUI
    def remove_setup(self, window, name=None):
        if name is None:
            name = self.setup_name.get()
        delete_setup = messagebox.askyesnocancel("Delete Setup Permanently?",
                                                 "Would you like to delete the setup permanently (yes),\n"
                                                 "remove the setup from the list for this session (no),\n"
                                                 "or neither (cancel).",
                                                 parent=window)
        if delete_setup is not None:
            if delete_setup:
                os.remove(_get_setup_file_name(name))
            if delete_setup and name in self.setup_list:
                self.setup_list.remove(name)
            self.setup_entry['values'] = tuple(self.setup_list) + ('Create New Setup')
            self.setup_name.set("")
            # TODO :: reset to default drop down boxes!
