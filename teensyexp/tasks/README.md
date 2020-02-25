## Writing Tasks

Please see [here](example_tasks) for example tasks.

#### Getting Started

All tasks used by a configuration should be written as a python module in a directory of your choice. When a task directory is selected in the TeensyExperiment GUI, the GUI will load the module, adding all tasks that are imported by the module to the GUI's task list. Accordingly, your task directory must contain an `__init__.py` file that imports any tasks from the directory that you would like to use. For example, if your task object, `MyTask` is defined in the file `my_task.py`, your `__init__.py` file should contain: `from .my_task import MyTask`.

#### Communicating with microcontrollers

As soon as a serial connection is established with the microcontroller, a `teensy` object is initialized. This object will read incoming data continuously on a background thread, and write commands to the microcontroller via a simple syntax. You will need the two following methods:

- `teensy.read(self, index=-1, input=None)`
    - Returns the data sample at position `index`. If input=None, returns a dictionary with inputs as keys; if input is specified, it will return the value of input at the specified index. Examples:
        - `teensy.read()`: returns a dictionary with the latest sample
        - `teensy.read(-2)`: returns a dictionary of the second to last sample
        - `teensy.read(-2, 'lick')`: returns the value of the input 'lick' at the second to last sample
        
- `teensy.write(self, output, params=[])`
    - Writes a command to the teensy as a string of bytes. The first byte written is the command corresponding to the specified output (as setup in the teensy configuration), followed by each value in params (converted from 16-bit integer to 2 bytes). Examples:
        - `teensy.write('water', [100])`: turns on water for 100, will write (from python syntax): `b'W'+struct.pack('h', 100)`

#### Writing Tasks in Python

Three base task classes are provided: `Task`, `GuiTask`, and `UnityTask`. All tasks should use one of these base classes as a parent class.
- `Task` should be used for most tasks. It is encouraged, but not required, to write tasks in the form of a finite state machine &ndash; to define a list of states, and actions taken by the animal will cause transitions between states. This object defines five methods that are required of any task:

    - `__init__` is called when the object is initialized. This occurs when you click `Ready` in the TeensyExperiment GUI
        - The first two arguments must be `self` and `teensy`
        - Additional arguments that you would like to edit session-to-session should be included after `teensy` (these additional parameters can be edited in the GUI)
        - NOTE :: Additional parameters must have default values of the correct data type (e.g. if the default value is zero, but the parameter should be a float, use `my_param=0.0` instead of `my_param=0`).

               
    - `start` is called when you click `Start` in the TeensyExperiment GUI
        - Sends a `start` command to the microcontroller: `self.teensy.write('start')`
        
    - `loop` holds the task logic. After the call to the `start` function, the `loop` function will be called continuously.
        - Each call to `loop` should return 2 values:
            - A boolean indicating whether to continue running (`True`) or end the task (`False`)
            - A dictionary of task information that will be printed in the GUI in the format key: value (the task information dictionary should not contain lists or arrays).
            
    - `stop` is called at the end of the task.
        - Called automatically if the `loop` function returns `False`
        - Called manually by clicking the `Stop` button in the TeensyExperimentGUI
        - Sends `stop` command to the microcontroller: `self.teensy.write('stop')`
        
    - `get_data` is called when you click `Save Data` in the GUI.
        - Returns a dictionary with any variables you would like to save from the task
        - Note :: data will be saved through the GUI; this function should only return the dictionary of data to be saved        

    - For new tasks, it is required to write task specific `__init__`, `loop`, and `get_data` methods. A few notes:
        - Your `__init__` function must call `super().__init__(self, teensy)`. Also, it is encouraged to define a list of states and an initial state: `self.states = ["state1", "state2"]; self.state = self.states[0]`
        - The base task class also provides a few additional convenience functions:
            - `move_to_state(self, new_state)` will set `self.state` to the new state and keep a log of all state entries and time of entry in the variables `self.state_session` and `self.state_entry`, respectively

- `GuiTask` should be used for any task that requires a task-specific user interface, e.g., to deliver water manually. `GuiTask` inherits `Task` and requires one additional method: `create_gui`
    - `create_gui(self, parent)` returns a tkinter window that provides the user with an interface to control the task during execution
    - The tkinter window must defined as `TopLevel(parent)`, rather than `Tk()`. This allows the task's GUI to update along with the TeensyExperiment GUI.

- `UnityTask` should be used to for video-game based tasks for which the game is designed using the [Unity ML-Agents Platform](https://github.com/Unity-Technologies/ml-agents)
    - `__init__` must take at least three arguments: `self`, `teensy`, and `env`, the path to the Unity game executable.
    - the base `UnityTask` object takes additional arguments:
        - `agent-group`: an integer indicating the group of the agent to be controlled, should almost always be left as the default (0)
        - `monitor`: the monitor on which to display the game
        - `fullscreen`: should the monitor be displayed in fullscreen mode (1) or as a window (0)
        - `write_video`: should a video of visual observations be written. Caution: if possible, games should not include visual observations, as this really slows down the speed of the game.
        - `fps`: the frame rate at which to write the video of visual observations
        - `epoch_trials`: is the game trial based (1) or time based (0)
        - `epochs`: how many trials (or how long) before parameter should be changed. The task will end at the end of the last epoch
 
