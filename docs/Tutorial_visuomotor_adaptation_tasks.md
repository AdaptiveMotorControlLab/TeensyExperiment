# VR-tasks for visuomotor adaptation
Guide written by Sebastien Hausmann

```{image} https://user-images.githubusercontent.com/37653619/201322926-bdd5e238-3cf0-4084-af8f-ac6d62bafc5c.png
:width: 400px
:align: center
```

## Main layout of the task

Mice are trained to run on a virtual platform using both wheels to navigate in x-y space. The virtual platform is designed such that once the target is reached at the end of the platform, a trial restarts. Mice can fall of the platform or overshoot the target.
The main `.exe` file is created through Unity 3D. Once created, it is not supposed to be edited for the course of the experiment. However, a broad range of parameters can be adjusted to edit the main task described. 

## Adjustable Parameters

Most of the mouse_track task parameters can be adjusted. See below under section [Other tasks and parameters](#other-tasks-and-parameters) for more details. They will directly overwrite the default parameters set in the teensy config files.
However, if one wants to create a new config with pre-sets of these variables, this can also be done. More on this in the [task creation guide](Tutorial_VR_rigs_task_creation).

## Example tasks

As described in [Tutorial VR Rigs](Tutorial_VR_rigs), launch the `teensyExperimentGUI`, connect wheels, choose your subject and select for instance the baseline task.

### Training task
- In the teensyExperiment GUI, once the task is selected, press `Edit Task` to adjust the parameters. A training task should have the follwing parameters set:
    - `session_label`= shrt_trn_T1_pITI600
    - `epochs` = 250
    - `epoch_labels` = training
    - `target_dist` = 1.0
    - `reward` = 90

Each day, the **target_dist** parameter needs to be incremented by 1.0, until the mouse reaches the target distance of 7.0. **PLEASE ALSO INCREMENT IT IN THE SESSION_LABEL**, for instance target_dist 2 will have a session label `srt_trn_T2_pITI600`. This makes it easier ot track in the database.
The reward and more details can be adjusted following this table [Training_for_visuomotor_adaptation_tasks](Training_for_visuomotor_adaptation_tasks.html#day-4-day7-training-to-the-task-target-distance-3-7-40-60-minutes-per-mouse).
```{image} images/GUI/Teensy_gui_training.png
:width: 1000px
:align: center
```
### Baseline task

**Parameters**
- In the teensyExperiment GUI, once the task is selected, press `Edit Task` to adjust the parameters. A baseline task should have the follwing parameters set:
    - `session_label`= MT_baseline
    - `epochs` = 250
    - `epoch_labels` = baseline
    - `target_dist` = 7.0
    - `reward` = 70

```{image} images/GUI/Teensy_gui_baseline.png
:width: 1000px
:align: center
```

### Task 1: Implicit Adaptation

This task was designed to induce a sensory prediction error (SPE) by changing the gain of one wheel versus the other. In doing so, the mice will experience a discrepancy between their movement and the visual feedback they receive back from the monitors/game.

```{image} https://user-images.githubusercontent.com/37653619/201323935-5eb3f3bd-5c42-4118-992d-a7e557ae2872.png
:width: 400px
:align: center
```

The bias induced can be adjusted in the paremeter `bias` 0.0,-0.2301,0.0:
```{image} https://user-images.githubusercontent.com/37653619/201902493-c8612b2e-06dc-48ac-88c3-f0a2ce115120.png
:width: 400px
:align: center
```
The parameter `bias` affects the velocity vectors in the game from each wheel as such:

```{admonition} Click the button to see API Docs
:class: dropdown
```c#
float left_activity = Mathf.Max(v_adjust*(1-velocityBias)*vectorAction[0], 0.0f);
float right_activity = Mathf.Max(v_adjust*(1+velocityBias)*vectorAction[1], 0.0f);
```
, with `v_adjust` generally = 1 and vectorAction[0] and [1] being the velocity read from the the wheel encoders, sent to Unity. In this example, the perturbation block (2nd block out of 3) is set to a negative `bias` of -0.23.

```{admonition} WARNING: Other parameters to adjust
:class: warning
- Other parameters have to be properly adjusted as this works on an "epoch" basis. Namely, the `epochs`, `epoch_labels` and `target_dist` have to be set to the correct values for each block.
- For instance for 75 baseline trials, followed by 100 perturbation trials and 75 washout trials: 
    - `epochs` = 75,100,75, 
    - `epoch_labels` = baseline,perturbation,washout
    - `target_dist` = 7.0,7.0,7.0
```

### Task 2: Explicit Adaptation

The explicit task was designed to induce an explict shift of the target in the visual field of view of the mouse. As the target on the platform the mice were trained on is chosen to be spawning on the entire width of the platform, 2 options were available in order to "displace the target in the field of view of the mouse"
- Rotate the platform
- Rotate the mouse

We chose the latter for this experiment.

```{image} https://user-images.githubusercontent.com/37653619/201331286-486a11f6-53e8-4aa8-a074-56c44c8c907d.png
:width: 400px
:align: center
```

The parameter `start_rot`affects the starting angle at which the mouse will virtually spawn on the virtual platform.

```{image} https://user-images.githubusercontent.com/37653619/201896193-fb17b7f4-9c14-4c89-acf9-3672fa661578.png
:width: 400px
:align: center
```
, in this example, the perturbation block (2nd block out of 3) is set to a negative `start_rot` rotation of -40°.

A starting angle of 0 (i.e., baseline and washout in this example) means the mouse will face the target platform perpendicularly. E.g., A negative angle turns the virtual field of view to the left.

### Task 3: Length Change adaptaion

The length change task was designed to study another form of explicit adaptation in which the mice have to quickly respond to a sudden change in length of the platform or distance from the target.

```{image} https://user-images.githubusercontent.com/37653619/201898042-b37032e5-9140-4b0d-b87e-ef93e70a679d.png
:width: 400px
:align: center
```
The parameter `target_dist` sets the total length of the platform by its distance from the start. As the end of the target (set by `target_size`) + the `target_dist` defines the end of the platform.

```{image} https://user-images.githubusercontent.com/37653619/201901300-d1d84399-7a46-4c43-a5ae-e3c283b364b0.png
:width: 400px
:align: center
```
, in this example the `target_dist` during the perturbation block has been set to be twice the baseline and washout distance.

During the perturbation block, the platform length is for instance divided by a factor of 2. The entire perturbation session will therefore show a target that is either closer or farther away depending on the experimenter's choice. The mice will have to adapt their gait to slow down quicker or walk farther.

### Run a session with Optogenetics
```{admonition} Note
:class: tip
- It is assumed that you know how to train mice on the rig, and that if you planned to run optogenetic stimulation, you have already trained the mice with the masking light turned on during their training. This masking light will also need to be turned on as soon as the task starts.
- If you never ran optogenetics before, please refer to the [Optogenetics setup guide](Tutorial_VR_optogenetics).
```
The optogenetics extension can be used in any of the tasks. The optogenetics extension is a TTL signal that can be sent out of the Teensy to trigger an optogenetic stimulation. The parameters for the optogenetics extension can be set in the task script directly (see at section [Optogenetics setup guide - writing your own optogenetic stimulation protocol](Tutorial_VR_optogenetics.html#writing-your-own-optogenetic-stimulation-protocol). Or it can be added as a parameter in the Teensy GUI with the right/pre-made config files.

#### Setting it in the Teensy GUI
```{admonition} WARNING: Before any use of the laser
:class: warning
- Make sure you have the lightmeter set up and charged.
- In the back of the laser, remove the TTL plug to enable the laser to be shine light regardless of the TTL signal (for testing purposes).
- Turn on the Laser by pressing the button on the laser power supply.
    - Wait at least 10-15min for it to heat up, ideally turn it on as soon as you arrive in the room while you prepare the rest.
- Tightly and carefully plug a pre-polished fiber into one of both output ends of the laser.
- Turn on the key on the laser to open up the laser shutter.
- Put the fiber above the lightmeter and turn the power dial to reach the expected power in mW. For fiber experiments we usually use 6-7mW, for transparent skull experiments we use 10-12mW.
- Once the power is set, turn off the key on the laser to close the shutter and **plug back the TTL plug on the back**.
```
- In the Teensy GUI, select the main task you want to run.
- Click on `Edit Task` and add the following parameters; in this example we will run 75 baseline trials, 50 perturbation trials with optogenetic stimulation followed by 50 without optoptogenetic stimulation and 75 washout trials without optogenetic stimulation, NOTICE THIS CORRESPONDS TO 4 blocks. In our experiment, we have the laser pulse going for at most 10s, therefore, opto_stim_width is set to 10000ms.
    - `epochs` = 75,50,50,75
    - `epoch_labels` = baseline,perturbation,perturbation,washout
    - `opto_ON` = 1.0
    - `opto_trial` = 0.0,1,0,1.0,0.0
    - `opto_stim_width` = 10000
    - `opto_freq` = 50
    - `opto_pulse_dur` = 5
```{admonition} WARNING: 4 blocks
:class: warning
Here the way the `opto_trial` is set, this allows for a differential stimulation between the 2 perturbation blocks. The first perturbation block can both have the optogenetic stimulation, or either one of them can have stimulation. This can be adjusted to your needs. **BUT** this also implies that you need to set other important parameters in 4 blocks as well, such as (if used), `epochs`, `epoch_labels`, `target_dist`, `bias`, `start_rot`.
```

#### Example of the optogenetic stimulation tasks:
```{admonition} Note for best practice
:class: tip
It is critical that you test the optogenetic stimulation before starting the experiment. This can be done by setting the following parameters and running the task. You can simply put for `epochs` = 1,1,1,1. This way you can, by hand, run one baseline trial. Then one perturbation trial and observe the laser turning on at the tip of the fibers. Another perturbation trial should yield the same, and finally the washout shouldn't have the light on. This step is really important to ensure 1) that the laser works and 2) that the game doesn't crash because some parameter was not set properly. If this happens after 75 trials, this can be a real issue, that's why it's safer to test beforehand.
```
##### **Implicit adaptation with optogenetic stimulation from T1 to the end of the trial, 10s max and for the entire perturbation block**
- Select the `mouse_track_tunnel_meso_baseline` task in the Teensy GUI.
- Click on `Edit Task` and add the following parameters:
    - `epochs` = 75,50,50,75
    - `epoch_labels` = baseline,perturbation,perturbation,washout
    - `bias` = 0.0,-0.2301,-0.2301,0.0
    - `opto_ON` = 1.0
    - `opto_trial` = 0.0,1,0,1.0,0.0
    - `opto_stim_width` = 10000
    - `opto_freq` = 50
    - `opto_pulse_dur` = 5
```{image} images/GUI/Teensy_gui_ImpOptoVariables.png
:width: 600px
:align: center
```
##### **Length adaptation with optogenetic stimulation from T1 to the end of the trial, 10s max and for the entire perturbation block**
- Select the `mouse_track_tunnel_meso_baseline` task in the Teensy GUI.
- Click on `Edit Task` and add the following parameters:
    - `epochs` = 75,50,50,75
    - `epoch_labels` = baseline,perturbation,perturbation,washout
    - `target_dist` = 7.0,3.5,3.5,7.0
    - `opto_ON` = 1.0
    - `opto_trial` = 0.0,1,0,1.0,0.0
    - `opto_stim_width` = 10000
    - `opto_freq` = 50
    - `opto_pulse_dur` = 5
```{image} images/GUI/Teensy_gui_LenOptoVariables.png
:width: 600px
:align: center
```

### Other tasks and parameters:

- `camera_fov`: default 30.0. This is pre-parameterised for the triple monitor system and enables optimal displaying of the 3 cameras from Unity game onto the 3 mini monitors. Experimenters that want to change this value should first experiment in Unity editor.
- `camera_angle`: default 0.0. The camera angle with regard to the horizon.

1. **Moving and resizing target and the platform**

    The main target position can be adjusted using different parameters when editing the task in `teensyExperiment GUI`, it can be:
    - `target_horiz`: Moved in x (perpendicular to the platform), if `target_horiz` == 0, then it will be centered in the middle of the platform
    - `target_dist`: Moved in z (distance from start of player)
    - `target_size`: Depth of the target from its `target_dist` location
    - `target_width`: Width of the target on both side of its `target_horiz` location

    The main platform can be adjusted using different parameters when editing the task in `teensyExperiment GUI`, it can be:
    - `plane_width`: resized in width. A width of 10 means the platform spans 5 unity game Unity on both left and right side of the player's starting position in 0.
    - `target_dist` + `target_size`: Defines the max length of the platform.

2. **Congruent wheels**

    Defining the direction of the rotating vector of the wheel is set by this parameter. By default, `congruent_wheels` is set to 1, meaning that the right wheel will make the player go right, the left wheel go left. Setting it to 0 will invert this.

3. **Removing visual feedback**

    You can use the possibility to switch the visual feedback to a blank screen starting at a set distance until the end of the trial. This can be set using the parameter `mask_dist`. The mask will replace the usual video feedback with a blank screen hiding the actual gameplay from the player, at a distance set by the number inserted in this parameter. However, if you want to remove the visual feedback entirely, you can refer to the [No visual feedback task](Additional_Tasks.html#no-visual-feedback-task), in the Appendix:Additional Tasks section.
4. **In-game perturbations parameters**

    Different game parameters can be used in order to perturb the game / add some challenge.

    - `adapt_target_dist`: This parameters is changing at each trial. For instance, if set to 0.1; everytime the mouse gets the reward, the target will be moved 0.1 game units farther on the next trial. If the mouse fails, it will be brought 0.1 game units closer. The Min and Max can be adjusted by the `min_target_dist` and `max_target_dist` respectively.
    - `min_target_dist`: for `adapt_target_dist` parameter.
    - `max_target_dist`: for `adapt_target_dist` parameter.
    - `bias`: As explained in [Task 1 : Implicit adaptation](#task-1-implicit-adaptation), the bias adjust the gain of one wheel versus the other.
    - `use_clamp`: if 1.0, the starting rotation will be clamped regardless of the wheel movements.
    - `lateralPenalty`: a handicape that can be added on if the mice reach the borders, it will make it harder for them to push through the side of the platforms, versus coming back to the center.
    - `iti_velocity_threshold`: A threshold for the mice to stay below in order to be rewarded. Originally, the name refers to the velocity at which the mouse needs to stay under, in order to trigger the ITI.
    - `timeout`: if the mouse doesn't get the reward until this amount of time, in *seconds*, the trial ends.
    - `max_episode_time`: maximum amount of time a trial can last, in *seconds*.
    - `center_out_reward`: if 1.0, this parameter enables centered target locations to deliver greater rewards than on the sides. This is done in a linear fashion, but can be adjusted in the [task script directly](https://github.com/AdaptiveMotorControlLab/teensy_tasks/blob/master/wheels/mouse_track_tunnel_baseline.py#L387).
    - `center_out_min`: smallest amount delivered if far on the side of the target, in ms.
    - `center_out_max`: largest amount delivered, if centered on the target, in ms.
    - `reward`: if `center_out_reward` is not used, the reward size in *ms* the pump will be activated once a reward is delivered.
    - `wheel_read_velocity`: default 0.25. One quarter of wheel turned, represents one Unity in the game. If both wheels are turned one quarter together.

5. **Adding/removing tunnel and other optional configurations**

    Optional game features can be activated or de-activated based on the experimenter's need.

    - `bumper_ON`: if set to 1.0, bumpers will be added on the side of the platform such that the mouse bounces against them and is set back on track. Default 0.0.
    - `bumper_visible`: if set to 1.0, bumpers will be visible, a default texture is used, but if one wants to modify this texture, the game has to be recomputed through Unity. TODO: Could add option to upload your texture, a bit teadious (/not priority)
    - `tunnel_ON`: if set to 1.0, tunnel is used over the target. The tunnel adapts in width and size to the target width and size.
    - `tunnel_walls`: if set to 1.0, walls are displayed on each side of the tunnel. The texture of the tunnel is a pre-set but could be changed if one edits the game using Unity.
    - `tunnelHeight`: by default 1.0 Unity game Units. Can be set to any height.

6. **Brake extension**

    The brake is an additional hardware-feature that enables to stop the wheels on command or automatically, depending on the task demand. If one has a brake and wants to use it:

    - `brakes_ON`: if 1.0, brake will be triggered in certain conditions, defined in the task scripts, or it can also simply be used manually from the experimenter's GUI.

    ```{admonition} Trigger ON and OFF functions, for BRAKE
    :class: dropdown
    ```python
    def brake_on(self):
        if self.brakeON == False:
            print('braking')
            self.teensy.write('brake_ON')
            self.n_brakes += 1
            self.brakeON = True
            self.trial_brakes[-1] = self.brakeON # Log the use of the brake in that trial
            
            self.brake_event_time.append(time.time() - self.start_time)
            self.brake_event.append(self.brakeON)

    def brake_off(self):
        if self.brakeON == True:
            print('unbraking')
            self.teensy.write('brake_OFF')
            self.brakeON = False
            self.trial_brakes[-1] = self.brakeON
            self.brake_event_time.append(time.time() - self.start_time)
            self.brake_event.append(self.brakeON)
    ```


7. **Optogenetics extension**

    If you have a laser extension in your setup (Optional), the option of the use of optogentic `opto_ON` can be activated. Here are a list of parameters that have been implemented. As this is independent of the Unity side, these parameters and new parameters can easily be edited in the task config scripts directly.

    Here's an example of how this was done for one task:

    ```{admonition} Trigger ON and OFF functions, for OPTO
    :class: dropdown
    ```python
    def opto_on(self):
        if self.opto_ON[0] > 0.0:
            if self.optoON == False:
                print('firing laser')
                print(int(self.opto_stim_freq), int(self.opto_pulse_dur), self.opto_stim_width)
                self.teensy.write('opto_ON', [int(self.opto_stim_freq), int(self.opto_pulse_dur), self.opto_stim_width])
                self.optoON = True
                self.opto_event_time.append(time.time() - self.start_time)
                self.opto_event.append(self.optoON)

    def opto_off(self):
        
        if (self.optoON == True):
            print('stopping laser')
            self.teensy.write('opto_ON', [0,0,0])
            self.optoON = False
            self.opto_event_time.append(time.time() - self.start_time)
            self.opto_event.append(self.optoON)
            self.offTriggered = True
            print(self.offTriggered)
    ```

    ```{admonition} Criterai for stimulation
    :class: dropdown
    ```python
    ###### OPTO LENGTH ADAPTATION
    if self.this_opto_trial:
        dist_to_target = self.state[1]
        if ((dist_to_target >= 1.0) & (dist_to_target <= self.target_dist[self.epoch]+ 2.0) & (not self.offTriggered)):
            self.opto_on()
        else:
            self.opto_off()
    ```

    - `opto_ON`: Activate the option that the TTL can be sent out of the pin. Default: 0.0, inactive. Any of the following parameters will not take effect if this is not set to 1.0, this is a safety measure.
    - `opto_trial`: Choose what "epochs" or "blocks" you want your stimulation trials. E.g., `epoch_labels` = baseline,perturbation_OPTO,perturbation,washout must be entered as `opto_trial` = 0,1,0,0
        - This will ensure that opto is only active during the first perturbation block, for instance.
    - `opto_stim_width`: How long the opto should be ON. The duration of the stimulation. If the stimulation is based on distance on the platform, independently of the mouse's movement, set it to a high number. Default: 32766 (max integer)
    - `opto_freq`: Frequency of the pulses. Default: 50Hz
    - `opto_pulse_dur`: Duration of each pulse. Default: 5ms


### Appendix and Links
- [Example task script](https://github.com/AdaptiveMotorControlLab/teensy_tasks/blob/master/wheels/mouse_track_tunnel_adaptation_rot_task1.py)
