'''
This module is used for common operations in processing as well as to set up file names.
'''


from os import environ
from pathlib import Path

import alchemy
from arguments import args


def transparent_texture_names(temp_file_hexed_path):
    '''This function is used to get a list of transparent textures and write their names to the temp file.'''
    transparent_textures = []
    # Get the list of transparent textures.
    textures_list_hexed = alchemy.get_texture_info(temp_file_hexed_path)
    for texture_dict in textures_list_hexed:
        if texture_dict['Format'] == 'IG_GFX_TEXTURE_FORMAT_RGBA_8888_32 (7)':
            transparent_textures.append(texture_dict['Name'].name)
    # Write the temp file.
    with open((Path(environ['temp']) / 'temp.txt'), 'w') as file:
        for transparent_texture_name in transparent_textures:
            file.write(f'{transparent_texture_name}\n')


def set_up_skin_name(settings_dict, game, has_cel):
    '''This function is used to set up the skin's output file name.'''
    output_file_name = settings_dict[f'{game}_num'][0:-2]
    if settings_dict[f'{game}_num_XX'] == True:
        output_file_name += 'XX'
    else:
        output_file_name += settings_dict[f'{game}_num'][-2:]
    # Add the descriptor only if needed.
    if not(settings_dict[f'{game}_special_name'] == 'NumberOnly'):
        output_file_name += ' ('
        if settings_dict[f'{game}_special_name'] is None:
            output_file_name += 'Skin'
        else:
            output_file_name += settings_dict[f'{game}_special_name']
        # XML1/XML2 skins without cel shading need that descriptor.
        if ((game in ['XML1', 'XML2']) and (has_cel == False)):
            output_file_name += ' - No Cel'
        output_file_name += ')'
    output_file_name += '.igb'
    return output_file_name


def set_up_mannequin_name(settings_dict, game, has_cel):
    '''This function is used to set up the mannequin's output file name.'''
    output_file_name = settings_dict[f'{game}_num'][0:-2]
    if settings_dict[f'{game}_num_XX'] == True:
        output_file_name += 'XX'
    else:
        output_file_name += settings_dict[f'{game}_num'][-2:]
    # Add the descriptor only if needed.
    if not(settings_dict[f'{game}_special_name'] == 'NumberOnly'):
        output_file_name += ' ('
        if settings_dict[f'{game}_special_name'] is None:
            output_file_name += 'Mannequin'
        else:
            output_file_name += f'Mannequin - {settings_dict[f'{game}_special_name']}'
        output_file_name += ')'
    output_file_name += '.igb'
    return output_file_name


def set_up_3d_head_name(settings_dict, game, has_cel):
    '''This function is used to set up the 3D head's output file name.'''
    output_file_name = settings_dict[f'{game}_num'][0:-2]
    if settings_dict[f'{game}_num_XX'] == True:
        output_file_name += 'XX'
    else:
        output_file_name += settings_dict[f'{game}_num'][-2:]
    # Add the descriptor only if needed.
    if not(settings_dict[f'{game}_special_name'] == 'NumberOnly'):
        output_file_name += ' ('
        if settings_dict[f'{game}_special_name'] is None:
            output_file_name += '3D Head'
        else:
            output_file_name += settings_dict[f'{game}_special_name']
        output_file_name += ')'
    output_file_name += '.igb'
    return output_file_name


def set_up_hud_name(settings_dict, game, has_cel):
    '''This function is used to set up the HUD's output file name.'''
    output_file_name = f'hud_head_{settings_dict[f'{game}_num'][0:-2]}'
    if settings_dict[f'{game}_num_XX'] == True:
        output_file_name += 'XX'
    else:
        output_file_name += settings_dict[f'{game}_num'][-2:]
    # Add the descriptor only if needed.
    if not(settings_dict[f'{game}_special_name'] == 'NumberOnly'):
        if settings_dict[f'{game}_special_name'] is not None:
            output_file_name += f' ({settings_dict[f'{game}_special_name']})'
    output_file_name += '.igb'
    return output_file_name


def set_up_csp_name(settings_dict, game, has_cel):
    '''This function is used to set up the CSP's output file name.'''
    output_file_name = settings_dict[f'{game}_num'][0:-2]
    if settings_dict[f'{game}_num_XX'] == True:
        output_file_name += 'XX'
    else:
        output_file_name += settings_dict[f'{game}_num'][-2:]
    # Add the descriptor only if needed.
    if not(settings_dict[f'{game}_special_name'] == 'NumberOnly'):
        output_file_name += ' ('
        if settings_dict[f'{game}_special_name'] is None:
            output_file_name += 'Character Select Portrait'
        else:
            output_file_name += f'Character Select Portrait - {settings_dict[f'{game}_special_name']}'
        output_file_name += ')'
    output_file_name += '.igb'
    return output_file_name


def set_up_loading_name(settings_dict, game, has_cel):
    '''This function is used to set up the loading screen's output file name.'''
    output_file_name = settings_dict[f'{game}_num'][0:-2]
    if settings_dict[f'{game}_num_XX'] == True:
        output_file_name += 'XX'
    else:
        output_file_name += settings_dict[f'{game}_num'][-2:]
    # Add the descriptor only if needed.
    if not(settings_dict[f'{game}_special_name'] == 'NumberOnly'):
        output_file_name += ' ('
        if settings_dict[f'{game}_special_name'] is None:
            output_file_name += 'Loading Screen'
        else:
            output_file_name += f'Loading Screen - {settings_dict[f'{game}_special_name']}'
        output_file_name += ')'
    output_file_name += '.igb'
    return output_file_name


def set_up_special_name(settings_dict, game, has_cel):
    '''This function is used to set up the output file name for any file that does not use a character number.'''
    if settings_dict[f'{game}_special_name'] is None:
        output_file_name = args.input_file_path.name
    else:
        output_file_name = settings_dict[f'{game}_special_name']
        if not(output_file_name.endswith('.igb')):
            output_file_name += '.igb'
    return output_file_name