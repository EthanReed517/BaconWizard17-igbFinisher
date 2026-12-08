'''
This module is used to process PS2 assets.
'''


from os import remove

import alchemy
import global_variables
import optimizations
import processing


def can_process_ps2(settings_dict, texture_info_dict, game):
    '''This function determines if it's okay to process PS2 assets.'''
    can_process = True
    if settings_dict['PS2'] == False:
        can_process = False
    else:
        if ' Env' in texture_info_dict['texture_type']:
            if game == 'MUA2':
                environment_size = 8
            else:
                environment_size = 16
            if not(texture_info_dict['texture_type'].endswith(f' Env{environment_size}')):
                can_process = False
    if settings_dict['advanced_texture_ini'] is not None:
        can_process = False
    # This accounts for 16:9 last-gen concept art; MUA1 PS2 uses it but not XML2 PS2, although XML2 PSP does.
    if ((settings_dict['PS2'] == 'MUA') and (game == 'XML2')):
        can_process = False
    return can_process


def check_ps2_scaling(settings_dict, asset_type, texture_info_dict, game):
    '''This function determines how much to scale the asset.'''
    scale_factor = 1.0
    if settings_dict['big_texture'] == False:
        if asset_type in ['Conversation Portrait', 'Character Select Portrait', 'Power Icons']:
            max_size = 128
        elif asset_type in ['Comic Cover', 'Concept Art', 'Loading Screen']:
            max_size = 512
        else:
            max_size = 256
        if texture_info_dict['max_texture_size'] > max_size:
            scale_factor = max_size / texture_info_dict['max_texture_size']
    if asset_type in ['Skin', 'Other']:
        if settings_dict['secondary_skin'] == True:
            scale_factor *= 0.5
    # MUA2 PS2 textures are typically half the resolution of other PS2 textures.
    if game == 'MUA2':
        if not(asset_type in ['Conversation Portrait', 'Character Select Portrait', 'Other']):
            scale_factor *= 0.5
    return scale_factor


def process_ps2_asset(asset_type, output_file_name, settings_dict, texture_info_dict, game, has_cel):
    '''This function processes PS2 assets.'''
    can_process = can_process_ps2(settings_dict, texture_info_dict, game)
    if can_process == True:
        optimization_list = []
        # For other models, add the collision generation if required.
        if ((asset_type == 'Other') and (settings_dict['generate_collision'] == True)):
            optimization_list.append('igCollideHullRaven')
        scale_factor = check_ps2_scaling(settings_dict, asset_type, texture_info_dict, game)
        optimization_list.extend(['igResizeImage', 'igQuantizeRaven'])
        if ' Env' in texture_info_dict['texture_type']:
            # Add the conversion to PNG8 the default way, which will convert the environment maps.
            optimization_list.append('igConvertImage (PNG8)')
        optimizations.write_optimization(optimization_list, alchemy_version = 'Alchemy 3.2', scale_to = scale_factor)
        if settings_dict['skip_subfolder'] == False:
            output_file_path = settings_dict[f'{game}_path'] / f'for {game} (PS2)' / output_file_name
        else:
            output_file_path = settings_dict[f'{game}_path'] / output_file_name
        if game == 'MUA2':
            temp_file_hexed_32_path = global_variables.TEMP_IGB_HEXED_PATH.with_name('temph2.igb')
            alchemy.call_alchemy(global_variables.TEMP_IGB_HEXED_PATH, alchemy_version = 'Alchemy 3.2', output_path = temp_file_hexed_32_path, console = f'for {game} (PS2)')
            optimizations.write_optimization(['igConvertGeometryAttr'])
            alchemy.call_alchemy(temp_file_hexed_32_path, output_path = output_file_path, console = f'for {game} (PS2)')
            remove(temp_file_hexed_32_path)
            processing.log_output(output_file_path)
        else:
            alchemy.call_alchemy(global_variables.TEMP_IGB_HEXED_PATH, alchemy_version = 'Alchemy 3.2', output_path = output_file_path, console = f'for {game} (PS2)')
            processing.log_output(output_file_path)