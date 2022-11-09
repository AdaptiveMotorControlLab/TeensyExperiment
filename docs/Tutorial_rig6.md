# Tutorial: VR gamesfor studying motor adaptation (Rig 6)

written by Sébastien Hausmann
![Front right corner](https://user-images.githubusercontent.com/37653619/186148160-fd4b2056-ed20-4db3-81b0-f93959952af1.png)

## Hardware Required: 

- Custom designed VR rig (CAD image above), building materials are found [here](https://3.basecamp.com/3651115/buckets/2580323/vaults/2752511864).
- Teensy 3.2 board
- Custom break-out board, design files are [here](https://3.basecamp.com/3651115/buckets/2580323/vaults/2752511864)
#TODO: Seb, please place board-design files and how to order them ^

## Software Required:

- Python3 (versions tested: 3.7 and higher)
- Unity3D (versions tested: 2019.3.2.f1)
- Windows 10 OS
- [Camera_Control software](https://github.com/AdaptiveMotorControlLab/Camera_Control)
- Arduino software (versions tested: 1.8.7)
- teensyduino software add-on for Arduino (https://www.pjrc.com/teensy/teensyduino.html)
- [TeensyExperiment](https://github.com/AdaptiveMotorControlLab/TeensyExperiment)

## Before running experiment:
- Turn on computer and sign in.
- Make sure the teensy is plugged in. if not:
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
  - If "no signal" see troubleshooting
- Launch `teensyexpGUI` on Desktop

## ATTENTION: the following steps must be done in the correct order:
- Choose a subject (mouse name)
- Attempt: Usually one but if multiple sessions are done on the same mouse and same day, increment
- Choose framerate: keep this value consistent for all vrgames experiments; Affects exposure
- Choose output directory if necessary; directory should be automatically filled in
- Click "set up video"

### Wheels:
- Both operate off teensy
  - Make sure the teensy is connected via USB and the code has been uploaded on it.
  - Toggles led indicator between orange and green state
- To make sure the wheel encoders and setup is fully operational, run a trial experiment without using a mouse for several seconds.

### Pump and water valve:
- Syringe must contain exactly 20ml of water before running experiment
- Prime water manually
  - Place paper towel under end of water tube delivery system
  - Launch teensy experiment gui via .bat file
  - Select manual water task
  - Deliver several pulses of water (~15) until there are no air bubbles within tube, can be set to 1000ms and run through a few ml
  - Refill to 20ml
  - Remove paper towel
- Water spout may need adjustment between mice
  - Should be placed just under the tip of snout and well centered.

## Running an experiment
- Follow all maintenance steps described above (teensy testing, water valve, etc) completed before running experiment
- These steps are performed on a mouse already acclimated to the wheels
- Camera_Control Gui:
  - Make sure cameras are initialized and exposure is set to reasonable level (as described above)
  - Select subject, attempt, frame rate, and output directory
  - Click set up video
- Collect mouse and place on one wheel:
  - Guide mouse using both hands and turn wheel such  that mouse faces the head-plate holder
  - Gently grab both sides of the headplate using thumb and index
  - Head-fix mice
- Adjust water tube just below tip of snout far enough away from mouse
- Close rig doors
- Camera gui
  - When ready to record, in Camera_Control select On and frames will be collected automatically
  - **IMPORTANT**: Video should be started slightly before starting the game through the game GUI.
  - At the end of each session, **first stop recording** by clicking off, **then select save video** or delete video

### Experiment gui
- Select configuration
- Hit connect
- Select subject, attempt, and save directory to match camera gui parameters
- Select motor adaptation task
- Edit motor adaptation task parameters
  - Defaults parameters for the different tasks remain usually unchanged, but can be changed in this editor.
  - Save
- Click start (**after** having started to record the video)
- At the end of a session, click stop then save task data.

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
