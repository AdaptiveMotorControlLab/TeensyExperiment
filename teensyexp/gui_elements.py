from tkinter import Tk, Toplevel, Label, Button, Entry, Radiobutton, END, DISABLED, IntVar, StringVar, messagebox, \
    filedialog, simpledialog
from tkinter.ttk import Combobox


def gui_config_window(setup_info, spec, _ParamsGui):
    Label(_ParamsGui.window, text="Config: ").grid(row=_ParamsGui.cur_row, column=0)
    setup_info.setup_name = StringVar(_ParamsGui.window, value=_ParamsGui.initial_setup)
    setup_info.setup_entry = Combobox(_ParamsGui.window, textvariable=setup_info.setup_name,
                                      width=_ParamsGui.combobox_width)
    setup_info.setup_entry['values'] = tuple(setup_info.setup_list) + ('Create New Setup',)
    setup_info.setup_entry.bind("<<ComboboxSelected>>", setup_info.upload_configfile(spec, _ParamsGui.window))   #ADD NEW?
    setup_info.setup_entry.grid(sticky="nsew", row=_ParamsGui.cur_row, column=1)
    Button(_ParamsGui.window, text="Remove Setup", command=lambda: setup_info.remove_setup(_ParamsGui.window)).grid(sticky="nsew",
                                                                                         row=_ParamsGui.cur_row,
                                                                                         column=2)
    _ParamsGui.cur_row += 1


def gui_rig_window(setup_info, rig, teensy, _ParamsGui):
    Label(_ParamsGui.window, text="Rig: ").grid(row=_ParamsGui.cur_row, column=0)
    rig.rig = StringVar(_ParamsGui.window, value=_ParamsGui.initial_rig)
    rig.rig_entry = Combobox(_ParamsGui.window, textvariable=rig.rig, width=_ParamsGui.combobox_width)
    rig.rig_entry['values'] = tuple(setup_info.setup['rigs'].keys()) + ('Add New Rig',)
    rig.rig_entry.grid(sticky="nsew", row=_ParamsGui.cur_row, column=1)
    # connect_teensy(teensy, window, setup, rig)
    Button(_ParamsGui.window, text="Connect", command=lambda: teensy.connect_teensy(_ParamsGui.window, setup_info, rig)).grid(sticky="nsew",
                                                                                            row=_ParamsGui.cur_row,
                                                                                            column=2)
    _ParamsGui.cur_row += 1


def gui_current_rig_window(rig, teensy, _ParamsGui):
    Label(_ParamsGui.window, text="Current Rig: ").grid(row=_ParamsGui.cur_row, column=0)
    rig.rig_label = Label(_ParamsGui.window, text="Not Connected")
    rig.rig_label.grid(sticky="nsew", row=_ParamsGui.cur_row, column=1)
    Button(_ParamsGui.window, text="Disconnect", command=lambda: teensy.disconnect_teensy(rig)).grid(sticky="nsew",
                                                                                        row=_ParamsGui.cur_row,
                                                                                        column=2)
    _ParamsGui.cur_row += 1


def gui_subject_window(setup_info, subject, _ParamsGui):
    Label(_ParamsGui.window, text="Subject: ").grid(sticky="n", row=_ParamsGui.cur_row, column=0)
    subject.subject_spec = StringVar(_ParamsGui.window)
    subject.subject_entry = Combobox(_ParamsGui.window, textvariable=subject.subject_spec,
                                     width=_ParamsGui.combobox_width)
    subject.subject_entry['values'] = tuple(setup_info.setup['subjects'])
    subject.subject_entry.grid(sticky="nsew", row=_ParamsGui.cur_row, column=1)
    Button(_ParamsGui.window, text="Add Subject",
           command=lambda: subject.add_sub_to_cfg(setup_info, _ParamsGui.window)).grid(sticky="nsew", row=_ParamsGui.cur_row, column=2)
    Button(_ParamsGui.window, text="Remove Subject",
           command=lambda:
           subject.rm_sub_from_cfg(setup_info, _ParamsGui.window)).grid(sticky="nsew", row=_ParamsGui.cur_row + 1, column=2)
    _ParamsGui.cur_row += 1


def gui_attempt_window(attempt, _ParamsGui):
    Label(_ParamsGui.window, text="Attempt: ").grid(sticky="n", row=_ParamsGui.cur_row, column=0)
    attempt.attempt = StringVar(_ParamsGui.window)
    attempt.attempt_entry = Combobox(_ParamsGui.window, textvariable=attempt.attempt, width=_ParamsGui.combobox_width)
    attempt.attempt_entry['values'] = tuple(range(1, 10))
    attempt.attempt_entry.current(0)
    attempt.attempt_entry.grid(sticky="nsew", row=_ParamsGui.cur_row, column=1)
    _ParamsGui.cur_row += 1


