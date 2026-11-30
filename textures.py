'''
This module is used to recognize information about the model's textures.
'''


from pathlib import Path

from natsort import os_sorted

import alchemy
import basic_xml_ops
import questions
import settings


def get_texture_type(textures_list, settings_dict, asset_type, input_file_path):
    '''This function is used to get the texture type.'''
    # Check if there are any textures.
    if len(textures_list) == 0:
        if asset_type in ['Skin', 'Mannequin', '3D Head', 'Other']:
            if settings_dict['untextured_okay'] == True:
                texture_type = 'None'
            else:
                questions.print_error(f'{input_file_path.name} model has no textures. The settings have been configured to not allow models without textures.', system_exit = True)
        else:
            questions.print_error(f'{input_file_path.name} model has no textures. Models of asset type {asset_type} must always have textures.', system_exit = True)
    else:
        # Only 3D assets allow more than 1 texture.
        if len(textures_list) > 1:
            if not(asset_type in ['Skin', 'Mannequin', '3D Head', 'Other']):
                questions.print_error(f'{input_file_path.name} model has more than 1 texture. Models of type {asset_type} must always have 1 texture.', system_exit = True)
        # Assume that the texture type will be opaque.
        texture_type = 'Opaque'
        # Get the texture format.
        for texture_dict in textures_list:
            if texture_dict['Format'] == 'IG_GFX_TEXTURE_FORMAT_RGB_888_24 (5)':
                pass
            elif texture_dict['Format'] == 'IG_GFX_TEXTURE_FORMAT_RGBA_8888_32 (7)':
                texture_type = 'Transparent'
            else:
                questions.print_error(f'Texture {texture_dict['Name']} uses format {texture_dict['Format']}, which is not supported. The supported texture formats are IG_GFX_TEXTURE_FORMAT_RGB_888_24 (5) (for opaque textures) or IG_GFX_TEXTURE_FORMAT_RGBA_8888_32 (7) (for textures with transparency).', system_exit = True)
    if texture_type == 'None':
        questions.print_success(f'{input_file_path.name} has no textures.')
    elif texture_type == 'Opaque':
        questions.print_success(f'{input_file_path.name} has only opaque textures.')
    else:
        questions.print_success(f'{input_file_path.name} has at least one transparent texture.')
    return texture_type


def get_max_texture_size(textures_list):
    '''This function is used to get the max texture size.'''
    # Start with the max size at 0.
    max_texture_size = 0
    # Set the max size to the largest width or height.
    for texture_dict in textures_list:
        if texture_dict['Width'] > max_texture_size:
            max_texture_size = texture_dict['Width']
        if texture_dict['Height'] > max_texture_size:
            max_texture_size = texture_dict['Height']
    return max_texture_size


def folder_detection(textures_list, settings_dict, application_path, asset_type):
    '''This function is used to check the texture path for folder detection.'''
    # Assume that detection is not needed.
    need_to_detect = False
    for game in settings.GAMES_LIST:
        if settings_dict[f'{game}_path'] == 'Detect':
            need_to_detect = True
        # Determine if it's necessary to detect.
        if need_to_detect == True:
            detectable_textures_list = []
            # Anything to do with environment maps should be ignored for detection.
            for texture_dict in textures_list:
                if not(texture_dict['Name'] == Path('sphereImage')):
                    if not(texture_dict['Type'] in ['CubeNEG_X', 'CubePOS_X', 'CubeNEG_Y', 'CubePOS_Y', 'CubeNEG_Z', 'CubePOS_Z']):
                        detectable_textures_list.append(texture_dict)
            # Check if any textures were found.
            if detectable_textures_list == []:
                questions.print_error(f'The output path for {game} is set up for folder detection in the settings, but the model has no textures available for detection.', system_exit = True)
            # Get a list of unique texture folders.
            texture_folders_list = []
            for texture_dict in detectable_textures_list:
                if not(texture_dict['Name'].parent in texture_folders_list):
                    texture_folders_list.append(texture_dict['Name'].parent)
            # Determine how many folders were found.
            if len(texture_folders_list) > 1:
                questions.print_warning(f'The output path for {game} is set up for folder detection in the settings, but the model uses multiple texture folders.', skip_pause = True)
                # Can't use windows path types to pick a folder; start a list that will hold them as strings.
                texture_folders_list_str = []
                for texture_folder in texture_folders_list:
                    texture_folders_list_str.append(str(texture_folder))
                texture_folder_choice = Path(questions.select('Select which texture folder to use for detection.', os_sorted(texture_folders_list_str)))
            else:
                texture_folder_choice = texture_folders_list[0]
            # Print an error if the texture path is not long enough.
            if len(texture_folder_choice.parts) < 4:
                questions.print_error('The chosen texture path is not long enough. For folder detection, the texture needs to be within at least 3 subfolders. Example:\n...\\Cyclops\\Skins\\90s\\12301.png', system_exit = True)
            # Get the character and sub-folder from the texture folder.
            character = texture_folder_choice.parts[-3]
            asset_type_folder = texture_folder_choice.parts[-2]
            sub_folder = texture_folder_choice.parts[-1]
            if settings_dict[f'{game}_path'] == 'Detect':
                settings_dict[f'{game}_path'] = basic_xml_ops.get_output_path(game, application_path, character, asset_type_folder, sub_folder, asset_type, settings_dict)
    return settings_dict


