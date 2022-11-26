# Overview: VR games for rapid motor learning and adaptation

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
- launch `CameraGUI.bat` file on Desktop
- Initialize first and second camera: Wheels Under and Wheels Side
- Set camera exposure
   - Amount of time camera shutter stays open
   - Units in seconds
   - 1/(camera frame rate) defines the maximum exposure value; for capturing 100 frame rate video, exposure can be no greater than 1/100 seconds or 0.01
   - Adjusting Infrared camera in rig can adjust how much light camera is able to pick up without changing exposure. Keep this consistent between tracking sessions for DeepLabCut.
   - Use real experimental conditions; i.e., Rig doors are shut and room lights are on red-mode or off.
- Plug in monitors from triple USB plug (multi USB hubs).
  - If the monitors show "no signal"; see troubleshooting
- Launch `teensyexpGUI` on Desktop

`````{admonition} Is this the first time running a particular mouse and you are not seeing it in the dropdown of the GUIs?
:class: tip
The Camera control config can be found at ` "C:\Users\Windows\Documents\Camera_Control\camera_details.json" `

Teensy experiments config can be found at  ` "C:\Users\Windows\Documents\teensyexp\cfg\a_wheels_wbreaks.json" `

Open the each of these configs with a text editor and add the new mouse name under the "subjects" key.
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
 - Click `set up video`
`````
### Launching the `Experiment GUI`:

<img src="https://user-images.githubusercontent.com/9136089/200037565-9befaaee-125c-46ae-90f0-cfac7cbfebc6.png"  width="300">

#### ATTENTION: the following steps must be done in order:
- Launch `teensytask` GUI which is a shortcut on the desktop screen.
- Select configuration
- Hit connect
- Select subject, attempt, and save directory to match the camera gui parameters
- Select the motor adaptation task
- Edit motor adaptation task parameters, if needed
  - Defaults parameters for the different tasks remain usually unchanged, but can be changed in this editor (See ... for task specific details and adjustments)
  - Save

### Wheels:
- Both wheel encoders are constantly read by the teensy and this information is sent to the PC.
- Make sure the teensy is connected via USB and the code has been uploaded on it.
- To make sure the wheel encoders and setup is fully operational, run a trial experiment without using a mouse for several seconds.

### Pump and water valve:
- Syringe must contain exactly 20ml of water before running experiment
- Prime water manually
  - Place paper towel under end of water tube delivery system
  - Using `teensy experiment` gui via `.bat`, select `manual water task`

   ![MainGUI](https://user-images.githubusercontent.com/9136089/200037808-08e51911-a550-4898-a07e-7d53fe996851.png)
   ![ManualWaterGUI](https://user-images.githubusercontent.com/37653619/201334778-69af5317-533b-4e82-b28c-c8ce19580d51.png)

  - Set pump time in ms in the GUI to 1000ms
  - Deliver several pulses of water until there are no air bubbles within tube
  - Refill to 20ml
  - Remove paper towel
- Water spout may need adjustment between mice
  - Should be placed just under the tip of snout, far enough away that the mouse must do a full trajectory lick and well centered.

## Running an Experiment:
- Once all the steps above are completed

   - Collect mouse and place on one wheel:
    - Guide mouse using both hands and turn wheel such that mouse faces the head-plate holder
    - Gently hold both sides of the headplate and guide the mouse to the headplate holder
   - Head-fix mice by tightening the screws on both sides

`````{admonition} Tip to make head-fixing easy
:class: tip
- Hold down the left side of the headplate tightly on the screw-holder, using your index and thumb.
- Screw the right side of the headplate first
- Then screw down the left side
`````

- Adjust water tube (centered) just below tip of mouth and far enough away from the mouse to ilicit a full lick
- Close rig doors

- In the `Camera GUI`:
  - To record press `On` and frames will be collected automatically.
  - To stop the recording press `Off`
```{warning}
IMPORTANT:
- Video should be started slightly before starting the game through the game GUI.
- At the end of each session, **first stop recording** by clicking off, **then select save video** or delete video
- Don't forget to **Save Video**, before closing the GUI or launching setting up a new video.
```

- In the `TeensyExperiment GUI`:
  - click `start` (**after** having started to record the video)
  - At the end of a session, click `stop` then `save` task data.

### Troubleshoot and Issues:
- If the "connect" step fails:
  - often due to the teensy not recognizing the wheels being connected. One way to solve it could be to re-upload the teensy arduino script.
  - could be due to the port number that has changed. Change this in the config file, make sure it's the same COM port than on arduino.
- Monitor issues:
  - Monitors have to be placed in a specific order to match the UNITY 3D camera configuration displaying images on the monitors.
  - If monitors show **No Signal**, your GPU might have crashed.
    - Launch drivers in search bar
    - Check if GPU is disconnected, right click, uninstall completely
    - Scan for new hardware
    - Wait, Windows will automatically reinstall it once it is detected again, can take 15min or more.