def gui_save_dir_window(setup_info, dir, _ParamsGui):
    Label(_ParamsGui.window, text="Save Dir: ").grid(row=_ParamsGui.cur_row, column=0)
    dir.out_dir = StringVar(_ParamsGui.window)
    dir.out_dir_entry = Combobox(_ParamsGui.window, textvariable=dir.out_dir, width=_ParamsGui.combobox_width)
    dir.out_dir_entry['values'] = ('', 'Browse') if len(setup_info.setup['out_dir']) == 0 else tuple(
        setup_info.setup['out_dir']) + ('Browse',)
    dir.out_dir_entry.current(0)
    dir.out_dir_entry.bind("<<ComboboxSelected>>", dir.browse_out_dir)
    dir.out_dir_entry.grid(sticky="nsew", row=_ParamsGui.cur_row, column=1)
    Button(_ParamsGui.window, text="Browse", command=lambda: dir.browse_out_dir(setup_info, _ParamsGui.window)).grid(sticky="nsew", row=_ParamsGui.cur_row, column=2)
    Button(_ParamsGui.window, text="Remove Dir", command=lambda: dir.rm_out_dir(setup_info, _ParamsGui.window)).grid(sticky="nsew", row=_ParamsGui.cur_row, column=2)
    _ParamsGui.cur_row += 1


def gui_task_window(setup_info, task_spec, _ParamsGui):
    Label(_ParamsGui.window, text="Task Dir: ").grid(row=_ParamsGui.cur_row, column=0)
    task_spec.task_dir = StringVar(_ParamsGui.window, value=setup_info.setup['task_dir'])
    Entry(_ParamsGui.window, textvariable=task_spec.task_dir).grid(sticky="nsew", row=_ParamsGui.cur_row, column=1)
    Button(_ParamsGui.window, text="Browse", command=lambda: task_spec.browse_task_dir(setup_info, _ParamsGui.window)).grid(sticky="nsew",
                                                                                     row=_ParamsGui.cur_row, column=2)
    _ParamsGui.cur_row += 1

    Label(_ParamsGui.window, text="Task: ").grid(sticky="n", row=_ParamsGui.cur_row, column=0)
    task_spec.task_name = StringVar(_ParamsGui.window)
    task_spec.task_entry = Combobox(_ParamsGui.window, textvariable=task_spec.task_name,
                                    width=_ParamsGui.combobox_width)
    if task_spec.task_params:
        task_spec.task_entry['values'] = tuple(task_spec.task_params.keys())
    task_spec.task_entry.grid(sticky="nsew", row=_ParamsGui.cur_row, column=1)
    Button(_ParamsGui.window, text="Edit Task", command=task_spec.edit_task).grid(sticky="nsew",
                                                                                  row=_ParamsGui.cur_row, column=2)
    _ParamsGui.cur_row += 1

    # Button(window, text="Init Task", command=self.init_task).grid(sticky="nsew", row=cur_row, column=2)
    Label(_ParamsGui.window, text="Current Task: ").grid(row=_ParamsGui.cur_row, column=0)
    task_spec.task_label = Label(_ParamsGui.window, text="No Task")
    task_spec.task_label.grid(sticky="nsew", row=_ParamsGui.cur_row, column=1)
    _ParamsGui.cur_row += 1


def gui_save_data(save_data, _ParamsGui):
    Button(_ParamsGui.window, text="Save Task Data",
           command=save_data).grid(sticky="nsew", row=_ParamsGui.cur_row, column=1, columnspan=1)


def gui_close(check_close, _ParamsGui):
    # Button(window, text="Close", command=lambda: setattr(self, "gui_on", False)).grid(sticky="nsew", row=cur_row, column=1, columnspan=1)
    Button(_ParamsGui.window, text="Close",
           command=check_close).grid(sticky="nsew", row=_ParamsGui.cur_row, column=1, columnspan=1)
    _ParamsGui.cur_row += 1


def gui_start_stop_window(spec, next_row, _ParamsGui):
    spec.task_spec.task_on_button = False
    spec.task_spec.task_on = IntVar(_ParamsGui.window, value=0)
    Radiobutton(_ParamsGui.window, text="Ready", indicatoron=0, variable=spec.task_spec.task_on, value=-1,
                command=lambda: spec.task_spec.init_task(spec, _ParamsGui.window, next_row)).grid(
        sticky="nsew", row=_ParamsGui.cur_row, column=1)
    _ParamsGui.cur_row += 1
    Radiobutton(_ParamsGui.window, text="Start", indicatoron=0, variable=spec.task_spec.task_on, value=1,
                command=lambda: spec.task_spec.run_task(spec, _ParamsGui.window, next_row)).grid(
        sticky="nsew", row=_ParamsGui.cur_row, column=1)
    _ParamsGui.cur_row += 1
    Radiobutton(_ParamsGui.window, text="Stop", indicatoron=0, variable=spec.task_spec.task_on, value=0,
                command=spec.task_spec.stop_task).grid(
        sticky="nsew", row=_ParamsGui.cur_row, column=1)
    _ParamsGui.cur_row += 1
