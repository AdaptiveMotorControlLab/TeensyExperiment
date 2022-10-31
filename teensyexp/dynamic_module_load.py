import importlib
import inspect
import sys
from tkinter import messagebox

from TeensyExperiment.teensyexp.helpers import debug_print


# load tasks from dir, add new modules ??
# @task_dir
# init task_spec.task_params, task_module

def update_tasks(task_spec, window):

    if task_spec.task_dir is not None:

        if task_spec.task_module is not None:
            sys.path.remove(sys.path[0])

        # find path
        # new_path = os.path.normpath(os.path.dirname(task_dir))
        # debug_print("update_tasks_", new_path)
        # if new_path not in sys.path:    #omg
        #    sys.path.insert(0, new_path)

        # get name
        # new_mod = os.path.basename(task_dir)
        # if new_mod in sys.modules:
        #   del sys.modules[new_mod]    #why, old? add new? or via path

        # task_import = importlib.util.find_spec(new_mod) #add in modules?

        try:
            # debug_print("update_tasks_list", task_import)
            name = "mouse_Aug_reg_visual_discrim.py"
            path = "/home/mariiapopova/Downloads/Mouse_track/Mouse_track/teensy_tasks/wheels/mouse_Aug_reg_visual_discrim.py"
            spec = importlib.util.spec_from_file_location(name, path)
            task_spec.task_module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(task_spec.task_module)

            # task_spec.task_module = importlib.util.module_from_spec(task_import)
            # debug_print("update_tasks_list", task_spec.task_module)
            # task_import.loader.exec_module(task_spec.task_module)
            # debug_print("update_tasks_list", "3")
            debug_print("update_tasks_get_task_list", task_spec.task_module)
            task_list = [t for t in dir(task_spec.task_module) if '__' not in t]  # log
            # debug_print("update_tasks_list", "4") #, str(task_list))
        except AttributeError:
            if window is not None:  # wtf
                messagebox.showerror("Failed to load tasks!",
                                     "Failed to load tasks from directory = " + task_dir + ".\n"
                                                                                           "Please select a different directory.",
                                     parent=window)
            task_list = []
    else:
        task_list = []

    task_spec.task_params = {}
    debug_print("update_tasks_task_list", task_list)

    # for t in task_list:
    t = task_list[0]
    debug_print("update_tasks_t", t)
    debug_print("update_tasks_t", task_spec.task_module)
    obj = getattr(task_spec.task_module, t)
    sig = inspect.signature(obj)
    #debug_print("update_tasks_inspect_signature", sig.parameters.values())
    task_spec.task_params[t] = {}

    #for i in range(2, len(sig)):
        #task_spec.task_params[t][sig[0][i]] = sig[3][i - 2]
    task_spec.task_params[t] = sig
    debug_print("update_tasks_i",  task_spec.task_params[t])

    #if task_spec.task_entry is not None:
        #task_spec.task_name.set("")
        #task_spec.task_entry['values'] = tuple(task_spec.task_params.keys())
        #debug_print("update_tasks",   task_spec.task_entry['values'])
    task_spec.task_name = t
    #task_spec.task_entry['values'] = tuple(task_spec.task_params.keys())