# Tutorial: VR Rigs for entering sessions on GUI

Guide written by Sebastien Hausmann

## Introduction
In this guide, we will explain how to enter newly acquired sessions from the rig, to datajoint, through a GUI. This guide is intended for users who are already familiar with the rig and the tasks. If you are not familiar with the rig, please refer to the [rig setup guide](Tutorial_rig_setup) and the [task setup guide](Tutorial_rapid_motor_learning_and_adaptation_tasks).
Moreover, this is directly related to our use of DataJoint for data storage and management. If you are not familiar with DataJoint, please refer to the [DataJoint documentation](https://docs.datajoint.io/).

`````{admonition} Note
:class: tip
We will describe here only the main steps, to stay consice. More can parameters and variables can be adjusted in the GUI, such as the score sheet information for the mouse's state. We will describe this later on.
`````

## Entering sessions on the GUI
This part assumes the GUI was already set up on your machine. If not, refer to the [Pipeline repo containing the transfer GUI](https://github.com/AdaptiveMotorControlLab/auxPipelines-DataJoint_Mathis).
### 1. Launch the GUI
- Open the GUI:
    - On Rig: On our rigs, on the desktop, double-click on the `GUI.bat` (can have different names. Rig6: `new_GUI.bat.Shortcut`)
    - Through terminal: on Rig6: 
        - cd in `C:\Users\mathis-rig-6\Desktop\Seb\Projects\auxPipelines-DataJoint_Mathis\gui_transfer`
        - run `conda activate newdjdlcgui`
        - run `python main.py`
- The GUI will open in a new window.

### 2. Choose the subject
- Select the subject from the dropdown menu, OR (advised), directly choose the `.pickle` file from the `Add Teensy file` button. This will ensure autocompletion of the subject's information and is less prone to errors.

### 3. Choose the task (CRITICAL)
- Select the task from the dropdown menu. This is CRITICAL as the task will define the structure of the data and the way it is stored in the database.
- In general, the task should be `mouse_track_training`for all training days.
    - Once mice reach target distance 7 for 1-3 consecutive days with stable performances (Reward rate above 80% and no strong bias towards one side of the track - within -2 and +2 xmean at target), the task should be changed to `mouse_track_baseline` for the baseline phase.
- If the session was another task from [Tutorial visuomotor adaptation tasks](Tutorial_visuomotor_adaptation_tasks.html#example_tasks), then choose the corresponding task, e.g., implicit task: `mouse_track_task1_vel_bias`, explicit task: `mouse_track_task2_startrot`, length shift task: `mouse_track_task3_len`.

### 4. Choose the experimenter name (CRITICAL)
- Make sure you enter your experimenter_name, this will ensure you receive the session summary email.

### 5. Enter the mouse delta weight loss (CRITICAL)
- This information is obtained from the excel sheet where you report your daily weight loss.
- Make sure to enter the number with "." for decimals. For instance: a 5.5% weight loss will be written: 5.5

### 6. Enter the session notes (CRITICAL)
- Here you can enter any information you think is relevant for the session. This can be a summary of the mouse's performance, any issues that occured during the session, or any other information you think is relevant.

`````{admonition} Make best use of the session notes
:class: tip
- Here for each session, we start the session notes by "Training_tY, ..." where Y is the target distance. This will help you keep track of the mouse's progress and make it **much** easier to read the session notes in the database. Please make sure to keep this format.
- If the mouse is at baseline sessions, simply start your notes by "Baseline, ..."
- If the mouse is running any adaptation task, start your notes for instance by "Adaptation_implicit_opto, ..."
- Finally if something went wrong during the session, write it in capital letters. For instance if you didn't record/save or start the video before the task started and only noticed at the end: "NO VIDEO RECORDED". This can really help to debug later on.
`````
### 7. Add Optogenetic details (if applicable, but also CRITICAL)
If you ran an optogenetic session (please refer to the [Tutorial visuomotor adaptation tasks](Tutorial_visuomotor_adaptation_tasks.html#run-a-session-with-optogenetics) for more information), you will need to enter the optogenetic details. This is CRITICAL to not forget or not mis-enter.

Here's how the GUI looks like when you didn't run optogenetics and you need to set it to none:
```{image} images/GUI/GUI_optoNone.png
:width: 800px
:align: center
```
#### If you ran an **implicit adaptation session** or a **length adaptation session**, with **transparent skulls**:
- Set the parameters to:
    - Optogenetics: `vr_length_10s_V1`
    - Optogenetics Variant: `ChR2`
    - Optogenetics Timing: `dist_1_or_10s`
    - Optogenetics Region: `V1 - bilaterally applied over V1`
- In the session note, please specify the mW, the frequency and the pulse duration used for the session; should always be 10-12mW, 50Hz, 5ms.
```{image} images/GUI/GUI_optoTransparent.png
:width: 800px
:align: center
```
#### If you ran an **implicit adaptation session** or a **length adaptation session**, with **fiber implant**:
- Set the parameters to:
    - Optogenetics: `vr_FImpl_v1_6mW`
    - Optogenetics Variant: `ChR2`
    - Optogenetics Timing: `dist_1_or_10s`
    - Optogenetics Region: `V1 - fiber implanted in V1`
```{image} images/GUI/GUI_optoFibers.png
:width: 800px
:align: center
```
- In the session note, please specify the mW, the frequency and the pulse duration used for the session; should always be 6mW, 50Hz, 5ms.

### 8. Add session files (CRITICAL)
```{image} images/GUI/GUI_main.png
:width: 800px
:align: center
```
- Click on the `Add Teensy file` button if you haven't added the file directly before starting to enter the above information. NOTE: There should always just be one file per session/attempt.
    - Choose the file of the day, this will automatically fill the `mouse_name`,  and all related information for this current day.
- Click on `Add Timestamp(s) file`to add the video timestamp files. These are recorded from CameraControl GUI and are necessary to synchronize the video with the data. NOTE: There should always be 2 files per session/attempt.
```{image} images/GUI/GUI_TSfiles.png
:width: 600px
:align: center
```
- Click on `Add Video(s) file`to add the video file. This is the video recorded from CameraControl GUI and is necessary to for DLC analysis. NOTE: There should always be 2 files per session/attempt.

### 9. Submit the session
- Once all information is entered, click on the `Submit` button at the bottom and wait for the confirmation pop-up window. This will send the information to the server and save the files in the correct folder structure. Check the terminal in case of errors.

### 10. Run DLC Analaysis of videos (Perform this step at the end of your training day, after entering ALL sessions)
- Videos are analysed on the rig machine. Their output `.h5` files are saved in the same folder as the video files and sent over to the server.
- Analyse all your videos: Click on the `Run DLC` button in the GUI.
```{image} images/GUI/GUI_runDLC.png
:width: 400px
:align: center
```
- Click on `Select individual videos to analyze` and choose, at once, all video files you want to analyse (all videos of the day), both `wheelsUnder`and `wheelsSide`videos.
- Add `DLC Config [Side] file` and `DLC Config [Under] file` by clicking on the respective buttons and choosing their respective `config.yaml`file. These are the config files used for the analysis.
- Click on `Run` and wait for the confirmation pop-up window. 

`````{admonition} Check the terminal for errors before leaving the rig
:class: warning
- As of 2024-04-29, the DLC analysis GUI is relying on a proc file in the video folder. Make sure this file is deleted before running the analysis. If not, the analysis will not run and you will have to delete the proc file and run the analysis again.
`````


## Trouble shooting
```{admonition} If you mis-entered a session and you realize it after submitting
:class: tip
- Simply re-enter the session with the correct information. The GUI will automatically update the session by overwritting the created .npy file. This only works if you do it the same day.
```

```{admonition} DLC analysis failed - Proc file error
:class: tip
- As of 2024-04-29, the DLC analysis GUI is relying on a proc file in the video folder. Make sure this file is deleted before running the analysis. If not, the analysis will not run and you will have to delete the proc file and run the analysis again.
```
    
```{admonition} You couldn't enter the session on the GUI properly or you noticed a mistake after leaving the rig
:class: tip
- Open a git issue on the [repository](https://github.com/AdaptiveMotorControlLab/auxPipelines-DataJoint_Mathis) and describe the issue. We will help you to solve it.
- Inform Mariia Popova and Sébastien Hausmann about the issue.
```