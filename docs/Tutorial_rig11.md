# Tutorial: VR games for rapid motor learning via reinforcement learning (Rig 11)

written by Thomas Sainsbury (based on Sebs user guide)
![Front right corner](https://user-images.githubusercontent.com/37653619/186148160-fd4b2056-ed20-4db3-81b0-f93959952af1.png)

# Rig 11 Hardware:
- teensy 3.2
- Windows OS system
- 2 x NVIDIA GPUs - RTX 3080 
- VR rig, see image above 

# Before running experiment:
- Turn on the computer and sign in
- Make sure the teensy is plugged in, if not, plug in, launch arduino software, and upload script. (HOW)?

## First time running a particular mouse?
- If this is the first time running a particular mouse, the mouse will need to be added to the config file for both teensy_experiments gui and Camera control gui. If the mouse has been run on this rig before please ignore this step

The Camera control config can be found here ` "C:\Users\Windows\Documents\Camera_Control\camera_details.json" `

Teensy experiments config can be found here  ` "C:\Users\Windows\Documents\teensyexp\cfg\a_wheels_wbreaks.json" `

- Just open the each of these configs in vscode and add the new mouse name under the "subjects" key. 

# Launching the experimenet software
- launch camera gui .bat file which is a shortcut on the desktop screen.
- Initialize first and second camera: Wheels Under and Wheels Side
- Set exposure - For both cameras this should be set to 0.0002 for rig 11.
   - Amount of time camera shutter stays open
   - Units in seconds
   - 1/(camera frame rate) defines the maximum exposure value; for capturing 100 frame rate video, exposure can be no greater than 1/100 seconds or 0.01
   - The amount of light that reaches the camera sensor can also be adjusted on the camera lens without changing the cameras exposure. To keep this consistent between sessions it is best not to adust this.
   - Use real experimental conditions; i.e., Rig doors shut.
- Plug in monitors from triple USB plug.
  - If "no signal" see troubleshoot
 - Select subject, attempt, frame rate, and output directory
 - Click set up video


### Experiment gui
![Front right corner](https://user-images.githubusercontent.com/9136089/200037565-9befaaee-125c-46ae-90f0-cfac7cbfebc6.png)

- Launch teensytask GUI which is a shortcut on the desktop screen.
- Select configuration
- Hit connect
- Select subject, attempt, and save directory to match camera gui parameters
- Select motor adaptation task
- Edit motor adaptation task parameters
  - Defaults parameters for the different tasks remain usually unchanged, but can be changed in this editor.
  - Save

## ATTENTION: the following steps must be done in order:
- Choose subject
- Attempt; Usually one but if multiple sessions are done on the same mouse and same day, increment
- Choose framerate: keep this value consistent for all vrgames experiments; Affects exposure
- Choose output directory if necessary; directory should be automatically filled in
- Click set up video

### Wheels:
- Both operate off teensy
  - Make sure the teensy is connected via USB and the code has been uploaded on it.
  - Toggles led indicator between orange and green state

### Pump and water valve:
- Syringe must contain exactly 20ml of water before running experiment
- Prime water manually
  - Place paper towel under end of water tube delivery system
  - Launch teensy experiment gui via .bat file
  - Select manual water task
  
 ![Front right corner](https://user-images.githubusercontent.com/9136089/200037808-08e51911-a550-4898-a07e-7d53fe996851.png)
  
  
  - Deliver several pulses of water (~15) until there are no air bubbles within tube, can be set to 1000ms and run through a few ml
  - Refill to 20ml
  - Remove paper towel
- Water spout may need adjustment between mice
  - Should be placed just under the tip of snout, far enough away that the mouse must do a full trajectory lick and well centered.

## Running an experiment
- Once all the steps above are completed

- Collect mouse and place on one wheel:
  - Guide mouse using both hands and turn wheel such  that mouse faces the head-plate holder
  - Gently grab both sides of the headplate using thumb and index
  - Head-fix mice by tightening the screws
  
- Adjust water tube just below tip of snout and far enough away from the mouse
- Close rig doors

- In Camera gui
  - To record select On and frames will be collected automatically
  - **IMPORTANT**: Video should be started slightly before starting the game through the game GUI.
  - At the end of each session, **first stop recording** by clicking off, **then select save video** or delete video
  
- In experiment GUI 
  - click start (**after** having started to record the video)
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


# Types of task:
A number of different tasks are available for training and testing reward based learning. For all of these tasks the prefix denotes number of targets that are used in the baseline condition (MCT = 3 targets, ST = 2 targets, VST = 1 targets) where as the suffix denotes the type of task:

- *_Dist_Train = Training session to get the mouse used to running the target distance. 
  - There are 8 distance training stages in the most recent training protocol. These different distances are achieved by modifing the 
