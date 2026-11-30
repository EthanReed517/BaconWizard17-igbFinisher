'''
This module is used to get the settings from the settings.ini file.
'''


import argparse
from configparser import ConfigParser
import os.path
from pathlib import Path
import sys

import questions


GAMES_LIST = ['XML1', 'XML2', 'MUA1', 'MUA2']
CONSOLES_LIST = ['PC', 'Steam', 'GameCube', 'PS2', 'PS3', 'PSP', 'Wii', 'Xbox', 'Xbox 360']
BOOL_DICT = {'True': True, 'False': False}
ASSET_TYPE_LIST = ['Skin', 'Mannequin', '3D Head', 'Conversation Portrait', 'Character Select Portrait', 'Power Icons', 'Comic Cover', 'Concept Art', 'Loading Screen', 'Other']


def process_arguments(application_path):
    '''This function processes the arguments.'''
    # Create an argument parser.
    parser = argparse.ArgumentParser()
    parser.add_argument('input_file_path')
    parser.add_argument('-s', '--settings')
    args = parser.parse_args()
    # Validate the input file path.
    try:
        input_file_path = Path(args.input_file_path)
        if not(input_file_path.exists()):
            questions.print_error(f'The input file ({args.input_file_path}) does not exist.', system_exit = True)
        elif not(input_file_path.suffix == '.igb'):
            questions.print_error(f'The input file ({args.input_file_path}) is not a .igb file.', system_exit = True)
    except Exception as e:
        questions.print_error(f'The input file ({args.input_file_path}) could not be processed as a path.', error_text = e, system_exit = True)
    # Validate the settings path.
    try:
        args.settings_file_path
        try:
            settings_file_path = Path(args.settings_file_path)
            if not(settings_file_path.exists()):
                questions.print_error(f'The input settings file ({args.settings_file_path}) does not exist.', system_exit = True)
        except Exception as e:
            questions.print_error(f'The input settings file ({args.settings_file_path}) could not be processed as a path.', error_text = e, system_exit = True)
    except AttributeError:
        settings_file_path = application_path / 'settings.ini'
    except Exception as e:
        questions.print_error(f'An unexpected error occurred when attempting to parse the argument for the settings file path.', error_text = e, contact_creator = True, system_exit = True)
    return input_file_path, settings_file_path


def verify_settings_existence(settings_file_path):
    '''This function determines if the settings.ini file exists.'''
    if not(settings_file_path.exists()):
        questions.print_error(f'{settings_file_path} does not exist. Restore the file and try again.', system_exit = True)


def read_confirm_settings_structure(settings_file_path):
    '''This function reads the settings file and verifies its integrity. It does not pull or verify values.'''
    config = ConfigParser()
    # Read the settings file.
    try:
        config.read(settings_file_path)
    except Exception as e:
        questions.print_error(f'Failed to open settings.ini. Address the error and try again.', error_text = e, system_exit = True)
    # Set up the disctionary of sections and keys.
    section_key_dict = {
        'CHARACTER': ['XML1_num', 'XML2_num', 'MUA1_num', 'MUA2_num', 'XML1_path', 'XML2_path', 'MUA1_path', 'MUA2_path'],
        'ASSET': ['XML1_num_xx', 'XML2_num_XX', 'MUA1_num_XX', 'MUA2_num_XX', 'XML1_special_name', 'XML2_special_name', 'MUA1_special_name', 'MUA2_special_name'],
        'CONSOLES': CONSOLES_LIST,
        'SETTINGS': ['big_texture', 'secondary_skin', 'untextured_okay', 'generate_collision', 'igBlend_to_igAlpha_transparency', 'skip_subfolder', 'force_adv_tex_folders', 'advanced_texture_ini', 'forced_asset_type']
    }
    # Loop through the sections (the sections of the ini file are the keys of the dictionary, and the keys of the ini file make up a list that's the value of the dictionary).
    for section, key_list in section_key_dict.items():
        try:
            config[section]
            try:
                for key in key_list:
                    # Attempt to access the value.
                    config[section][key.replace(' ', '_')]
            except Exception as e:
                questions.print_error(f'Error when accessing key {e} in section \'{section}\' of settings.ini.', system_exit = True)
        except Exception as e:
            questions.print_error(f'Error when accessing section {e} in settings.ini.', system_exit = True)
    return config


