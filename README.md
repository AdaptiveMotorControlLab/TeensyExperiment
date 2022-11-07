### TeensyExperiment: Control of behavioral tasks via python and Teensy/Arduino

This is a python package for the control of behavioral tasks for psychology and neuroscience experiments. Behavioral tasks are written in python, with input/output controlled via serial communication with a Teensy or Arduino microcontroller.

This package contains:
- A tkinter GUI to control task execution and data acquisition
- Base task classes to build new tasks, with documentation on how to [write new tasks](teensyexp/tasks)
- A template arduino sketch, with documentation on how to [write new arduino sketches](example_teensy) to control input/output

#### For instructions for using TeensyExperiment, please see [here](teensyexp).


### Installation

We recommend using a conda environment. If you haven't done so already, please install [anaconda](https://docs.anaconda.com/anaconda/install/). Next, run the following lines in a console:

1. Create a new conda environment. In this example, we'll name it `teensyexp`:<br/>
`conda create -n teensyexp python=3.7`

2. Activate the environment:<br/>
`conda activate teensyexp` or `source activate teensyexp`

3. Install the teensy_experiment package:<br/>
`pip install git+https://github.com/gkane26/teensy_experiment.git`

This will install the package `teensyexp` with its dependencies (numpy, pyserial, [Unity's mlagents-envs](https://github.com/Unity-Technologies/ml-agents), opencv), and a script `teensy_experiment` to start TeensyExperiment directly from the console.

### Run

From a console, activate your conda environment (named `teensyexp` in the example above), then run the line `teensy_experiment`:
```
conda activate teensyexp
teensy_experiment
```
### Codebase's structure at a glance

Here is the map of the TeensyExperiment code to facilitate the navigation around the files and code overview.
![Visualization of the codebase](./diagram.svg)

