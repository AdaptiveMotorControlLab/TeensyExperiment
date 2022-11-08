# Tutorial: SplitBelt Treadmill (Rig10)

written by Michael Beauzile, see: https://3.basecamp.com/3651115/buckets/2580323/documents/2801447665
![Front right corner](https://user-images.githubusercontent.com/28102185/186139960-fb51a4fd-c824-4882-9eca-0d7f74c30fde.png)

## Before running experiment:
- Turn on computer and sign in
- Plug in motors, teensy and fan
- launch `camera gui .bat `file
- Initialize first and currently only camera: Wheels Under
   - Inclusion of a mirror in set up allows for both side view and bottom view
- Set camera exposure
   - Amount of time camera shutter stays open
   - Units in seconds
   - 1/(camera frame rate) defines the maximum exposure value; for capturing 100 frame rate video, exposure can be no greater than 1/100 seconds or 0.01
   - Adjusting Infrared camera in rig can adjust how much light camera is able to pick up without changing exposure. Keep this consistent between tracking sessions for DeepLabCut.
   - Use real experimental conditions i.e., Rig doors are shut.

## ATTENTION: the following steps must be done in order:
- Choose subject
- Attempt; Usually one but if multiple sessions are done on the same mouse and same day, increment
- Choose framerate: keep this value consistent for all splitbelt experiments; Affects exposure
- Choose output directory if necessary; directory should be automatically filled in
- Click set up video

### Motors:
- Both have led indicators
  - Orange: Powered and not operational
  - Green: Powered, operational, and ready to run experiments
- Both operate off teensy and a kill switch
  - Kill switch immediately kills power to the motors
  - Toggles led indicator between orange and green state
- To make sure the splitbelt is fully operational, run a trial experiment without using a mouse for several seconds.

### Pump and water valve:
- Syringe must contain at least 10-15ml of water before running experiment
- Prime water manually
  - Insert syringe plunger into syringe
  - Place paper towel under end of water tube delivery system
  - Launch teensy experiment gui via .bat file
  - Select water delivery task
  - Deliver several pulses of water (~15) until there are no air bubbles within tube
  - Remove syringe plunger
  - Remove paper towel
  - Currently all water is delivered manually
- Water spout may need adjustment between mice
  - Should be placed just under the tip of snout

# Running an experiment
- Follows all maintenance steps completed before running experiment
- These steps are preformed on a mouse already acclimated to split-belt experiment
- Collect mouse and place on treadmill:
  - I usually allow them to explore for several seconds to get familiar with the new environment
- Head-fix mice
- Adjust water tube just below tip of snout
- Close rig doors
- Camera gui
 - Make sure cameras are initialized and exposure is set to reasonable level (as described above)
 - Select subject, attempt, frame rate, and output directory
 - Click set up video
  - When ready to record select On and frames will be collected automatically
  - At the end of each session, first stop recording by clicking off, then select save video or delete video

## Experiment gui
- Select configuration and rig number
- Hit connect
- Select subject, attempt, and save directory to match camera gui parameters
- Select splitbelt task
- Edit split-belt parameters
  - All temporal units are in seconds and sections of experiment are seperated by commas
  - Speed units are in cm/s: calculated based on diameter of motor drive wheel
- Click start
- At the end of a session, click stop then save task data.
