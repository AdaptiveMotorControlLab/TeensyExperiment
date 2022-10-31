import sys
sys.path.append("/home/mariiapopova/Downloads/Mouse_track/Mouse_track")
from TeensyExperiment.teensyexp import TeensyExperimentGUI

__name__ == '__main__'
#check_paths()  #ADD GUI
exp = TeensyExperimentGUI()  # TODO check return
#exp.load_task_modules() #dynamically load module!!!
exp.run_experiment() #tasks hierarshy

