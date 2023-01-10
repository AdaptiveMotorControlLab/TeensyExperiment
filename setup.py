import setuptools

setuptools.setup(
    name = "teensyexp",
    version = "0.0",
    author = "Gary Kane & Mathis Lab",
    author_email = "mathis@rowland.harvard.edu",
    description = "Simple GUI to run experiments controlled by Teensy & Arduino microcontrollers",
    url = "https://github.com/AdaptiveMotorControlLab/TeensyExperiment",
    python_requires = '>=3.5, <3.11',
    install_requires = [
    'numpy>=1.16.0',
    'ruamel.yaml>=0.15.0',
    'pyserial',
    'mlagents-envs==0.14.0',
    'opencv-python',
    'protobuf==3.19'],
    extras_require={
        "docs": ["numpydoc", "jupyter-book","ghp-import"],
    },
    packages = setuptools.find_packages(),
    package_data = {'teensyexp' : ['cfg/*']},
    include_package_data = True,
    entry_points = {'console_scripts' : ['teensy_experiment=teensyexp.teensy_experiment:main']}
)
