# Training mice on the rig for visuomotor adaptation tasks
Guide written by Sebastien Hausmann

## Introduction
In this guide, we will explain how to train mice on the rig for visuomotor adaptation tasks. This guide is intended for users who are already familiar with the rig and the tasks. If you are not familiar with the rig, please refer to the [rig setup guide](Tutorial_rig_setup) and the [task setup guide](Tutorial_visuomotor_adaptation_tasks).

## Training mice on the rig
### 1. Pre-training - Habituation
Before starting the training, make sure that the mice are habituated to the experimenter. This is important to ensure that the mice are comfortable and not stressed during the training. The habituation process can take from 3-5 days, depending on the mice. The pre-training takes place in at least 3 important days:
- **Day 1**: Habituation to the experimenter's hand - min 30min per mouse
    - Place hand in the cage, let the mice sniff and explore. You can give the mouse a snack from your hand.
- **Day 2**: Habituation to the tube - min 30min per mouse
    - Place the tube in the cage and hold it with your hand, let the mice explore and sniff. You can give the mouse a snack from the tube. Once the mouse is in the tube, lift the tube gently and put it back down. Repeat several times during this session.
- **Day 3**: Habituation to the experimenter's hand from the tube - min 30min per mouse
    - Place the tube in the cage and hold it with your hand, let the mice enter it. Once the mouse is in the tube, lift the tube gently and hold the tube on both sides with one hand, above the home cage. Let the mouse explore your hand. You can have the mouse walk on your hand, and gently put your hand back in the cage to let the mouse go back down in the cage by itself.

`````{admonition} Tip for best practice
:class: tip
- You can repeat day 3 steps before your sessions to ensure the mice are comfortable with the experimenter.
- Every day, a small snack must be given. Mice are creatures of routine, this ensures they know what is going to happen next and will limit stress.
- If mice are water restricted at this stage, you can give them a small amount of water from the syringe tip on your hand, this will help them associate your hand with a positive experience.
- This habituation process is extremely important for the mouse to feel comfortable, it can change drastically change the outcome of your training if not done properly.
`````

### 2. Training
`````{admonition} Before going any further
:class: warning
- From this stage, we assume that the mice are water restricted. If not, please refer to the [water restriction guide](Tutorial_water_restriction).
- The first day on the rig is extremely important and needs to be done carefully to limite stress and avoid any learning of bad habbits such as finding place to hide away from the wheels.
- Make sure you read the [task setup guide](Tutorial_VR_rigs) before starting the training!
`````
The training is divided into several steps, each step is important to ensure that the mice are comfortable and understand the task. The training will take minimally 7 days to get to the appropriate target distance, depending on the mice.

#### Day 1: Habituation to the rig - 5-10 minutes per mouse
##### Preparing the session
- Plug the monitors, Launch the teensyExperiment GUI and CameraControl GUI. - This first habituation day is not logged on datajoint, thus not recorded (So no files are saved from teensyExperiment GUI nor CameraControl GUI)
- On the teensyExperiment GUI, once connected and having followed the steps described in the [task setup guide](Tutorial_VR_rigs), choose `ManualWater` Task.
    - Choose 90ms of `pump`time, and prepare your computer mouse on the `Deliver water` button.

##### Training the mouse
- Take the mouse out of the home cage and place it in the tube.
- Weigh the mouse before the task and report its weight.
- Using the tube, move the mouse onto the back of the 2 wheels. Tilt the tube above the headplate holder's back, with the mouse facing the water tube.
- From this stage, it is important to not let the mouse go anywhere else than within the headplate holder's range (See picture).
    - If the mouse tries to go away from the wheels, sligthly move the left and/or right wheels to create movement and avoid any uneecssary escape movement from the mouse.
- As quick and gentle as possible, if you're right handed, grab the left headplate holder with your left hand and the right headplate holder with your right hand between thumb and index. Hold the mouse in place and gently approach the head to the headplate holder.
- Hold the headplate agains the top of the headplate holder with your left hand, while grabbing towards the screwdriver - attached to a screw that you prepared in advance - with your right hand.
- Gently but quickly screw the headplate to the headplate holder on the right side first.
- Once the right side is screwed, screw the left side.
- As soon as the mouse does any forward motion with its legs, click on the `Deliver water` button.
    - Be generous by rewarding the mouse with water when acting in the intended way, this will help the mouse associate the wheels with a positive experience.

