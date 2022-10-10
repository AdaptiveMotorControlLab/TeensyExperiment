from tkinter import Tk, Toplevel, Label, Button, Entry, Radiobutton, END, DISABLED, IntVar, StringVar, messagebox, \
    filedialog, simpledialog
from tkinter.ttk import Combobox


def gui_config_window(self, _ParamsGui):
    Label(_ParamsGui.window, text="Config: ").grid(row=_ParamsGui.cur_row, column=0)
    self.setup_name = StringVar(_ParamsGui.window, value=_ParamsGui.initial_setup)
    self.setup_entry = Combobox(_ParamsGui.window, textvariable=self.setup_name, width=_ParamsGui.combobox_width)
    self.setup_entry['values'] = tuple(self.setup_list) + ('Create New Setup',)
    self.setup_entry.bind("<<ComboboxSelected>>", self.change_setup)
    self.setup_entry.grid(sticky="nsew", row=_ParamsGui.cur_row, column=1)
    Button(_ParamsGui.window, text="Remove Setup", command=self.remove_setup).grid(sticky="nsew",
                                                                                   row=_ParamsGui.cur_row, column=2)
    _ParamsGui.cur_row += 1


def gui_rig_window(self, _ParamsGui):
    Label(_ParamsGui.window, text="Rig: ").grid(row=_ParamsGui.cur_row, column=0)
    self.rig = StringVar(_ParamsGui.window, value=_ParamsGui.initial_rig)
    self.rig_entry = Combobox(_ParamsGui.window, textvariable=self.rig, width=_ParamsGui.combobox_width)
    self.rig_entry['values'] = tuple(self.setup['rigs'].keys()) + ('Add New Rig',)
    self.rig_entry.grid(sticky="nsew", row=_ParamsGui.cur_row, column=1)
    Button(_ParamsGui.window, text="Connect", command=self.connect_teensy).grid(sticky="nsew",
                                                                                row=_ParamsGui.cur_row, column=2)
    _ParamsGui.cur_row += 1


def gui_current_rig_window(self, _ParamsGui):
    Label(_ParamsGui.window, text="Current Rig: ").grid(row=_ParamsGui.cur_row, column=0)
    self.rig_label = Label(_ParamsGui.window, text="Not Connected")
    self.rig_label.grid(sticky="nsew", row=_ParamsGui.cur_row, column=1)
    Button(_ParamsGui.window, text="Disconnect", command=self.disconnect_teensy).grid(sticky="nsew",
                                                                                      row=_ParamsGui.cur_row, column=2)
    _ParamsGui.cur_row += 1


def gui_subject_window(self, _ParamsGui):
    Label(_ParamsGui.window, text="Subject: ").grid(sticky="n", row=_ParamsGui.cur_row, column=0)
    self.subject = StringVar(_ParamsGui.window)
    self.subject_entry = Combobox(_ParamsGui.window, textvariable=self.subject, width=_ParamsGui.combobox_width)
    self.subject_entry['values'] = tuple(self.setup['subjects'])
    self.subject_entry.grid(sticky="nsew", row=_ParamsGui.cur_row, column=1)
    Button(_ParamsGui.window, text="Add Subject",
           command=self.add_sub_to_cfg).grid(sticky="nsew", row=_ParamsGui.cur_row, column=2)
    Button(_ParamsGui.window, text="Remove Subject",
           command=self.rm_sub_from_cfg).grid(sticky="nsew", row=_ParamsGui.cur_row + 1, column=2)
    _ParamsGui.cur_row += 1


def gui_attempt_window(self, _ParamsGui):
    Label(_ParamsGui.window, text="Attempt: ").grid(sticky="n", row=_ParamsGui.cur_row, column=0)
    self.attempt = StringVar(_ParamsGui.window)
    self.attempt_entry = Combobox(_ParamsGui.window, textvariable=self.attempt, width=_ParamsGui.combobox_width)
    self.attempt_entry['values'] = tuple(range(1, 10))
    self.attempt_entry.current(0)
    self.attempt_entry.grid(sticky="nsew", row=_ParamsGui.cur_row, column=1)
    _ParamsGui.cur_row += 1


