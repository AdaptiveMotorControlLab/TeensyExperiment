import setuptools

setuptools.setup(
    name = "teensyexp",
    version = "0.0",
    author = "Gary Kane & Mathis Lab",
    author_email = "gkane@rowland.harvard.edu",
    description = "Simple GUI to run experiments controlled by Teensy & Arduino microcontrollers",
    url = "https://github.com/gkane26/teensy_experiment",
    python_requires = '>=3.5, <3.8',
    install_requires = ['numpy>=1.16.0', 'pyserial', 'mlagents-envs==0.14.0', 'opencv-python'],
    packages = setuptools.find_packages(),
    package_data = {'teensyexp' : ['cfg/*']},
    include_package_data = True,
    entry_points = {'console_scripts' : ['teensy_experiment=teensyexp.teensy_experiment:main']}
)
