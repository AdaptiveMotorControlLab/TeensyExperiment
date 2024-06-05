# Tutorial: Optogenetics on VR rig

## Introduction

This tutorial will guide you through the process of setting up an optogenetics experiment on the VR rig. The tutorial will cover the following steps:
- [Material](#material)
- [Making fibers](#making-fibers)
- [Setting up the optogenetics hardware](#setting-up-the-optogenetics-hardware)
- [Setting up the optogenetics software](#setting-up-the-optogenetics-software)
- [Running an optogenetics experiment](#running-an-optogenetics-experiment)
- [Writing your own optogenetic stimulation protocol](#writing-your-own-optogenetic-stimulation-protocol)
- [Adding session on GUI](#adding-session-on-gui)


## Material
- (Depending on your wavelength/opsin) [Laser](https://optoengine.com/products/bench-top-lasers/red-lasers.html?highlight=WyJtcmwtaWlpLTYzM2wiXQ%25253D%25253D) (635nm, 100mW), Catalog: MRL-III-635L 
- (Dual) [Splitter branching fiber-optic Patch cords](https://neuro.doriclenses.com/collections/branching-fiber-optic-patchcords/products/splitter-branching-fiber-optic-patch-cords?productoption%255BConnector%2520A%255D=FCM&productoption%255BConnector%2520B%255D=ZF1.25&productoption%255BFiber-optic%2520Material%2520%253A%255D=Silica%2520%252F%2520Silica&productoption%255BFiber-optic%2520Type%2520%253A%255D=200%2520%25C2%25B5m%2520-%2520NA0.37&productoption%255BNumber%2520of%2520Output%2520Fibers%255D=2&productoption%255BProtection%2520Jacket%2520%253A%255D=900) (200um core, 0.39NA, 2m length), Catalog: SBP(2)_200/220/900-0.37_2m_FCM-2xZF1.25
- [Fiber coupler](https://www.cnilaser.com/Fiber-Coupler.htm), Catalog: cf-2-11 ()

## Making fibers
### Option 1:
**You are using the patch cords with the fiber holder and don't need to make any fibers attached at the tip of the patch cords.**

In this case, there's nothing to do regarding the fibers. You can directly attach the patch cords to the fiber holder and align the fibers with the mouse's head.

| Pros | Cons |
| --- | --- |
| Easy to use | You need to be able to go very close to the mouse's head to align the fibers with bregma. |
### Option 2:
**You are using the patch cords linked to a ferrule and fiber extension that you'll place in the fiber holder**

| Pros| Cons|
| --- | --- |
| No risk to damage the patch cord | Need to make the fibers|
| Can be placed further away from the mouse's head| Need to be careful to not damage the fibers|
| | The longer the fiber, the more room for error in the alignment|

Make fibers:
Follow the same steps as in Option 3. Except that the fibers will have to have a certain length of 8-9mm coming out of the ferrules.

**Steps**:
- Cut fiber
    - Fiber glass length out of ferrule:~9mm
- Use epoxy to put fiber in ferrule
- Polish fiber using aluminium tool and sand paper ([See Thorlabs protocol](https://www.thorlabs.com/drawings/d676c86e8cb48d1d-14B1578A-D23F-6976-7F73781924B59631/FN96A-Manual.pdf))
- Investigate fiber using [fiber microscope](https://www.thorlabs.com/thorproduct.cfm?partnumber=FS201)
- Place fiber+ferrule inside aluminium box slot containing a ferrule holder.
```{image} images/Opto/Opto_fibers_length.jpg
:width: 300px
:align: Center
```
- Place some Loctite 603 around the ferrule on the ferrule custom alumnium holder. A tiny bit is enough. Leave for a few hours.
- Fiber should be usable when plugged into laser sleeve.
```{image} images/Opto/Opto_fibersExtGlued.jpg
:width: 300px
:align: Center
```
```{image} images/Opto/Opto_fibersExtPatch.jpg
:width: 300px
:align: Center
```
```{image} images/Opto/Opto_fibersExtHolder.jpg
:width: 300px
:align: Center
```
### Option 3:
**You are using the patch cords with the fibers polished, attached to a ferrule and implanted in the brain.**
| Pros | Cons |
| --- | --- |
| No risk to damage the patch cord | Need to make the fibers |
| No need of any alignement, everything is done in the surgery | Need to be careful not to damage the fibers when plugging/unplugging patch cords |
|| Need to polish lots of fibers |
|| Less flexibility over the brain region of interest |

**Steps**:
- Fibers are made following [Thorlabs protocol](https://www.thorlabs.com/drawings/d676c86e8cb48d1d-14B1578A-D23F-6976-7F73781924B59631/FN96A-Manual.pdf).
- Then, assuming they were implanted during the surgery, they are ready to be used.

## Setting up the optogenetics hardware
Regardless on option 1 (surface stim) or option 2 (ferrule stim) discussed in the following section, setting up the optogenetics hardware involves the following steps:
```{image} images/Opto/Opto_laser.jpg
:width: 300px
:align: Center
```
```{image} images/Opto/Opto_laserTTL.jpg
:width: 300px
:align: Center
```
- Connect the laser power to the laser
- Align the laser
    - Connect the fiber coupler (Yellow circle on figure) to the laser and turn on the laser (ON/OFF switch, then key switch)
    - Move the fiber coupler after loosening the 3 screws (Yellow circle on figure) to align the laser beam with the fiber to ensure optimal light conduction
- Connect the laser to the patch cable
- Connect the optogenetics hardware to the VR rig
    - In the back of the laser power, you can connect the TTL cable to the laser power (Red circle on figure). This cable will be connected to the VR rig to control the laser via the Teensy box.

### Option 1: Using optogenetics extension with fiber holder (transparent or crystal skull)
In case you plan on using this option, you have mice ready with either transparent skull preparations or crystal skull preparations. The fiber holder will be placed and moved around above the skull in order to align it with bregma. Custom fiber holders can be made in order to have the fibers aligned over the target regions. Once the alignement with bregma is done, the fibers are assumed to be over the region of interest.

`````{admonition} Important things to consider before going any further
:class: tip
- You will need the app "WIFI Check" ([Google play store](https://play.google.com/store/apps/details?id=com.joyhonest.wifi_check&hl=en_US), [Appstore](https://apps.apple.com/fr/app/wifi-check/id1446825275)) to connect to the endoscopic camera to visualize the fiber placement and bregma alignment.
- You can connect to this camera by connecting to the WIFI network of the camera module. Turn on the room light for better visualization.
- A side camera is also required for the experiment to visualize the fiber placement above the skull. Turn on this camera and use the IR light to visualize the fiber placement. Remove the IR light after placement is done, before starting the session.
`````

**Steps**:
- Turn on the laser power and laser switch (1h before experiment).
    - Check the light intensity without the TTL cable connected (Pink knob on figure), using the light meter, set on the right wavelength.
    - When done, connect the TTL cable to the laser power (Red circles on figure).
- Please test the stimulation (See Warning below)
- Turn on the Thorlabs camera and plug the (temporary) IR light.
- Attach the custom transparent piece to the custom fiber holder holder.
```{image} images/Opto/Opto_fiberHolderHolder.jpg
:width: 300px
:align: Center
```
- Attach the fibers in the custom transparent piece holding the fibers.
```{image} images/Opto/Opto_fiberHolder.jpg
:width: 300px
:align: Center
```
- Attach the custom fiber holder holder to the magnetic holder on the VR rig.
- Turn on the WIFI camera and connect to it with the app "WIFI Check".
- Headfix the mouse using only the right screw.
- Turn on the room light
- Manually lower the the fiber holder close to the mouse's head, tighten the screws
- Align the fiber holder with bregma using the fine micro-manipulators in 3D space, visualise the alignement through the endoscopic camera (Yellow circle on figure), through the app.
```{image} images/Opto/Opto_Endoscope.jpg
:width: 300px
:align: Center
```
```{image} images/Opto/Opto_BregmaAlignement.PNG
:width: 500px
:align: Center
```
- Finally, lower the fiber holder to the skull until touching the skull, visualise the fiber placement with the side camera, and unplug the IR light when done.
```{image} images/Opto/Opto_FiberTouchdown.png
:width: 500px
:align: Center
```
- Screw the left screw using the custom 3D printed mask to protect the mouse from the laser light.
- Turn off the room light.
- Start the experiment.

`````{admonition} Before starting the optogenetic task with a mouse on the rig
:class: warning
- Highly advise to check that the TTL is sent to the laser as expected.
To do so, you can change the epochs in the task to have only 1 baseline trial (no opto), followed by 1 perturbation trial (opto).
- Check that the laser is turned on and off as expected when running the task "manually".
- Make sure you put back the correct amount of epochs in the task before starting the actual experiment.
`````

#### Removal of the fiber holder
- Simply unscrew the top 2 screws while holding the long pole
- Lift the entire pole up.
- Unscrew the mask from the left screw.
- Un-headfix the mouse from the remaining right screw.
- Turn off the laser switch and laser power.

### Option 2: Using optogenetics with patch cable fiber and ferrule implanted in the brain
In case you plan on using this option, you have mice ready with ferrules implanted in the brain. The patch cable fiber will be connected to the ferrule via a sleeve that connects both the patch cords and the ferrules.

**Steps**:
- Turn on the laser power and laser switch (1h before experiment).
    - Check the light intensity without the TTL cable connected, using the light meter, set on the right wavelength.
    - When done, connect the TTL cable to the laser power.
- Please test the stimulation (See Warning in option 1).
- Headfix the mouse
- Attach the patch cable to the ferrule via the sleeves pre-attached to the patch-cord ends.
    - To do so, very gently appose the sleeve end on the ferrule end and gently screw from left to right while adding little pressure.
    - Make sure you inserted all the way to enable best ferrule-patch cord contact and avoid loss of light in between the connection.
- Start the experiment.

#### Removal of the patch cable
- Very gently and slowly unscrew the patch cable from the ferrule, apply gentle force vertically and avoid any lateral force to avoid removing the entire ferrule from the brain.
- Turn off the laser switch and laser power.

## Setting up the optogenetics software
The optogenetics software is already integrated in the VR task teensy config file.
All information to edit this can be found [here](Tutorial_visuomotor_adaptation_tasks.html#setting-it-in-the-teensy-gui)

## Running an optogenetics experiment
Please refer to [Tutorial visuomotor adaptation tasks](Tutorial_visuomotor_adaptation_tasks.html#run-a-session-with-optogenetics)

## Writing your own optogenetic stimulation protocol
WIP

## Adding session on GUI:
[Tutorial visuomotor adaptation tasks](#run-a-session-with-optogenetics)
Refer to the [Adding sessions on the GUI - Optogenetics](Tutorial_entering_sessions_on_gui.html#add-optogenetic-details-if-applicable-but-also-critical)