`````{admonition} Tip for best practice
:class: tip
- This day can be performed with 2 experimenters, one checking on the mouse, while the other delivers rewards. Both need to remain as silent as possible.
- Pay extra attention to the water coming out of the valve and the mouse's ability to lick it. Make sure the tube is properly aligned and close enough for the mouse to be able to even understand water is coming out of it during this first experience.
- You can prepare one drop of water on the tip of the valve before the session starts, this will help the mouse associate the wheels with a positive experience. Only during this first day.
- If the mouse is not moving, you can gently move the wheels to create movement and help the mouse understand the task. Don't forget to then quickly reward her.
`````

#### Day 2: Training to the task, target distance 1, 10-20 minutes per mouse
- Give the mouse a snack before the session, in the home cage, from your hand.
- Take the mouse out of the home cage and place it in the tube.
- Weigh the mouse before the task and report its weight.
##### Preparing the session
- Plug the monitors, Launch the **teensyExperiment GUI** and **CameraControl GUI**.
- On the teensyExperiment GUI, once connected and **having followed the steps** described in the [task setup guide](Tutorial_VR_rigs), choose `MT_short_tunnel_training` Task.
    - Click on `Edit Task` and edit/check the following parameters:
        - `epoch_label`=`training`
        - `target_dist`=1
        - `reward`=90

##### Training the mouse
Follow the same steps as for day 1, but this time, the mouse will have to walk on the wheels to get the water by reaching the reward zone. Only a few steps will enable her to get rewarded.

`````{admonition} Tip for best practice
:class: tip
- If the mouse is not moving, you can gently move the wheels to create movement and help the mouse understand the task.
- If the mouse is only using one body side to walk, you can gently move the opposite wheel to create movement on the other side, this is important to avoid any bias in the learning process.
- If the mouse is getting herself stuck under the headplate holder or in any bad position, you can gently but quickly intervene by moving the wheels and helping the mouse to get unstuck.
`````

#### Day 3: Training to the task, target distance 2, 20-30 minutes per mouse
- Give the mouse a snack before the session, in the home cage, from your hand.
- Take the mouse out of the home cage and place it in the tube.
- Weigh the mouse before the task and report its weight.
##### Preparing the session
- Plug the monitors, Launch the **teensyExperiment GUI** and **CameraControl GUI**.
- On the teensyExperiment GUI, once connected and **having followed the steps** described in the [task setup guide](Tutorial_VR_rigs), choose `MT_short_tunnel_training` Task.
    - Click on `Edit Task` and edit/check the following parameters:
        - `epoch_label`=`training`
        - `target_dist`=2
        - `reward`=85

##### Training the mouse
Follow the same steps as for day 2, this time at a new target distance.

`````{admonition} Tip for best practice
:class: tip
- Constantly monitor the mouse's behavior and make sure to help her if she gets stuck or is not moving.
- Never touch the mouse's body. Only touch the wheels to help her move evenly with both sides of her body.
`````

#### Day 4-Day7: Training to the task, target distance 3-7, 40-60 minutes per mouse
- For these next days, follow the same instructions as the previous 2 days. The target distance will be increased by 1 each day and the reward set down by 5 each day, until reaching a `reward` size of 70ms, which equates to ~2-2.5µl of water (See the  [Tutorial_VR_rigs](Tutorial_VR_rigs) for more information on the pump calibration).

Table for reward by distance, and max time of a session:
| Target distance | Reward | Max time of a session |
|-----------------|--------|-----------------------|
| 1               | 90     | 20 minutes           |
| 2               | 85     | 30 minutes           |
| 3               | 80     | 40 minutes           |
| 4               | 75     | 60 minutes           |
| 5               | 70     | 60 minutes           |
| 6               | 70     | 60 minutes           |
| 7               | 70     | 60 minutes           |