def skin_number_getter(config, game):
    '''This function is used to get skin numbers from the settings.'''
    # Get the number from the settings.
    game_number = config['CHARACTER'][f'{game}_num']
    if game_number == 'Ask':
        game_number = questions.text_input(f'What is the skin number for {game}?', validator = questions.skin_number_validator)
    elif game_number == 'None':
        game_number = None
    else:
        # Validate the number.
        if ((len(game_number) == 4) or (len(game_number) == 5)):
            if game_number.isnumeric():
                if not((int(game_number[0:-2]) >= 0) and (int(game_number[0:-2]) <= 255)):
                    questions.print_error(f'The first {len(game_number) - 2} digits of the skin number for {game} ("{game}_num" in settings.ini) are not between 00 and 255.', system_exit = True)
            else:
                questions.print_error(f'The skin number for {game} ("{game}_num" in settings.ini) is not a number.', system_exit = True)
        else:
            questions.print_error(f'The skin number for {game} ("{game}_num" in settings.ini) is not the correct length (4 or 5 digits).', system_exit = True)
    return game_number


def game_path_getter(config, game):
    '''This function is used to get game paths from the settings.'''
    # Get the number from the settings.
    game_path = config['CHARACTER'][f'{game}_path']
    if game_path == 'Ask':
        game_path = questions.path_input(f'What path should be used for {game}?', validator = questions.path_validator)
    elif game_path == 'Detect':
        pass
    elif game_path == 'None':
        game_path = None
    else:
        try:
            # Check if the string is a path
            game_path = Path(game_path)
            # If there are no issues in the previous step, then this can be converted to a path. Check if the path exists.
            if not(game_path.exists()):
                questions.print_error(f'The path entered for {game}, {game_path}, ("{game}_path" in settings.ini) does not exist.', system_exit = True)
        except Exception as e:
            questions.print_error(f'The path entered for {game}, {game_path}, ("{game}_path" in settings.ini) is not a recognized value.', error_text = e, system_exit = True)
    return game_path


def get_true_false_ask_setting(config, section, key, setting_name, question_string, default_setting):
    '''This function is used to get the value from a settings whose options are True, False, and Ask.'''
    setting_value = config[section][key]
    if setting_value in ['True', 'False']:
        setting_value = BOOL_DICT[setting_value]
    elif setting_value == 'Ask':
        setting_value = questions.confirm(question_string, default_choice = default_setting)
    else:
        questions.print_error(f'The value for {setting_name} ("{key}" in settings.ini) is not a recognized value.', system_exit = True)
    return setting_value


def get_game_special_name(config, game):
    '''This function is used to get a game's special asset name from the settings.'''
    # Get the special name from the settings.
    game_special_name = config['ASSET'][f'{game}_special_name']
    if game_special_name == "None":
        game_special_name = None
    elif game_special_name == "Ask":
        game_special_name = questions.text_input(f'What is the special name for {game}?', validator = questions.validate_file_name_no_ext)
    elif game_special_name == "NumberOnly":
        pass
    else:
        # Some other value is present. Assume that this is the special name.
        if (('/' in game_special_name) or ('\\' in game_special_name)):
            questions.print_error(f'The value for the special name for {game} ("{game}_special_name" in settings.ini) includes a slash. The value should be a name, not a path.', system_exit = True)
        elif game_special_name.endswith('.igb'):
            questions.print_error(f'The value for the special name for {game} ("{game}_special_name" in settings.ini) includes a file extension. The value should not have a file extension.', system_exit = True)
        else:
            pass
    return game_special_name


def get_advanced_texture_ini_path(config):
    '''This function is used to get the Advanced Texture ini setting.'''
    # Get the setting value.
    setting_value = config['SETTINGS']['advanced_texture_ini']
    if setting_value == 'None':
        setting_value = None
    elif setting_value == 'Ask':
        setting_value = questions.path_input('What is the path to the ini file for advanced textures?', validator = questions.path_validator)
    else:
        # The setting is either a path or not an allowed value.
        try:
            # Check if the string can be made a path.
            setting_value = Path(setting_value)
            if not(setting_value.exists()):
                questions.print_error('The value for the advanced texture ini path ("advanced_texture_ini" in settings.ini) does not exist.', system_exit = True)
        except:
            questions.print_error('The value for the advanced texture ini path ("advanced_texture_ini" in settings.ini) is not a recognized value.', system_exit = True)
    return setting_value


def get_forced_asset_type(config):
    '''This function is used to get a forced asset type.'''
    # Get the setting value.
    setting_value = config['SETTINGS']['forced_asset_type']
    if setting_value == 'None':
        setting_value = None
    elif setting_value == 'Ask':
        setting_value = questions.select(f'What asset type should the file be forced to?', ASSET_TYPE_LIST)
    else:
        # The setting is either an asset type or not an allowed value.
        if not(setting_value in ASSET_TYPE_LIST):
            questions.print_error('The value for the forced asset type ("forced_asset_type" in settings.ini) is not a recognized value.', system_exit = True)
    return setting_value


