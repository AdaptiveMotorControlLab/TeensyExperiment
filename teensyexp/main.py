from Mouse_track.TeensyExperiment.teensyexp import TeensyExperimentGUI
from Mouse_track.TeensyExperiment.teensyexp.helpers import check_paths


def main():
    check_paths()
    exp = TeensyExperimentGUI() #TODO check return
    exp.run_experiment()
