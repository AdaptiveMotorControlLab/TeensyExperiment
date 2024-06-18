# Tutorial: VR Rigs for rapid motor learning and adaptation

Guide written by Sebastien Hausmann, Thomas Sainsbury, Mackenzie Mathis.
![Front right corner](https://user-images.githubusercontent.com/37653619/186148160-fd4b2056-ed20-4db3-81b0-f93959952af1.png)

## Hardware tested on (not strict requirements):

- Teensy 3.2 board
- GPUs
  - Rig 6 (adaptation): 1x NVIDIA GTX 1080, 1x NVIDIA Quadro P1000
  - Rig 11 (RL): 2x NVIDIA RTX 3080
- Monitors:
  - Ideally 2 main monitors, 1 is fine.
  - 3 Waveshare 3.5 inch HDMI LCD, 480x320, IPS
- Custom designed VR rig (CAD image above), building materials are found [here](https://3.basecamp.com/3651115/buckets/2580323/vaults/2752511864).
- Custom break-out board, design files are [here](https://3.basecamp.com/3651115/buckets/2580323/vaults/2752511864)
#TODO: Seb, please place board-design files and how to order them ^

## Software Required:

- Python3 (versions tested: 3.7+)
- Unity3D (versions tested: 2019.3.2.f1)
- Windows 10 OS
- [Camera_Control software](https://github.com/AdaptiveMotorControlLab/Camera_Control)
- Arduino software (versions tested: 1.8.7)
- teensyduino software add-on for Arduino (https://www.pjrc.com/teensy/teensyduino.html)
- [TeensyExperiment](https://github.com/AdaptiveMotorControlLab/TeensyExperiment)

## Before running experiment:
- Turn on computer and sign in.
- Make sure the teensy is plugged in, and if not:
  - Plug in
  - launch Arduino software
  - Open script `teensy_wheels` in wheels/teensy_wheels/
  - Upload script from Arduino software (CTRL+U or Sketch/Upload)
- launch `CameraGUI.bat` file on Desktop and choose the amount of cameras you are using, should be 2.
- Initialize first and second camera: Wheels Under and Wheels Side
- Set camera exposure
   - Amount of time camera shutter stays open
   - Units in seconds
   - 1/(camera frame rate) defines the maximum exposure value; for capturing 100 frame rate video, exposure can be no greater than 1/100 seconds or 0.01
   - Adjusting Infrared camera in rig can adjust how much light camera is able to pick up without changing exposure. Keep this consistent between tracking sessions for DeepLabCut.
   - Use real experimental conditions; i.e., Rig doors are shut and room lights are on red-mode or off.
```{image} images/GUI/CameraControl_gui_config.png
:width: 400px
:align: Center
```
- Plug in monitors from triple USB plug (multi USB hubs).
  - If the monitors show "no signal"; see troubleshooting
- Launch `teensyexpGUI` on Desktop

`````{admonition} Is this the first time running a particular mouse and you are not seeing it in the dropdown of the GUIs?
:class: tip
The Camera control config can be found at ` "C:\Users\Windows\Documents\Camera_Control\camera_details.json" `

Teensy experiments config can be found at  ` "C:\Users\Windows\Documents\teensyexp\cfg\a_wheels_wbreaks.json" `
For teensy experiments, subjects can also be directly added or removed from the main Gui interface by writing the name of the subject and clicking on `Add Subject` or `Remove Subject` respectively.

Open the file for each of these configs with a text editor and add the new mouse name under the "subjects" key.
`````

`````{admonition} Launching the Camera_Control software:
:class: note
- Launch `camera_gui.bat` file which is a shortcut on the desktop screen.
- Initialize the cameras first and second camera: Wheels Under and Wheels Side
- Set exposure: For both cameras this should be set to 0.0002 for rig 11 (this is heavily dependent on lighting; please check and adjust if needed). Use real experimental conditions; i.e., rig doors are shut.
  - Amount of time camera shutter stays open
  - Units are in seconds
  - 1/(camera frame rate) defines the maximum exposure value; for capturing 100 frame rate video, exposure can be no greater than 1/100 seconds or 0.01
  - The amount of light that reaches the camera sensor can also be adjusted on the camera lens without changing the cameras exposure. To keep this consistent between sessions it is best not to adust this.
 - Select subject, attempt, frame rate, and output directory
 - Don't forget to Click `Set Up Video`
`````
### Launching the `Experiment GUI`:

<img src="https://user-images.githubusercontent.com/9136089/200037565-9befaaee-125c-46ae-90f0-cfac7cbfebc6.png"  width="300">

#### ATTENTION: the following steps must be done in order:
This part assumes you have already set up the Teensy-Rig config file located in Documents/teensyexp/cfg/meso_wheels_wbreaks.json or a similar file.
- Launch `teensytask` GUI which is a shortcut on the desktop screen.
- Select configuration
```{image} images/GUI/Teensy_gui_config.png
:width: 400px
:align: Center
```
- **Hit connect**
```{image} images/GUI/Teensy_gui_connect.png
:width: 400px
:align: Center
```
- Select subject, attempt, and the save directory to match the camera gui parameters (i.e., subject and attempt)
- Select the motor adaptation task
- Edit motor adaptation task parameters, if needed
  - Defaults parameters for the different tasks remain usually unchanged, but can be changed in this editor (See [Tutorial visuomotor adaptation tasks](Tutorial_visuomotor_adaptation_tasks.html#baseline-task) for task specific details and adjustments)
  - Press `Submit` to save changes

#### Set up the Wheels and try them out:
- Add one each on each side and plug the encoder shaft holder onto the encoder shaft.
  - Tighten the screw on the encoder shaft holder with the screwdriver, horizontally from bellow the wheel, to secure it in place.
  - Make sure both wheels are aligned by placing your finger on the mid point - closest point between each wheel - and spinning the wheel. Both wheels should feel aligned at all time. You can use a light level to make sure they are aligned, but finger sensitivity is usually enough/better.
  - **VERY IMPORTANT FRICTION POINTS TO DOUBLE CHECK, duck down and listen carefully for any friction noise in the rig**
    - Make sure the wheels shaft holder screws are not touching the wheel platform**. They should be slightly elevated to avoid any friction.
    - Make sure the top surface of the wheels are not touching the monitor holders when spinning them.
    - Last but not least, make sure the wheels are not touching the bottom of the headplate holder when spinning them.
- Both wheel encoders are constantly read by the teensy and this information is sent to the PC.
- Make sure the teensy is connected via USB and the code has been uploaded on it.
  - If not, upload the code from the Arduino software (Launch Arduino software, open script `teensy_wheels` in wheels/teensy_wheels/, and upload script from Arduino software (CTRL+U or Sketch/Upload))
- To make sure the wheel encoders and setup is fully operational, run a trial of one of the task (e.g., `mouse_track_baseline`) experiment without using a mouse for several seconds, if it crashes or does not run, check the teensy connection and the code uploaded on it.

#### Pump and water valve:
```{warning}
First day of water valve use:
- Make sure the water valve is calibrated.
- To do so, use an pipe and measure at least 3 water drop for each ms of pump time, using the ManualWater task.
- Report the values and plot a regression line to check the linearity of the valve (See Pump calibration).
```
![PumpCalibration](images/PumpCalib.png)

- Syringe must contain exactly 20ml of water before running experiment
- Prime water manually
  - Place paper towel under end of water tube delivery system
  - Using `teensy experiment` gui via `.bat`, select `manual water task`

   ![MainGUI](https://user-images.githubusercontent.com/9136089/200037808-08e51911-a550-4898-a07e-7d53fe996851.png)
   ![ManualWaterGUI](https://user-images.githubusercontent.com/37653619/201334778-69af5317-533b-4e82-b28c-c8ce19580d51.png)
  - ONLY FOR FLUSHING: Plug plunge into syringe and press `pump` button
  - Set pump time in ms in the GUI to 1000ms
  - Deliver several (3-4) pulses of water until there are no air bubbles within tube
  - Remove plunge from syringe
  - Set pump time to 100ms and press `pump` button 1-2 times.
  - Refill to 20ml
  - Remove paper towel
- Water spout may need adjustment between mice
  - Should be placed just under the tip of snout, far enough away that the mouse must do a full trajectory lick and well centered.

## Running an Experiment:
- **Once and only once all the steps above are completed**
   - Prepare the right task in the TeensyExperiment GUI, as described above. Assuming you have tested it and the game didn't crash, press Ready.
   - I highly recommend preparing 2 screwdrivers with a screw pre-attached to each of them for the headfixing, one for each side of the headplate.
   - Only then, collect mouse and place on one wheel:
    - Guide mouse using both hands and turn wheel such that mouse faces the head-plate holder.
    - Gently hold both sides of the headplate and guide the mouse to the headplate holder.
   - Head-fix mice, See below for tips.

`````{admonition} Tip to make head-fixing easy
:class: tip
- Prepare 2 screwdrivers with a screw pre-attached to each of them for the headfixing, one for each side of the headplate.
- Hold down the left side of the headplate tightly on the screw-holder, using your index and thumb.
- Screw the right side of the headplate first
- Then screw down the left side
`````

- Adjust water tube (centered) just below tip of mouth and far enough away from the mouse to ilicit a full lick
- Close rig doors

- In the `Camera GUI`:
  - Click on `Set Up Video` (equivalent to `ready` in the TeensyExperiment GUI). You should see the name of your mouse appear along with the date of today and the attempt number in the format `nnnnnnn_yyyy_mm_dd_aa`.
```{image} images/GUI/CameraControl_gui_SetUpVideo.png
:width: 300px
:align: Center
```
  - To record press `On` and frames will be collected automatically. *Notice that the `On` button will turn green and the `Off` button will turn from red to clickable.*
```{image} images/GUI/CameraControl_gui_RecordVideo.png
:width: 300px
:align: Center
```
  - To stop the recording press `Off`. *Notice, the `Off` button will turn red and the `On` button will turn from green to clickable.*
  - To save the video, press `Save Video`, you should get a confirmation when the saving has been done that should look like this if successful:

```{image} images/GUI/CameraControl_gui_Saveconfirmation.png
:width: 300px
:align: Center
```
```{warning} 
**VERY IMPORTANT**
- Video should be started slightly before starting the game through the game GUI.
- At the end of each session, **first stop recording** by clicking off, **then select save video** or delete video if you need to restart by mistake.
- Don't forget to **Save Video**, before closing the GUI or launching setting up a new video.
- When the video recording starts, the `On` button will turn green.
```

`````{admonition} Failed your first saving attempt before the session started and want to save a new video?
:class: tip
- In case you recorded a video by accident or to try and you don't want to save it, you can delete it by clicking on the `Delete Video` button instead of the `Save Video` button, after stopping the recording.
- Make sure to press `Set Up Video` again before starting a new recording.
`````
### Troubleshoot and common Issues:
**Teensy issues**:
- If the "connect" step fails or if the game doesn't launch:
  - Check the terminal output, it should be written something about "LeftWheel or RightWheel" not existing, this means that the teensy is not connected and needs to be re-uploaded.
  - One way to solve it could be to re-upload the teensy arduino script.
    - To do so, close all teensy related software.
    - launch Arduino software, open script `teensy_wheels` in wheels/teensy_wheels/ or whichever config file you uploaded in the first place.
    - Make sure that the teensy 3.2/3.1 or 4.0 (or whichever you are using) is connected under `Tools/Port`. 
    - Make sure the corrected Board is selected under `Tools/Boards`.
    - Upload script from Arduino software (CTRL+U or Sketch/Upload)
    - Then launch the teensy gui and try to `connect` again and run a task without a mouse to check if the wheels are being read / the water pump is working.
  - could be due to the port number that has changed. Change this in the config file, make sure it's the same COM port than on arduino.

**Monitor issues**:
- Monitors have to be placed in a specific order to match the UNITY 3D camera configuration displaying images on the monitors.
  - If the game is not displayed in the correct monitors, there are 2 solutions:
    - Quick (and dirty solution, which I don't recommend, and haven't tested) Change the monitor layout physically to match the software configuration.
    - You need to re-build the game in Unity3D and change the camera configuration to match the monitor layout.
      - Each camera in Unity3D is linked to a monitor, on the camera game object, you can specify which `Display`it should send the image to.
      - As a rule of thumb: 
        - If you have 1 principal monitor and the 3 mini monitors, the `target Display` order in Unity3D should be: RightCamera: 2, CenterCamera: 3, LeftCamera: 4
        - If you have 2 principal monitor and the 3 mini monitors, the `target Display` order in Unity3D should be: RightCamera: 3, CenterCamera: 4, LeftCamera: 5
      - Note: If you were to have to change this, you'll have to make sure the `target Display` in all Unity3D cameraS are correctly set (noiseCam and others etc).

![TargetDisplay](images/TargetDisplay.png)
  - If monitors show **No Signal**, your GPU might have crashed.
    - Launch drivers in search bar
    - Check if GPU is disconnected, right click, uninstall completely, don't worry this won't delete the drivers, it will get reinstalled automatically after the next steps.
    - Scan for new hardware
    - Wait, Windows will automatically reinstall it once it is detected again, can take 15min or more.
- If the wheels are not spinning correctly, or you hear some friction noise:
  - Check the wheels are aligned and not touching any part of the rig, namely:
    - Make sure the wheels shaft holder screws are not touching the wheel platform.
    - Make sure the top surface of the wheels are not touching the monitor holders when spinning them.
    - Make sure the wheels are not touching the bottom of the headplate holder when spinning them.

