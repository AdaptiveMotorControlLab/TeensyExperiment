import setuptools

setuptools.setup(
    name = "teensyexp",
    version = "1.0",
    author = "Gary Kane & Mathis Lab",
    author_email = "gkane@rowland.harvard.edu",
    description = "Simple GUI to run experiments controlled by Teensy & Arduino microcontrollers",
    url = "https://github.com/gkane26/teensy_experiment",
    install_requires = ['numpy>=1.16.0', 'pyserial'],
    packages = setuptools.find_packages(),
    package_data = {'teensy_exp' : ['cfg/*']},
    include_package_data = True
)
