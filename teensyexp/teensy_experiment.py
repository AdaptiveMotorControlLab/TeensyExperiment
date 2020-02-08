'''
GUI to run teensy experiments
    - system setup information taken from system_setup.json (which is written by system_setup.py)

GK 05/07/2019
'''

import os
import sys
import json
import pickle
from tkinter import Tk, Label, Button, Entry, Radiobutton, END, LEFT, IntVar, StringVar, messagebox, filedialog, simpledialog
from tkinter.ttk import Combobox
import numpy as np
import importlib
import inspect
import threading
import datetime
import time

# import system_setup
from . import Teensy

class TeensyExperimentGUI(object):

    def __init__(self):

        ### load configuration from json file
        self.setup_list = self.get_setup_list()
        self.setup = self.load_setup('default')
        self.window = self.create_gui()
        self.task = None
        self.teensy = None


    def get_setup_list(self):
        return [os.path.splitext(f)[0] for f in os.listdir(os.path.dirname(self.get_setup_file_name()))]


    def get_default_path(self):
        return os.path.dirname(os.path.realpath(__file__))


    def get_setup_file_name(self, name='default'):
        return os.path.normpath(self.get_default_path() + '/cfg/' + name + '.json')


    def load_setup(self, name='default'):

        # if hasattr(self, "setup_name"):
        #     name = self.setup_name.get()
        # else:
        #     name = "default"

        setup_file = self.get_setup_file_name(name)
        if not os.path.isfile(setup_file):
            parent_window = self.window if hasattr(self, "window") else None
            messagebox.showerror("Setup does not exist!", "This setup file does not exist! Resetting it to default settings.", parent=parent_window)
            self.reset_setup(name)

        setup = json.load(open(setup_file, 'r'))
        # if name=='default':
        #     self.setup_list = setup['cfg_list']
        #     if 'last_config' in setup:
        #         if setup['last_config']:
        #             name = setup['last_config']
        #             setup = json.load(open(name+'.json', 'r'))

        # import tasks and load task_list
        if 'task_dir' not in setup:
            setup['task_dir'] = os.path.normpath(self.get_default_path() + '/tasks')
        if hasattr(self, 'task_dir'):
            self.task_dir.set(setup['task_dir'])
        self.update_tasks(setup['task_dir'])

        # get rig info
        if 'rigs' not in setup:
            setup['rigs'] = {}
        if hasattr(self, "rig_entry"):
            self.rig_entry['values'] = tuple(setup['rigs'].keys()) + ('Add New Rig', )

        if 'subjects' not in setup:
            setup['subjects'] = []
        if hasattr(self, "subject_entry"):
            self.subject_entry['values'] = tuple(setup['subjects'])

        if 'out_dir' not in setup:
            setup['out_dir'] = []
        if hasattr(self, "out_dir_entry"):
            self.out_dir_entry['values'] = tuple(setup['out_dir']) + ('Browse', )

        return setup


    def save_setup(self, setup=None, setup_name=None, notify=False):
        setup = self.setup if setup is None else setup
        setup_name = self.setup_name.get() if setup_name is None else setup_name
        json.dump(setup, open(self.get_setup_file_name(setup_name), 'w'))
        if notify:
            messagebox.showinfo("Config Saved", "Configuration file has been saved.", parent=self.window)


    def reset_setup(self, name='default'):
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

    def remove_setup(self):

        delete_setup = messagebox.yesnocancel("Delete Setup Permanently?", "Would you like to delete the setup permanently (yes), remove the setup from the list for this session (no), or neither (cancel).", parent=self.window)
        if delete_setup is not None:
            if delete_setup:
                os.remove(self.get_setup_file_name(self.setup_name.get()))
            self.setup_list.remove(self.setup_name.get())
            self.setup_entry['values'] = tuple(self.setup_list) + ('Create New Setup',)
            self.setup_name.set("")


    def update_tasks(self, task_dir):

        sys.path.insert(0, os.path.normpath(os.path.dirname(task_dir)))
        task_spec = importlib.util.find_spec(os.path.normpath(os.path.basename(task_dir)))
        try:
            self.task_module = importlib.util.module_from_spec(task_spec)
            task_spec.loader.exec_module(self.task_module)
            task_list = [t for t in dir(self.task_module) if '__' not in t]
        except AttributeError:
            messagebox.showerror("Failed to load tasks!", "Failed to load tasks from directory = " + task_dir + ".\nPlease select a different directory.", parent=self.window)
            task_list = []

        #task_list = [t for t in dir(self.task_module) if '__' not in t]

        self.task_params = {}
        for t in task_list:
            obj = getattr(self.task_module, t)
            args = inspect.getargspec(obj)
            self.task_params[t] = {}
            for i in range(2, len(args[0])):
                self.task_params[t][args[0][i]] = args[3][i-2]

        if hasattr(self, 'task_entry'):
            self.task_entry['values'] = tuple(self.task_params.keys())

    def add_new_rig(self):

        new_rig_gui = Tk()
        new_rig_gui.title("Add New Rig")

        # get serial ports with Arduino or Teensy
        from serial.tools.list_ports import comports
        ports = []
        look_for = ['USB Serial Device', 'Teensy', 'Arduino']
        for p in comports():
            if any([l in p.description for l in look_for]):
                ports.append(p[0])

        new_rig_gui.cur_row = 0

        Label(new_rig_gui, text="Rig Name: ").grid(sticky="w", row=new_rig_gui.cur_row, column=0)
        this_rig = StringVar(new_rig_gui)
        Entry(new_rig_gui, textvariable=this_rig).grid(sticky="nsew", row=new_rig_gui.cur_row, column=1)
        new_rig_gui.cur_row += 1

        Label(new_rig_gui, text="Port: ").grid(sticky="w", row=new_rig_gui.cur_row, column=0)
        this_port = StringVar(new_rig_gui)
        port_entry = Combobox(new_rig_gui, textvariable=this_port)
        port_entry['values'] = tuple(ports)
        port_entry.grid(sticky="nsew", row=new_rig_gui.cur_row, column=1)
        new_rig_gui.cur_row += 1

        Label(new_rig_gui, text="Baud Rate: ").grid(sticky="w", row=new_rig_gui.cur_row, column=0)
        this_baud = StringVar(new_rig_gui, value="115200")
        baud_entry = Combobox(new_rig_gui, textvariable=this_baud)
        baud_entry['values'] = ('9600', '14400', '19200', '28800', '38400', '57600', '115200')
        baud_entry.grid(sticky="nsew", row=new_rig_gui.cur_row, column=1)
        new_rig_gui.cur_row += 1

        Label(new_rig_gui, text="Inputs: ").grid(sticky="w", row=new_rig_gui.cur_row, column=0)
        this_inputs = StringVar(new_rig_gui)
        Entry(new_rig_gui, textvariable=this_inputs).grid(sticky="nsew", row=new_rig_gui.cur_row, column=1)
        new_rig_gui.cur_row += 1

        Label(new_rig_gui, text="").grid(sticky="w", row=new_rig_gui.cur_row, column=0)
        new_rig_gui.cur_row += 1

        def add_teensy_output(new_rig_gui):
            Label(new_rig_gui, text="Name: ").grid(sticky="w", row=new_rig_gui.cur_row, column=0)
            new_rig_gui.output_names.append(StringVar(new_rig_gui))
            Entry(new_rig_gui, textvariable=new_rig_gui.output_names[-1]).grid(sticky="nsew", row=new_rig_gui.cur_row, column=1)
            new_rig_gui.cur_row += 1

            Label(new_rig_gui, text="Command: ").grid(sticky="w", row=new_rig_gui.cur_row, column=0)
            new_rig_gui.output_commands.append(StringVar(new_rig_gui))
            Entry(new_rig_gui, textvariable=new_rig_gui.output_commands[-1]).grid(sticky="nsew", row=new_rig_gui.cur_row, column=1)
            new_rig_gui.cur_row += 1

            Label(new_rig_gui, text="Parameters: ").grid(sticky="w", row=new_rig_gui.cur_row, column=0)
            new_rig_gui.output_params.append(StringVar(new_rig_gui))
            Entry(new_rig_gui, textvariable=new_rig_gui.output_params[-1]).grid(sticky="nsew", row=new_rig_gui.cur_row, column=1)
            new_rig_gui.cur_row += 1

            Label(new_rig_gui, text="").grid(sticky="w", row=new_rig_gui.cur_row, column=0)
            new_rig_gui.cur_row += 1

        new_rig_gui.output_names = []
        new_rig_gui.output_commands = []
        new_rig_gui.output_params = []
        Label(new_rig_gui, text="Outputs: ").grid(sticky="w", row=new_rig_gui.cur_row, column=0)
        Button(new_rig_gui, text="Add Output", command=lambda : add_teensy_output(new_rig_gui)).grid(sticky="nsew", row=new_rig_gui.cur_row, column=1)
        new_rig_gui.cur_row += 1

        Label(new_rig_gui, text="").grid(sticky="w", row=new_rig_gui.cur_row, column=0)
        new_rig_gui.cur_row += 1

        def add_teensy_config(new_rig_gui):

            output_dict = {'start' : {'command' : 'A'},
                           'stop' : {'command' : 'Z'},
                           'reboot' : {'command' : 'Y'}}

            for i in range(len(new_rig_gui.output_names)):
                output_dict[new_rig_gui.output_names[i].get()] = {}
                output_dict[new_rig_gui.output_names[i].get()]['command'] =  new_rig_gui.output_commands[i].get()
                if new_rig_gui.output_params[i].get():
                    output_dict[new_rig_gui.output_names[i].get()]['params'] = new_rig_gui.output_params[i].get().split(',')

            self.setup['rigs'][this_rig.get()] = {'port' : this_port.get(),
                                     'baudrate' : this_baud.get(),
                                     'inputs' : this_inputs.get().split(','),
                                     'outputs' : output_dict}
            self.rig_entry['values'] = tuple(self.setup['rigs'].keys()) + ('Add New Rig',)

            if messagebox.askyesno("Save New Rig?", "Would you like to save the new rig to the configuration file?", parent=self.windpw):
                self.save_setup()
            new_rig_gui.destroy()

        Button(new_rig_gui, text="Submit", command=lambda : add_teensy_config(new_rig_gui)).grid(sticky="nsew", row=100, column=1)
        Button(new_rig_gui, text="Cancel", command=new_rig_gui.destroy).grid(sticky="nsew", row=101, column=1)
        new_rig_gui.mainloop()

    def connect_teensy(self):

        if self.rig.get() == 'Add New Rig':
            self.add_new_rig()
            return

        if self.teensy:
            if messagebox.askyesno("Already Connected!", "Already connected to: " + self.rig_label['text'] + ".\nWould you like to close this connection and connect to: " + self.rig.get() + "?", parent=self.window):
                self.disconnect_teensy()
            else:
                return

        teensy_info = self.setup['rigs'][self.rig.get()]
        self.teensy = Teensy(teensy_info['port'], teensy_info['baudrate'], teensy_info['inputs'], teensy_info['outputs'])
        self.rig_label['text'] = self.rig.get()

    def disconnect_teensy(self):

        if self.teensy:
            self.teensy.close()
            self.teensy = None
            self.rig_label['text'] = "Not Connected"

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
                self.out_dir_entry['values'] = tuple(self.setup['out_dir']) + ('Browse', )
                self.out_dir.set(new_dir)
                self.save_setup()

    def rm_out_dir(self):
        self.setup['out_dir'].remove(self.out_dir.get())
        self.out_dir_entry['values'] = tuple(self.setup['out_dir']) + ('Browse', )
        self.out_dir.set("")
        self.save_setup()

    def browse_task_dir(self):
        new_dir = filedialog.askdirectory(parent=self.window, title="Select Task Directory")
        if new_dir:
            if new_dir != self.task_dir.get():
                self.setup['task_dir'] = new_dir
                self.task_dir.set(new_dir)
                self.update_tasks(new_dir)
                self.save_setup()

    def submit_params(self, window, entries):
        index = 0
        for key, value in self.task_params[self.task_name.get()].items():
            convert_type = type(value) if type(value) is not list else type(value[0])
            split_entries = entries[index].get().split(',')
            if (len(split_entries) > 1) or (type(value) is list):
                self.task_params[self.task_name.get()][key] = np.array(split_entries, dtype=convert_type).tolist()
            else:
                self.task_params[self.task_name.get()][key] = convert_type(split_entries[0])
            index += 1
        window.quit()
        window.destroy()

    def create_param_gui(self):
        window = Tk()
        window.title(self.task_name.get() + " -- enter parameters")

        cur_row = 0
        entry_vars = []
        entries = []
        for key, value in self.task_params[self.task_name.get()].items():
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

        if not self.teensy:

            messagebox.showerror("No Rig!", "The rig has not been initialized.\nPlease connect to the rig before starting the task!", parent=self.window)

        else:

            task_object = getattr(self.task_module, self.task_name.get())
            self.task = task_object(self.teensy, **self.task_params[self.task_name.get()])
            self.task_label['text'] = self.task_name.get()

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
                if self.teensy:
                    self.teensy.close()
            except Exception as e:
                print(e)
            finally:
                self.window.quit()
                self.window.destroy()

    def create_gui(self):

        window = Tk()
        window.title("Teensy Experiment")
        cur_row = 0
        combobox_width = 15


        # select cfg file
        Label(window, text="Config: ").grid(row=cur_row, column=0)
        self.setup_name = StringVar(window, value="default")
        self.setup_entry = Combobox(window, textvariable=self.setup_name, width=combobox_width)
        self.setup_entry['values'] = tuple(self.setup_list) + ('Create New Setup', )
        self.setup_entry.bind("<<ComboboxSelected>>", self.change_setup)
        self.setup_entry.grid(sticky="nsew", row=cur_row, column=1)
        Button(window, text="Remove Setup", command=self.remove_setup).grid(sticky="nsew", row=cur_row, column=2)
        cur_row += 1

        # empty line
        cur_row += 1

        # connect to rig
        Label(window, text="Rig: ").grid(row=cur_row, column=0)
        self.rig = StringVar(window)
        self.rig_entry = Combobox(window, textvariable=self.rig, width=combobox_width)
        self.rig_entry['values'] = tuple(self.setup['rigs'].keys()) + ('Add New Rig',)
        self.rig_entry.current(0)
        self.rig_entry.grid(sticky="nsew", row=cur_row, column=1)
        Button(window, text="Connect", command=self.connect_teensy).grid(sticky="nsew", row=cur_row, column=2)
        cur_row += 1

        Label(window, text="Current Rig: ").grid(row=cur_row, column=0)
        self.rig_label = Label(window, text="Not Connected")
        self.rig_label.grid(sticky="nsew", row=cur_row, column=1)
        Button(window, text="Disconnect", command=self.disconnect_teensy).grid(sticky="nsew", row=cur_row, column=2)
        cur_row += 1

        # Empty line
        cur_row += 1

        # select subject
        Label(window, text="Subject: ").grid(sticky="n", row=cur_row, column=0)
        self.subject = StringVar(window)
        self.subject_entry = Combobox(window, textvariable=self.subject, width=combobox_width)
        self.subject_entry['values'] = tuple(self.setup['subjects'])
        self.subject_entry.grid(sticky="nsew", row=cur_row, column=1)
        Button(window, text="Add Subject", command=self.add_sub_to_cfg).grid(sticky="nsew", row=cur_row, column=2)
        Button(window, text="Remove Subject", command=self.rm_sub_from_cfg).grid(sticky="nsew", row=cur_row+1, column=2)
        cur_row += 1

        # select attmept
        Label(window, text="Attempt: ").grid(sticky="n", row=cur_row, column=0)
        self.attempt = StringVar(window)
        self.attempt_entry = Combobox(window, textvariable=self.attempt, width=combobox_width)
        self.attempt_entry['values'] = tuple(range(1,10))
        self.attempt_entry.current(0)
        self.attempt_entry.grid(sticky="nsew", row=cur_row, column=1)
        cur_row += 1

        # select data directory
        Label(window, text="Save Dir: ").grid(row=cur_row, column=0)
        self.out_dir = StringVar(window)
        self.out_dir_entry = Combobox(window, textvariable=self.out_dir, width=combobox_width)
        self.out_dir_entry['values'] = ('', 'Browse') if len(self.setup['out_dir']) == 0 else tuple(self.setup['out_dir']) + ('Browse', )
        self.out_dir_entry.current(0)
        self.out_dir_entry.bind("<<ComboboxSelected>>", self.browse_out_dir)
        self.out_dir_entry.grid(sticky="nsew", row=cur_row, column=1)
        #Button(window, text="Browse", command=self.browse_out_dir).grid(sticky="nsew", row=cur_row, column=2)
        Button(window, text="Remove Dir", command=self.rm_out_dir).grid(sticky="nsew", row=cur_row, column=2)
        cur_row += 1

        # 2 empty lines
        cur_row += 2

        # select and initialize task
        Label(window, text="Task Dir: ").grid(row=cur_row, column=0)
        self.task_dir = StringVar(window, value=self.setup['task_dir'])
        Entry(window, textvariable=self.task_dir).grid(sticky="nsew", row=cur_row, column=1)
        Button(window, text="Browse", command=self.browse_task_dir).grid(sticky="nsew", row=cur_row, column=2)
        cur_row += 1

        Label(window, text="Task: ").grid(sticky="n", row=cur_row, column=0)
        self.task_name = StringVar(window)
        self.task_entry = Combobox(window, textvariable=self.task_name, width=combobox_width)
        self.task_entry['values'] = tuple(self.task_params.keys())
        self.task_entry.grid(sticky="nsew", row=cur_row, column=1)
        Button(window, text="Edit Task", command=self.edit_task).grid(sticky="nsew", row=cur_row, column=2)
        cur_row += 1

        Button(window, text="Init Task", command=self.init_task).grid(sticky="nsew", row=cur_row, column=2)
        Label(window, text="Current Task: ").grid(row=cur_row, column=0)
        self.task_label = Label(window, text="No Task")
        self.task_label.grid(sticky="nsew", row=cur_row, column=1)
        cur_row += 1

        # empty line
        cur_row += 1

        # start and stop task
        self.task_on = IntVar(window, value=0)
        Radiobutton(window, text="Start", indicatoron=0, variable=self.task_on, value=1, command=self.run_task).grid(sticky="nsew", row=cur_row, column=1)
        cur_row += 1
        Radiobutton(window, text="Stop", indicatoron=0, variable=self.task_on, value=0).grid(sticky="nsew", row=cur_row, column=1)
        cur_row += 1

        # Empty line
        cur_row += 1

        # save data
        Button(window, text="Save Task Data", command=self.save_data).grid(sticky="nsew", row=cur_row, column=1, columnspan=1)
        cur_row +=1

        # Empty line
        cur_row += 1

        # close
        Button(window, text="Close", command=self.close_window).grid(sticky="nsew", row=cur_row, column=1, columnspan=1)


        # configure size of empty rows
        col_count, row_count = window.grid_size()
        for r in range(row_count):
            window.grid_rowconfigure(r, minsize=20)


        self.next_row = cur_row + 1
        return window

    def run_gui(self):
        self.window.mainloop()

if __name__ == "__main__":
    exp = TeensyExperimentGUI()
    exp.run_gui()
