import copy
import threading
import time
from tkinter import messagebox, Label, filedialog

from DLCLiveRender.dlcliverender import UnityDLCLive
from TeensyExperiment.teensyexp import UnityTask, GuiTask, Task
from helpers import create_param_gui, reset_progress_labels, debug_print
from teensy_tasks.wheels import AugReg_discrim

debug = True

# Functions, helpers
def check_task_progress(spec, window, next_row, info=None):  #TODO add labels

    if info is None:
        info = spec.task_spec.task_info

    index = 0
    if spec.labels_spec.info_labels and len( spec.labels_spec.info_labels) == 0:
        for k, v in info.items():
            spec.labels_spec.info_labels.append(Label(window, text=k + ': '))
            spec.labels_spec.info_labels[-1].grid(row=next_row + index, column=0)
            spec.labels_spec.value_labels.append(Label(window, text=str(v)))
            spec.labels_spec.value_labels[-1].grid(row=next_row + index, column=1)
            index += 1
    elif info:
        for k, v in info.items():
            if spec.labels_spec.value_labels:
                spec.labels_spec.value_labels[index]['text'] = str(v)
                index += 1

    # if not initial:
    #     if self.task_on_button:
    #         self.window.after(1, self.check_task_progress)
    #     else:
    #         self.task_on.set(0)
    #         if self.gui_task:
    #             self.task.window.destroy()


class TaskSpec(object):

    def __init__(self):

        self.task = None  # from object?

        self.task_info = None

        # fill via gui
        self.task_dir = None
        self.task_name = None  # ?
        self.task_entry = None
        self.task_entry = None
        self.task_entry = None
        self.task_label = []

        # thread
        self.task_thread = None
        self.task_on = False

        self.task_on_button = False

        # need for init
        # input from setup (load from task dir/module?)

        self.task_params = None
        self.task_module = None

        self.gui_task = False
        self.unity_task = False

    def browse_task_dir(self, setup_info, window):
        new_dir = filedialog.askdirectory(parent=window, title="Select Task Directory")
        if new_dir:
            if new_dir != self.task_dir.get():
                setup_info.setup['task_dir'] = new_dir
                self.task_dir.set(new_dir)
                self.task_module(new_dir)  # wtf ()
                setup_info.save_setup(window)

    def edit_task(self, window):
        if self.task_name.get():
            param_gui = create_param_gui(window, self)
        else:
            messagebox.showerror("No Task", "No task selected. Please select a task first.", parent=window)

    def init_task_auto(self, teensy, window, info_labels, value_labels, next_row):
        global debug
        debug_print("init_task", "start")
        if not debug and not teensy:
            messagebox.showerror("No Rig!",
                                 "The rig has not been initialized.\n"
                                 "Please connect to the rig before starting the task!",
                                 parent=window)
            self.task_on = False

        elif self.task_on_button is True:
            messagebox.showerror("Task Running!",
                                 "A task is currently running.\n"
                                 "Please stop the current task before preparing another one.",
                                 parent=window)
            self.task_on = True

        else:  # need task_module, task_name, task_params, teensy; what is input? gui?
            task_object = getattr(self.task_module, self.task_name)  # wtf module and name
            debug_print("init_task_obj", self.task_module)
            debug_print("init_task_obj", self.task_name)
            task_params = copy.deepcopy(
                self.task_params[self.task_name])  # wtf get set, pool of tasks? check init pf params
            self.task = task_object(teensy,
                                    task_params)  # task = object (wtf) need teensy (why not rig) und params **task_param

            parent_class = [c.__name__ for c in
                            self.task.__class__.__mro__]  # get family of tasks. warum dynamically, but ok
            self.gui_task = True if 'GuiTask' in parent_class else False
            self.unity_task = True if 'UnityTask' in parent_class else False

            self.task_label['text'] = self.task_name.get()
            debug_print("init_task_gui", self.gui_task)
            debug_print("init_task_unity", self.unity_task)
            debug_print("init_task", self.task)
            self.task_on = True  # -1 set wtf

        try:
            reset_progress_labels(info_labels, value_labels)  # wtf labels are

        finally:
            info_labels = []
            value_labels = []
            self.task_info = self.task.get_info()  # from object?
            check_task_progress(self, info_labels, value_labels, window, next_row)

        return 1

    def init_task(self, spec, window, next_row):   #TODO module
        global debug
        # need task_module, task_name, task_params, teensy; what is input? gui?
        # task_object = getattr(self.task_module, self.task_name)  # wtf module and name
        # debug_print("init_task_obj", self.task_module)
        # debug_print("init_task_obj", self.task_name)
        # task_params = copy.deepcopy(
        #    self.task_params[self.task_name])  # wtf get set, pool of tasks? check init pf params

        self.task = AugReg_discrim(spec.teensy_spec)
        #self.task = UnityDLCLive()

        # task_object(teensy,
        #            task_params)  # task = object (wtf) need teensy (why not rig) und params **task_param

        # parent_class = [c.__name__ for c in
        #                self.task.__class__.__mro__]  # get family of tasks. warum dynamically, but ok
        self.gui_task = True  # if 'GuiTask' in parent_class else False
        self.unity_task = True  # if 'UnityTask' in parent_class else False
        #self.task_name =  "AugReg_discrim"
        self.task_name = "UnityDLCLive"
        # self.task_label['text'] = self.task_name  # .get() labels = from config file
        debug_print("init_task_gui", self.gui_task)
        debug_print("init_task_unity", self.unity_task)
        debug_print("init_task", self.task)
        self.task_on = True  # -1 set wtf

        # try:
        #     reset_progress_labels(info_labels, value_labels)  # wtf labels are

        # finally:
        #    info_labels = []
        #    value_labels = []
        #    self.task_info = self.task.get_info()  # from object?
        #    check_task_progress(self, info_labels, value_labels, window, next_row)

        return 1

    def _run_task_on_thread(self, teensy):
        self.task_on = self.task.start(teensy)
        exec_time = .001
        loop_time = 0
        continue_task = True

        while continue_task and self.task_on_button:  # True?
            curr_time = time.time()
            if curr_time > loop_time + exec_time:
                loop_time = curr_time
                continue_task, self.task_info = self.task.loop()

        self.task.stop(teensy)    #TODO properly with threads
        self.task_on_button = False

    def _no_task_window(self, window, start_button=True):
        self.task_on.set(0)
        if start_button:
            txt = "A task has not been initialized.\n" \
                  "Please select a task before starting the session."
        else:
            txt = "A task has not been initialized.\n" \
                  "Please select a task and run a session before trying to save data."
        messagebox.showerror("No Task", txt, parent=window)

    def run_task(self, spec, window, next_row):
        if not self.task_on_button:
            if not debug and ((self.task is None) or not self.task_on):
                self._no_task_window(window)
            else:
                self.task_on_button = True
                if self.gui_task:  # from where?
                    self.task.window = self.task.create_gui(window)
                self.task_thread = threading.Thread(target=self._run_task_on_thread(spec.teensy_spec)).start()
                check_task_progress(self, spec.labels_spec.info_labels, spec.labels_spec.value_labels, window, next_row)
        return 1    #check output

    def stop_task(self):  # TODO END THREAD CORRECTLY!!
        self.task_on_button = False
        if self.gui_task:
            self.task.window.destroy()

    def no_task_window(self, param):
        pass
