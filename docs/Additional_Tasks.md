# Appendix: Additional tasks

Guide written by Sebastien Hausmann

## No visual feedback task
This task has been used for the cFOS experiment, see [Sébastien Hausmann's thesis](https://3.basecamp.com/3651115/buckets/16497827/uploads/8247130788). This task is basically the same as any normal task, minus the feedback from the monitor. The mouse is running on the wheels, but the monitor is turned off. This task is useful to study the mouse's behavior when no visual feedback is available.

To run this experiment, you simply need to run any task on the rig.
Please note that when uploading the session to the GUI, if you are using our datajoint pipeline, the task needs to be registered under `mouse_track_no_visual_feedback`.

## Open loop task
The open loop task was run for the cFOS experiment, see [Sébastien Hausmann's thesis](https://3.basecamp.com/3651115/buckets/16497827/uploads/8247130788).
This task was developed to decoupe the visual feedback from the motor output.
To run this task, a little hacking is needed on the Teensy code. The task is already implemented in the TeensyExperiment GUI. We are basically running different mouse's task at the desired session, while the mouse is running on the wheels.

To edit this task, you will need the teensy_tasks config file: `mouse_track_tunnel_openLoop.py` that can be found on [Github here](https://github.com/AdaptiveMotorControlLab/teensy_tasks/blob/seb_dev/wheels/mouse_track_tunnel_openLoop.py)
To run this task, you need to:

- First you'll need to create a different mouse's session to run as visual input:
    - This file needs to be a `.csv` file with only the hpos and vpos columns.
- Open the Teensy code, `mouse_track_tunnel_openLoop`
- You need to set the input to the replay task:
    - Change Line 132 of the script to e.g., `self.data_file = 'C:/Users/mathis-rig-6/Desktop/teensy_tasks/wheels/Fox_2022-03-19_1_Day5.csv'`
    - An example of such a file can be found [here](https://3.basecamp.com/3651115/buckets/15530120/uploads/8247643598)

```{admonition} Note
:class: tip
To create such a file, simply extract the hpos and vpos columns from a different session's pickle file or from datajoint. Its content will only have 2 columns and look like this:
<div style="display: flex; justify-content: center;">
  <div style="width: 50%;">
    <pre>
0.4,1.0
0.3,1.0
0.4,1.0
0.4,1.0
0.4,1.0
0.4,0.9
    </pre>
  </div>
</div>
```

Once you have your file ready to play a replay session for a mouse:
- Open the TeensyExperiment GUI.
- Choose the `MT_short_tunnel_openLoop` task.
- Edit the task distance (and other parameters if required) to match the replayed session's distance, in our example, `target_dist`=5.
- Submit!
- Run the task.

```{admonition} Note
:class: tip
Note that this specific task will record the wheel movements of the mouse running the task. You will however also have the `hpos` and the `vpos`, `lvel` and `rvel` from the replayed session saved in the database. To find the `rvel`and `lvel` related to the actual mouse running the task (hpos and vpos will be the same as replayed session, obviously), please refer to the `RawDataOpenLoopTask` table in the database. Or directly within the pickle file, if you're not using datajoint: `rvel`:`dat["real_vel"][:, 0, 1]` and `lvel`:`dat["real_vel"][:, 0, 0]`.
```
## Infinite corridor task (WIP👷)
```{admonition} Note
:class: Warning
- This task was developped in an attempt to have a task that would be more natural for the mouse, and potentially more engaging. 
- The task is still in development and is not functional as of today (2024-01-23).
- Note that this version of the game is still in dev in this [Github branch](https://github.com/AdaptiveMotorControlLab/mouse_track/tree/StaticInfinite). It is handled by the `MouseAgent_Infinite.cs`script.
```
```{image} images/tilemanager.gif
:align: center
```
### For development, on Unity
To test the infinite corridor task on Unity, you need to follow these steps:
- Open the Unity project.
- Open mouse_track scene.
- Edit the `infinite_track` variable in the `MouseTrackPlatform.cs` script to 1.
### From TeensyExperiment GUI
To set and test the infinite corridor task, you need to follow these steps:
- Open the TeensyExperiment GUI.
- Choose any task
- Click on the `Edit task` button.
- Change the `infinite_track`variable from 0 to 1.

Current issues:
- The task is not functional as of today (2024-01-23).
- The task works fine when played on the Unity environment, but not on the Teensy.
    - I suspect the issue comes from the agent instantiation, as soon as a new trial starts, the current agent falls through the floor and the task needs to be force stopped.