def gui_save_dir_window(self, _ParamsGui):
    Label(_ParamsGui.window, text="Save Dir: ").grid(row=_ParamsGui.cur_row, column=0)
    self.out_dir = StringVar(_ParamsGui.window)
    self.out_dir_entry = Combobox(_ParamsGui.window, textvariable=self.out_dir, width=_ParamsGui.combobox_width)
    self.out_dir_entry['values'] = ('', 'Browse') if len(self.setup['out_dir']) == 0 else tuple(
        self.setup['out_dir']) + ('Browse',)
    self.out_dir_entry.current(0)
    self.out_dir_entry.bind("<<ComboboxSelected>>", self.browse_out_dir)
    self.out_dir_entry.grid(sticky="nsew", row=_ParamsGui.cur_row, column=1)
    # Button(window, text="Browse", command=self.browse_out_dir).grid(sticky="nsew", row=cur_row, column=2)
    Button(_ParamsGui.window, text="Remove Dir", command=self.rm_out_dir).grid(sticky="nsew",
                                                                               row=_ParamsGui.cur_row, column=2)
    _ParamsGui.cur_row += 1


def gui_task_window(self, _ParamsGui):
    Label(_ParamsGui.window, text="Task Dir: ").grid(row=_ParamsGui.cur_row, column=0)
    self.task_spec.task_dir = StringVar(_ParamsGui.window, value=self.setup['task_dir'])
    Entry(_ParamsGui.window, textvariable=self.task_dir).grid(sticky="nsew", row=_ParamsGui.cur_row, column=1)
    Button(_ParamsGui.window, text="Browse", command=self.browse_task_dir).grid(sticky="nsew",
                                                                                row=_ParamsGui.cur_row, column=2)
    _ParamsGui.cur_row += 1

    Label(_ParamsGui.window, text="Task: ").grid(sticky="n", row=_ParamsGui.cur_row, column=0)
    self.task_spec.task_name = StringVar(_ParamsGui.window)
    self.task_spec.task_entry = Combobox(_ParamsGui.window, textvariable=self.task_name,
                                         width=_ParamsGui.combobox_width)
    self.task_spec.task_entry['values'] = tuple(self.task_params.keys())
    self.task_spec.task_entry.grid(sticky="nsew", row=_ParamsGui.cur_row, column=1)
    Button(_ParamsGui.window, text="Edit Task", command=self.edit_task).grid(sticky="nsew",
                                                                             row=_ParamsGui.cur_row, column=2)
    _ParamsGui.cur_row += 1

    # Button(window, text="Init Task", command=self.init_task).grid(sticky="nsew", row=cur_row, column=2)
    Label(_ParamsGui.window, text="Current Task: ").grid(row=_ParamsGui.cur_row, column=0)
    self.task_spec.task_label = Label(_ParamsGui.window, text="No Task")
    self.task_spec.task_label.grid(sticky="nsew", row=_ParamsGui.cur_row, column=1)
    _ParamsGui.cur_row += 1


def gui_save_data(self, _ParamsGui):
    Button(_ParamsGui.window, text="Save Task Data",
           command=self.save_data).grid(sticky="nsew", row=_ParamsGui.cur_row, column=1, columnspan=1)


def gui_close(self, _ParamsGui):
    # Button(window, text="Close", command=lambda: setattr(self, "gui_on", False)).grid(sticky="nsew", row=cur_row, column=1, columnspan=1)
    Button(_ParamsGui.window, text="Close",
           command=self.check_close).grid(sticky="nsew", row=_ParamsGui.cur_row, column=1, columnspan=1)
    _ParamsGui.cur_row += 1


def gui_start_stop_window(self, _ParamsGui):
    self.task_on_button = False
    self.task_on = IntVar(_ParamsGui.window, value=0)
    Radiobutton(_ParamsGui.window, text="Ready", indicatoron=0, variable=self.task_on, value=-1,
                command=self.init_task).grid(
        sticky="nsew", row=_ParamsGui.cur_row, column=1)
    _ParamsGui.cur_row += 1
    Radiobutton(_ParamsGui.window, text="Start", indicatoron=0, variable=self.task_on, value=1,
                command=self.run_task).grid(
        sticky="nsew", row=_ParamsGui.cur_row, column=1)
    _ParamsGui.cur_row += 1
    Radiobutton(_ParamsGui.window, text="Stop", indicatoron=0, variable=self.task_on, value=0,
                command=self.stop_task).grid(
        sticky="nsew", row=_ParamsGui.cur_row, column=1)
    _ParamsGui.cur_row += 1
