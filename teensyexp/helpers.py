import os
import sys


def check_paths():
    ### check if default path exists
    if not os.path.isdir(get_default_path()):
        os.mkdir(get_default_path())
    if not os.path.isdir(os.path.dirname(get_setup_file_name(''))):
        os.mkdir(os.path.normpath(get_default_path() + '/cfg'))


def get_default_path():
    if sys.platform in ["linux", "darwin"]:
        home_folder = os.environ['HOME']
    else:
        home_folder = os.environ['USERPROFILE']
    return os.path.normpath(home_folder + '/Documents/teensyexp')


def get_setup_file_name(name=''):
    return os.path.normpath(get_default_path() + '/cfg/' + name + '.json')


def get_setup_list():
    cfg_files = os.listdir(os.path.dirname(get_setup_file_name()))
    return [os.path.splitext(f)[0] for f in os.listdir(os.path.dirname(get_setup_file_name()))]
