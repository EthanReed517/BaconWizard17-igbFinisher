'''
This module is used for common operations in processing as well as to set up file names.
'''


from datetime import datetime
from os import environ
from pathlib import Path

import alchemy
from arguments import args, application_path
import global_variables


def transparent_texture_names():
    '''This function is used to get a list of transparent textures and write their names to the temp file.'''
    transparent_textures = []
    # Get the list of transparent textures.
    textures_list_hexed = alchemy.get_texture_info(global_variables.TEMP_IGB_HEXED_PATH)
    for texture_dict in textures_list_hexed:
        if texture_dict['Format'] == 'IG_GFX_TEXTURE_FORMAT_RGBA_8888_32 (7)':
            transparent_textures.append(texture_dict['Name'].name)
    # Write the temp file.
    with open((global_variables.TEMP_TXT_PATH), 'w') as file:
        for transparent_texture_name in transparent_textures:
            file.write(f'{transparent_texture_name}\n')


def get_max_png8_size(asset_type, max_texture_size, settings_dict):
    '''This function determines if PNG8 or DXT1 should be used.'''
    if settings_dict['forced_texture_type'] == 'DXT1':
        return 'DXT1'
    elif settings_dict['forced_texture_type'] == 'PNG8':
        return 'PNG8'
    else:
        if asset_type in global_variables.AssetType2DPortraits:
            max_png8_size = 128
        elif asset_type in global_variables.AssetType2DBig:
            max_png8_size = 0
        else:
            max_png8_size = 256
        if max_texture_size > max_png8_size:
            return 'DXT1'
        else:
            return 'PNG8'


def set_up_file_name(settings_dict, game, has_cel, asset_type):
    '''This function is used to set up the output file name for the asset.'''
    # Always start with the character number except for HUDs.
    if asset_type == 'Conversation Portrait':
        output_file_name = f'hud_head_{settings_dict[f'{game}_num'][0:-2]}'
    else:
        output_file_name = settings_dict[f'{game}_num'][0:-2]
    # Add either the full number or XX to end the character number.
    if settings_dict[f'{game}_num_XX'] == True:
        output_file_name += 'XX'
    else:
        output_file_name += settings_dict[f'{game}_num'][-2:]
    # Add the descriptor only if needed.
    if not(settings_dict[f'{game}_special_name'] == 'NumberOnly'):
        output_file_name += ' ('
        if settings_dict[f'{game}_special_name'] is None:
            if not(asset_type == 'Conversation Portrait'):
                output_file_name += asset_type
        else:
            if asset_type == 'Mannequin':
                output_file_name += f'Mannequin - {settings_dict[f'{game}_special_name']}'
            elif asset_type == 'Conversation Portrait':
                output_file_name += f' ({settings_dict[f'{game}_special_name']}'
            else:
                output_file_name += settings_dict[f'{game}_special_name']
        # XML1/XML2 skins without cel shading need that descriptor.
        if ((asset_type == 'Skin') and (game in ['XML1', 'XML2']) and (has_cel == False)):
            output_file_name += ' - No Cel'
        output_file_name += ')'
    return output_file_name + '.igb'


def set_up_special_name(settings_dict, game, has_cel):
    '''This function is used to set up the output file name for any file that does not use a character number.'''
    if settings_dict[f'{game}_special_name'] is None:
        output_file_name = args.input_file_path.name
    else:
        output_file_name = settings_dict[f'{game}_special_name']
        if not(output_file_name.endswith('.igb')):
            output_file_name += '.igb'
    return output_file_name


def log_output(output_file_path):
    '''This function adds information to the log file.'''
    if args.logging:
        textures_list = alchemy.get_texture_info(output_file_path)
        geometry_list = alchemy.read_model_stats(output_file_path)
        with open(application_path / 'output.log', 'a') as file:
            file.write(f'{datetime.now().strftime('%Y-%m-%d-%H:%M:%S')}\n')
            file.write(f'    {output_file_path}\n')
            file.write('    Textures:\n')
            for texture_dict in textures_list:
                for key, value in texture_dict.items():
                    file.write(f'        {key}: {value}\n')
            file.write('    Geometry:\n')
            for geometry in geometry_list:
                file.write(f'        {geometry}\n')