def get_hex_out_list(settings_dict, asset_type, textures_list):
    '''This function is used to set the list of hex editing values and also get the output file names for 2D assets.'''
    # Initialize a list of things to hex out.
    hex_out_list = []
    # Most 2D assets get their file name from the texture name.
    if asset_type in ['Conversation Portrait', 'Character Select Portrait', 'Power Icons', 'Comic Cover', 'Concept Art', 'Loading Screen']:
        texture_name = textures_list[0]['Name'].stem
        # Filter by asset type.
        if asset_type in ['Conversation Portrait', 'Character Select Portrait']:
            # Set up a dictionary to match the prefixes to descriptors; prefixes are hex edited, descriptors are added as special names.
            descriptor_dict = {'b': 'Hero', 'g': 'Villain - Green Outline', 'r': 'Villain', 'ng': 'Next-Gen Style', 'x1c': 'XML1', 'x2c': 'XML2'}
            for prefix in descriptor_dict.keys():
                if texture_name.startswith(f'{prefix}_'):
                    hex_out_list.append([str(textures_list[0]['Name']), str(textures_list[0]['Name']).replace(texture_name, texture_name[(len(prefix) + 1):])])
                    for game in settings.GAMES_LIST:
                        if settings_dict[f'{game}_special_name'] is None:
                            settings_dict[f'{game}_special_name'] = descriptor_dict[prefix]
                    # A CSP will only be used with XML1 or XML2; filter game by prefix.
                    if asset_type == 'Character Select Portrait':
                        game_to_skip_dict = {'x1c': 'XML2', 'x2c': 'XML1'}
                        settings_dict[f'{game_to_skip_dict[prefix]}_num'] = None
                        settings_dict[f'{game_to_skip_dict[prefix]}_path'] = None
        elif asset_type == 'Power Icons':
            texture_prefix = texture_name.split('_')[0]
            for game in settings.GAMES_LIST:
                if game == texture_prefix:
                    if settings_dict[f'{game}_special_name'] is None:
                        settings_dict[f'{game}_special_name'] = texture_name[5:]
                        hex_out_list.append([str(textures_list[0]['Name']), str(textures_list[0]['Name']).replace(texture_name, texture_name[5:])])
                        if asset_type == 'Power Icons':
                            # icons2 files are only used on specific consoles.
                            if 'icons2' in texture_name:
                                settings_dict['GameCube'] = False
                                settings_dict['PS2'] = False
                                settings_dict['PSP'] = False
                else:
                    # Skip any games that this icon file is not used with.
                    settings_dict[f'{game}_num'] = None
                    settings_dict[f'{game}_path'] = None
        elif asset_type == 'Comic Cover':
            texture_prefix = texture_name.split('_')[0]
            # Set the game and naming based on the prefix.
            if texture_prefix == 'XML1':
                settings_dict['XML2_num'] = None
                settings_dict['XML2_path'] = None
                settings_dict['MUA1_num'] = None
                settings_dict['MUA1_path'] = None
                if settings_dict['XML1_special_name'] is None:
                    settings_dict['XML1_special_name'] = ('_').join(texture_name.split('_')[1:])
            elif texture_prefix == 'XML2':
                # XML2 is used with all versions of XML2 except for PSP.
                settings_dict['XML1_num'] = None
                settings_dict['XML1_path'] = None
                settings_dict['MUA1_num'] = None
                settings_dict['MUA1_path'] = None
                settings_dict['PSP'] = False
                if settings_dict['XML2_special_name'] is None:
                    settings_dict['XML2_special_name'] = ('_').join(texture_name.split('_')[1:])
            elif texture_prefix == 'XML2-PSP':
                settings_dict['XML1_num'] = None
                settings_dict['XML1_path'] = None
                settings_dict['MUA1_num'] = None
                settings_dict['MUA1_path'] = None
                settings_dict['GameCube'] = False
                settings_dict['PS2'] = False
                settings_dict['PC'] = False
                settings_dict['Xbox'] = False
                if settings_dict['XML2_special_name'] is None:
                    settings_dict['XML2_special_name'] = ('_').join(texture_name.split('_')[1:])
            elif texture_prefix == 'MUA1-LG':
                # Last-gen and next-gen MUA1 are unique.
                settings_dict['XML1_num'] = None
                settings_dict['XML1_path'] = None
                settings_dict['XML2_num'] = None
                settings_dict['XML2_path'] = None
                settings_dict['PC'] = False
                settings_dict['Steam'] = False
                settings_dict['PS3'] = False
                settings_dict['Xbox_360'] = False
                if settings_dict['MUA1_special_name'] is None:
                    settings_dict['MUA1_special_name'] = ('_').join(texture_name.split('_')[1:])
            else:
                # Last-gen and next-gen MUA1 are unique.
                settings_dict['XML1_num'] = None
                settings_dict['XML1_path'] = None
                settings_dict['XML2_num'] = None
                settings_dict['XML2_path'] = None
                settings_dict['PS2'] = False
                settings_dict['PSP'] = False
                settings_dict['Wii'] = False
                settings_dict['Xbox'] = False
                if settings_dict['MUA1_special_name'] is None:
                    settings_dict['MUA1_special_name'] = ('_').join(texture_name.split('_')[1:])
            # Always disable MUA2 because it doesn't use comic covers.
            settings_dict['MUA2_num'] = None
            settings_dict['MUA2_path'] = None
            # Add the hex editing information.
            hex_out_list.append([str(textures_list[0]['Name']), str(textures_list[0]['Name']).replace(texture_name, ('_').join(texture_name.split('_')[1:]))])
        else:
            # This is an asset that has game-specific aspect ratios (loading screen or concept art).
            prefix = texture_name.split('_')[0]
            if prefix == '4-3':
                # This is a 4:3 texture. Skip processing for PSP, MUA1, and MUA2.
                settings_dict['PSP'] = False
                settings_dict['MUA1_num'] = None
                settings_dict['MUA2_num'] = None
                settings_dict['MUA1_path'] = None
                settings_dict['MUA2_path'] = None
            elif prefix == '16-9-P':
                # This is a 16:9 XML2 PSP loading screen texture. Skip processing for all games except for XML2.
                settings_dict['XML1_num'] = None
                settings_dict['XML1_path'] = None
                settings_dict['MUA1_num'] = None
                settings_dict['MUA1_path'] = None
                settings_dict['MUA2_num'] = None
                settings_dict['MUA2_path'] = None
                # Skip processing for non-PSP consoles.
                settings_dict['GameCube'] = False
                settings_dict['PS2'] = False
                settings_dict['PC'] = False
                settings_dict['Xbox'] = False
            elif prefix == '16-9-N':
                # This is a 16-9 next-gen texture. Skip processing for all games except for MUA1.
                settings_dict['XML1_num'] = None
                settings_dict['XML1_path'] = None
                settings_dict['XML2_num'] = None
                settings_dict['XML2_path'] = None
                settings_dict['MUA2_num'] = None
                settings_dict['MUA2_path'] = None
                # Skip processing for last-gen consoles.
                settings_dict['PS2'] = False
                settings_dict['PSP'] = False
                settings_dict['Wii'] = False
                settings_dict['Xbox'] = False
            elif prefix == '16-9-L':
                # This is a last-gen texture. Skip processing for XML1.
                settings_dict['XML1_num'] = None
                settings_dict['XML1_path'] = None
                if asset_type == 'Loading Screen':
                    # Skip processing for all of XML2.
                    settings_dict['XML2_num'] = None
                    settings_dict['XML2_path'] = None
                else:
                    # Skip processing for non-PSP XML2 consoles.
                    settings_dict['GameCube'] = False
                    settings_dict['PS2'] = 'MUA'
                    settings_dict['PC'] = False
                    settings_dict['Xbox'] = 'MUA1'
                # Skip processing for next-gen consoles.
                settings_dict['PC'] = False
                settings_dict['Steam'] = False
                settings_dict['PS3'] = False
                settings_dict['Xbox_360'] = False
            # Concept art is not used in MUA2.
            if asset_type == 'Concept Art':
                settings_dict['MUA2_num'] = None
                settings_dict['MUA2_path'] = None
                # Set up remaining info for concept art.
                for game in settings.GAMES_LIST:
                    if settings_dict[f'{game}_special_name'] is None:
                        settings_dict[f'{game}_special_name'] = texture_name
                hex_out_list.append([str(textures_list[0]['Name']), str(textures_list[0]['Name']).replace(texture_name, ('_').join(texture_name.split('_')[1:]))])
            else:
                # Set up the remaining infor for loading screens.
                if texture_name.split('_')[1] == 'v':
                    # Villain loading screens are a custom descriptor that I use.
                    for game in settings.GAMES_LIST:
                        if settings_dict[f'{game}_special_name'] is None:
                            settings_dict[f'{game}_special_name'] = 'Villain'
                    hex_out_list.append([str(textures_list[0]['Name']), str(textures_list[0]['Name']).replace(texture_name, ('_').join(texture_name.split('_')[2:]))])
                else:
                    hex_out_list.append([str(textures_list[0]['Name']), str(textures_list[0]['Name']).replace(texture_name, ('_').join(texture_name.split('_')[1:]))])
    return settings_dict, hex_out_list


