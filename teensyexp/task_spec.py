import copy
import threading
from datetime import time
from tkinter import messagebox, Label


class TaskSpec(object):

    def __init__(self):

        self.task = None

        self.task_info = None

        # fill via gui
        self.task_dir = None
        self.task_name = None
        self.task_entry = None
        self.task_entry['values'] = None
        self.task_entry = None
        self.task_label = None

        # thread
        self.task_thread = None
        self.task_on = None

        self.task_on_button = None

        self.task_object = None
        self.task_params = None
        self.task_module = None

        self.gui_task = None
        self.unity_task = None

    def edit_task(self):
        if self.task_name.get():
            param_gui = self.create_param_gui()
        else:
            messagebox.showerror("No Task", "No task selected. Please select a task first.", parent=self.window)

    def init_task(self, teensy, window, info_labels, value_labels):
        if not teensy:
            messagebox.showerror("No Rig!",
                                 "The rig has not been initialized.\n"
                                 "Please connect to the rig before starting the task!",
                                 parent=window)
            self.task_on.set(0)

        elif self.task_on_button:
            messagebox.showerror("Task Running!",
                                 "A task is currently running.\n"
                                 "Please stop the current task before preparing another one.",
                                 parent=window)
            self.task_on.set(1)

        else:
            self.task_object = getattr(self.task_module, self.task_name.get())
            self.task_params = copy.deepcopy(self.task_params[self.task_name.get()])
            # self.task = task_object(self.teensy, **task_params)

            parent_class = [c.__name__ for c in self.task.__class__.__mro__]
            self.gui_task = True if 'GuiTask' in parent_class else False
            self.unity_task = True if 'UnityTask' in parent_class else False

            self.task_label['text'] = self.task_name.get()
            self.task_on.set(-1)

        try:
            self.reset_progress_labels()

        finally:
            info_labels = []
            value_labels = []
            self.task_info = self.task.get_info()
            self.check_task_progress()

    def _run_task_on_thread(self):
        self.task.start()
        exec_time = .001
        loop_time = 0
        continue_task = True
        while continue_task and self.task_on_button:
            curr_time = time.time()
            if curr_time > loop_time + exec_time:
                loop_time = curr_time
                continue_task, self.task_info = self.task.loop()

        self.task.stop()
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

    def run_task(self, window):
        if not self.task_on_button:
            if (self.task is None) | (self.task_on.get() == 0):
                self._no_task_window(window)
            else:
                self.task_on_button = True
                if self.gui_task:
                    self.task.window = self.task.create_gui(window)
                self.task_thread = threading.Thread(target=self._run_task_on_thread).start()
                check_task_progress()

    def stop_task(self):    #TODO END THREAD CORRECTLY!!
        self.task_on_button = False
        if self.gui_task:
            self.task.window.destroy()


# Functions, helpers
def check_task_progress(task, info_labels, value_labels, window, next_row, info=None):
    if info is None:
        info = task.task_info

    index = 0
    if len(info_labels) == 0:
        for k, v in info.items():
            info_labels.append(Label(window, text=k + ': '))
            info_labels[-1].grid(row=next_row + index, column=0)
            value_labels.append(Label(window, text=str(v)))
            value_labels[-1].grid(row=next_row + index, column=1)
            index += 1
    else:
        for k, v in info.items():
            value_labels[index]['text'] = str(v)
            index += 1

    # if not initial:
    #     if self.task_on_button:
    #         self.window.after(1, self.check_task_progress)
    #     else:
    #         self.task_on.set(0)
    #         if self.gui_task:
    #             self.task.window.destroy()


def reset_progress_labels(self, info_labels, value_labels):
    index = 0
    while index < len(info_labels):
        info_labels[index].destroy()
        value_labels[index].destroy()
        index += 1

