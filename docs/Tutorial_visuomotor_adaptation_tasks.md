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

TODO: explain in details all parameters and how to adjust them depending on blocks.

## Example tasks

As described in [Overview VR Rigs](Overview_VR_rigs), launch the `teensyExperimentGUI`, connect wheels, choose your subject and select for instance the baseline task.

### Baseline task

**Parameters**
```{image} https://user-images.githubusercontent.com/37653619/201386444-0f2ab7e9-ebf7-4ca9-a908-f340376a0232.png
:width: 400px
:align: center
```

### Task 1: Implicit Adaptation

This task was designed to induce a sensory prediction error (SPE) by changing the gain of one wheel versus the other. In doing so, the mice will experience a discrepancy between their movement and the visual feedback they receive back from the monitors/game.

```{image} https://user-images.githubusercontent.com/37653619/201323935-5eb3f3bd-5c42-4118-992d-a7e557ae2872.png
:width: 400px
:align: center
```

The bias induced can be adjusted in the paremeter `bias`:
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

### Other tasks:

- Moving and resizing target
- Congruent wheels
- Hiding field of view
- Adding/removing tunnel and other optional configurations

### Appendix and Links:
- [Example task script](https://github.com/AdaptiveMotorControlLab/teensy_tasks/blob/master/wheels/mouse_track_tunnel_adaptation_rot_task1.py)
