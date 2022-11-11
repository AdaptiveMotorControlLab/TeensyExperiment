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

This task was designed to induce a sensory prediction error (SPE) by changing the gain of one wheel versus the other.

```{image} https://user-images.githubusercontent.com/37653619/201323935-5eb3f3bd-5c42-4118-992d-a7e557ae2872.png
:width: 400px
:align: center
```

The bias induced can be adjusted in the paremeter `bias`:
```{image} https://user-images.githubusercontent.com/37653619/201388595-baae349e-18ca-4c26-8391-74415d93e2f5.png
:width: 400px
:align: center
```

### Task 2: Explicit Adaptation

```{image} https://user-images.githubusercontent.com/37653619/201331286-486a11f6-53e8-4aa8-a074-56c44c8c907d.png
:width: 400px
:align: center
```

### Task 3: Length Change adaptaion


### Other tasks:

- Moving target
- Congruent wheels
- Hiding field of view
- ...

### Appendix:
- Example task script