def get_environment_type(textures_list, settings_dict, asset_type, hex_out_list, input_file_path, texture_type):
    '''This function is used to determine the environment map type.'''
    # Set the size based on the size of the biggest environment map.
    env_size = 0
    for texture_dict in textures_list:
        if str(texture_dict['Name']) == 'sphereImage':
            if max(texture_dict['Width'], texture_dict['Height']) > env_size:
                env_size = max(texture_dict['Width'], texture_dict['Height'])
    if env_size > 0:
        # Only 3D assets can use environment maps.
        if not(asset_type in ['Skin', 'Mannequin', '3D Head', 'Other']):
            questions.print_error(f'Environment maps were found in {input_file_path.name}, but assets of type {asset_type} cannot have environment maps.', system_exit = True)
        # If this is a PC size, set the size to 128 (standard size for PC).
        if env_size > 32:
            env_size = 128
        # Update the texture format.
        texture_type += f' Env{str(env_size)}'
        questions.print_success('Detected environment maps.')
        # Match the size to the elements to remove in the replace list.
        size_match_dict = {'8': 'XS', '16': 'S', '32': 'M', '128': 'L'}
        size_suffix = size_match_dict[str(env_size)]
        # Add the textures to the hex out list.
        hex_out_list.extend([[f'_{size_suffix}_LF.png.cube', '_LF.png.cube'], [f'_{size_suffix}_RT.png.cube', '_RT.png.cube'], [f'_{size_suffix}_FR.png.cube', '_FR.png.cube'], [f'_{size_suffix}_BK.png.cube', '_BK.png.cube'], [f'_{size_suffix}_DN.png.cube', '_DN.png.cube'], [f'_{size_suffix}_UP.png.cube', '_UP.png.cube']])
    # Return the updated settings dictionary and hex out list.
    return settings_dict, hex_out_list, texture_type