def get_debug_status(settings_dict, config):
    '''This function is used to get the debug status.'''
    # Try to get the debug status.
    try:
        setting_value = config['SETTINGS']['debug_mode']
        settings_dict['debug_mode'] = BOOL_DICT[setting_value]
    except:
        pass
    return settings_dict


def get_game_specific_settings(settings_dict, config):
    '''This function gets the game-specific settings.'''
    # Loop through the games in the series.
    for game in GAMES_LIST:
        game_number = skin_number_getter(config, game)
        # Check if a number was set for this game.
        if game_number is None:
            game_path = None
            game_num_XX = True
            game_special_name = None
        else:
            # Get the path for this game.
            game_path = game_path_getter(config, game)
            if game_path is None:
                game_num_XX = True
                game_special_name = None
            else:
                game_num_XX = get_true_false_ask_setting(config, 'ASSET', f'{game}_num_XX', f'the numbering convention for {game}', 'Should the number in the file name end in XX?', True)
                game_special_name = get_game_special_name(config, game)
        # Write the game-specific settings.
        settings_dict[f'{game}_num'] = game_number
        settings_dict[f'{game}_path'] = game_path
        settings_dict[f'{game}_num_XX'] = game_num_XX
        settings_dict[f'{game}_special_name'] = game_special_name
    return settings_dict


def get_console_specific_settings(settings_dict, config):
    '''This function gets the console-specific settings.'''
    for console in CONSOLES_LIST:
        console_status = get_true_false_ask_setting(config, 'CONSOLES', console.replace(' ', '_'), f'if assets should be exported for {console}', f'Should assets be exported for {console}?', True)
        settings_dict[console.replace(' ', '_')] = console_status
    return settings_dict


def GetRemainingSettings(settings_dict, config):
    '''This function gets the remaining settings.'''
    # Get the settings that can be True, False, or Ask
    settings_dict['big_texture'] = get_true_false_ask_setting(config, 'SETTINGS', 'big_texture', 'if assets with textures over 256x256 should retain the default size for weaker consoles', 'Should assets with textures over 256x256 be kept at their original size on weaker consoles?', False)
    settings_dict['secondary_skin'] = get_true_false_ask_setting(config, 'SETTINGS', 'secondary_skin', 'if this is a secondary skin', 'Is this a secondary skin?', False)
    settings_dict['untextured_okay'] = get_true_false_ask_setting(config, 'SETTINGS', 'untextured_okay', 'if it\'s okay for 3D assets to lack textures', 'Is it okay if 3D assets lack textures?', False)
    settings_dict['generate_collision'] = get_true_false_ask_setting(config, 'SETTINGS', 'generate_collision', 'if collision should be generated for Other models', 'Should collision be generated for Other models?', False)
    settings_dict['igBlend_to_igAlpha_transparency'] = get_true_false_ask_setting(config, 'SETTINGS', 'igBlend_to_igAlpha_transparency', 'if igBlendStateAttr/igBlendFunctionAttr attributes should be converted to igAlphaStateAttr/igAlphaFunctionAttr attributes in transparent models', 'Should igBlendStateAttr/igBlendFunctionAttr attributes be converted to igAlphaStateAttr/igAlphaFunctionAttr attributes in transparent models?', False)
    settings_dict['skip_subfolder'] = get_true_false_ask_setting(config, 'SETTINGS', 'skip_subfolder', 'if subfolders should be skipped for the resulting model', 'Should subfolders be skipped for the resulting model?', False)
    settings_dict['force_adv_tex_folders'] = get_true_false_ask_setting(config, 'SETTINGS', 'force_adv_tex_folders', 'if the advanced texture folder structure should be forced', 'For the advanced texture folder structure?', False)
    settings_dict['advanced_texture_ini'] = get_advanced_texture_ini_path(config)
    settings_dict['forced_asset_type'] = get_forced_asset_type(config)
    return settings_dict


def get_settings(settings_file_path, config):
    '''This function gets all of the settings from the config file or user.'''
    # Initialize a dictionary to store the settings.
    settings_dict = {}
    settings_dict = get_game_specific_settings(settings_dict, config)
    settings_dict = get_console_specific_settings(settings_dict, config)
    settings_dict = GetRemainingSettings(settings_dict, config)
    # Set a temporary variable for the debug mode.
    settings_dict = get_debug_status(settings_dict, config)
    return settings_dict


def parse_settings(settings_file_path):
    '''This function gets the settings for the program.'''
    verify_settings_existence(settings_file_path)
    config = read_confirm_settings_structure(settings_file_path)
    settings_dict = get_settings(settings_file_path, config)
    # Determine if it's necessary to print the debug information.
    if settings_dict.get('debug_mode', False) == True:
        questions.print_plain('\n\nDebug information from settings.py:')
        questions.print_debug('settings_dict', settings_dict)
        questions.print_plain('\n\n')
    return settings_dict