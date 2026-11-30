'''
This module is used to get the input arguments.
'''


import argparse
import sys
from pathlib import Path


def _get_application_path():
    '''This function gets the application path to check if it's running as a .exe or .py.'''
    if getattr(sys, 'frozen', False):
        # There is a frozen attribute, so this is running as the compiled exe.
        return Path(sys.executable).resolve().parent
    else:
        return Path(sys.argv[0]).resolve().parent


def _validate_input_path(value):
    '''This function validates the input path.'''
    path = Path(value).resolve()
    if not path.is_file():
        raise argparse.ArgumentTypeError(f'The input file ({path}) does not exist.')
    if path.suffix.lower() != '.igb':
        raise argparse.ArgumentTypeError(f'The input file ({path}) is not a .igb file.')
    return path

def _validate_settings_path(value):
    '''This function validates the settings file path.'''
    path = Path(value).resolve()
    if not path.is_file():
        raise argparse.ArgumentTypeError(f'The input settings file ({path}) does not exist.')
    if path.suffix.lower() != '.ini':
        raise argparse.ArgumentTypeError(f'The input settings file ({path}) is not a .ini file.')
    return path

def _parse_arguments(application_path):
    '''This function parses the arguments.'''
    # Set the default variables.
    default_settings_path = application_path / 'settings.ini'
    # Parse the arguments.
    parser = argparse.ArgumentParser()
    parser.add_argument(
        'input_file_path',
        type=_validate_input_path,
        help='Path to the igb file to be processed.'
    )
    parser.add_argument(
        '-s',
        '--settings_path',
        default=default_settings_path,
        type=_validate_settings_path,
        help=f'Path to the settings file (defaults to {application_path}\\settings.ini).'
    )
    return parser.parse_args()


application_path = _get_application_path()
args = _parse_arguments(application_path)