def get_texture_info(application_path, input_file_path, settings_dict, asset_type):
    '''This function is used to get the texture information from the model.'''
    textures_list = alchemy.get_texture_info(input_file_path)
    texture_type = get_texture_type(textures_list, settings_dict, asset_type, input_file_path)
    max_texture_size = get_max_texture_size(textures_list)
    settings_dict = folder_detection(textures_list, settings_dict, application_path, asset_type)
    settings_dict, hex_out_list = get_hex_out_list(settings_dict, asset_type, textures_list)
    settings_dict, hex_out_list, texture_type = get_environment_type(textures_list, settings_dict, asset_type, hex_out_list, input_file_path, texture_type)
    # Build a dictionary of texture info.
    texture_info_dict = {'texture_type': texture_type, 'max_texture_size': max_texture_size, 'textures_list': textures_list}
    # Determine if it's necessary to print the debug information.
    if settings_dict.get('debug_mode', False) == True:
        questions.print_plain('\n\nDebug information from textures.py:')
        questions.print_debug('texture_type', texture_type)
        questions.print_debug('max_texture_size', max_texture_size)
        questions.print_debug('textures_list', textures_list)
        questions.print_debug('settings_dict', settings_dict)
        questions.print_plain('\n\n')
    return settings_dict, hex_out_list, texture_info_dict