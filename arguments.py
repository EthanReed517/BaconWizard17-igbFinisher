'''
This module is used to get the input arguments.
'''


import argparse
import sys
from pathlib import Path


application_path = Path(sys.executable if getattr(sys, 'frozen', False) else sys.argv[0]).resolve().parent
args = argparse.Namespace()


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


def _validate_folder(value):
    '''This function validates the output path detection folder path.'''
    path = Path(value).resolve()
    if not path.is_dir():
        raise argparse.ArgumentTypeError(f'The input value for the output path detection folder ({path}) does not exist.')
    return path


def parse_arguments():
    '''This function parses the arguments.'''
    # Set the default variables.
    default_settings_path = application_path / 'settings.ini'
    default_detection_folder = application_path / 'Output Path Detection'
    # Parse the arguments.
    parser = argparse.ArgumentParser()
    parser.add_argument(
        'input_file_path',
        type=_validate_input_path,
        help='Path to the igb file to be processed.'
    )
    parser.add_argument(
        '-s',
        '--settings-path',
        default=default_settings_path,
        type=_validate_settings_path,
        help=f'Path to the settings file (defaults to {application_path}\\settings.ini).'
    )
    parser.add_argument(
        '-f',
        '--output-path-detection-folder',
        type=_validate_folder,
        help=f'Path to a folder used for automatic output detection (defaults to {application_path}\\Output Path Detection).'
    )
    parser.add_argument(
        '-l',
        '--logging',
        action='store_true',
        help='Log output information about processed files.'
    )
    # -q and -d cannot be used together.
    verbosity_group = parser.add_mutually_exclusive_group()
    verbosity_group.add_argument(
        '-q',
        '--quiet-mode',
        action='store_true',
        help='Only output essential messages in simple text (used with UI).'
    )
    verbosity_group.add_argument(
        '-d',
        '--debug-mode',
        action='store_true',
        help='Run in debug mode.'
    )
    parser.parse_args(namespace=args)