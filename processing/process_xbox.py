'''
This module is used to process Xbox and XML2 PC assets.
'''


from datetime import datetime, timezone
from os import environ, remove, rename
from pathlib import Path

import alchemy
import optimizations
import processing


def can_process_xbox(game, settings_dict, texture_info_dict):
    '''This function determines if it's okay to process Xbox/XML2 PC assets.'''
    can_process = True
    output_folder_list = [f'for {game} (Xbox)']
    if game == 'XML2':
        if ' Env' in texture_info_dict['texture_type']:
            if texture_info_dict['texture_type'].endswith(' Env128'):
                if settings_dict['PC'] == True:
                    output_folder_list = ['for XML2 (PC)']
                else:
                    can_process = False
            elif texture_info_dict['texture_type'].endswith(' Env32'):
                if settings_dict['Xbox'] == False:
                    can_process = False
            else:
                can_process = False
        else:
            if settings_dict['PC'] == True:
                if settings_dict['Xbox'] == True:
                    if settings_dict['force_adv_tex_folders'] == True:
                        output_folder_list = ['for XML2 (PC)', 'for XML2 (Xbox)']
                    else:
                        output_folder_list = ['for XML2 (PC and Xbox)']
                else:
                    output_folder_list = ['for XML2 (PC)']
            else:
                if ((settings_dict['Xbox'] == False) or (settings_dict['Xbox'] == 'MUA1')):
                    can_process = False
    else:
        if ' Env' in texture_info_dict['texture_type']:
            if not(texture_info_dict['texture_type'].endswith(' Env32')):
                can_process = False
        if settings_dict['Xbox'] == False:
            can_process = False
    if settings_dict['advanced_texture_ini'] is not None:
        can_process = False
    return can_process, output_folder_list


def check_xbox_scaling(asset_type, game, optimization_list, output_folder_list, max_texture_size):
    '''This function checks if Xbox assets need to be scaled.'''
    scale_factor = 1.0
    if not(output_folder_list == ['for XML2 (PC)']):
        if asset_type in ['Comic Cover', 'Concept Art', 'Loading Screen']:
            if max_texture_size > 1024:
                scale_factor = 1024 / max_texture_size
                optimization_list.append('igResizeImage')
                # Only Xbox needs to be scaled, not PC. If scaling, Xbox needs to go first.
                if output_folder_list == ['for XML2 (PC and Xbox)']:
                    output_folder_list = ['for XML2 (Xbox)', 'for XML2 (PC)']
                elif output_folder_list ['for XML2 (PC)', 'for XML2 (Xbox)']:
                    output_folder_list = ['for XML2 (Xbox)', 'for XML2 (PC)']
    return optimization_list, output_folder_list, scale_factor


def get_xbox_max_png8_size(asset_type):
    '''This function determines the cutoff size for PNG8 vs DXT1.'''
    if asset_type in ['Conversation Portrait', 'Character Select Portrait']:
        max_png8_size = 128
    elif asset_type in ['Comic Cover', 'Concept Art', 'Loading Screen']:
        max_png8_size = 0
    else:
        max_png8_size = 256
    return max_png8_size


def process_xbox_asset(asset_type, temp_file_hexed_path, output_file_name, settings_dict, texture_info_dict, game, has_cel):
    '''This function process Xbox and XML2 PC Assets.'''
    can_process, output_folder_list = can_process_xbox(game, settings_dict, texture_info_dict)
    if can_process == True:
        optimization_list = []
        # For other models, add the collision generation if required.
        if ((asset_type == 'Other') and (settings_dict['generate_collision'] == True)):
            optimization_list.append('igCollideHullRaven')
        optimization_list, output_folder_list, scale_factor = check_xbox_scaling(asset_type, game, optimization_list, output_folder_list, texture_info_dict['max_texture_size'])
        max_png8_size = get_xbox_max_png8_size(asset_type)
        # Opaque textures at or below target size should be PNG8. Over that size, they should be DXT1.
        if texture_info_dict['max_texture_size'] > max_png8_size:
            # DXT1 conversion automatically preserves transparency
            optimization_list.append('igConvertImage (DXT1)')
        else:
            if texture_info_dict['texture_type'].startswith('Opaque'):
                optimization_list.append('igQuantizeRaven')
            else:
                processing.transparent_texture_names(temp_file_hexed_path)
                optimization_list.append('igQuantizeRaven (exclude)')
            if ' Env' in texture_info_dict['texture_type']:
                # Add the conversion to PNG8 the default way, which will convert the environment maps. Also preserves transparent textures.
                optimization_list.append('igConvertImage (PNG8) (exclude)')
        for output_folder_name in output_folder_list:
            if settings_dict['skip_subfolder'] == False:
                output_file_path = settings_dict[f'{game}_path'] / output_folder_name / output_file_name
            else:
                output_file_path = settings_dict[f'{game}_path'] / output_file_name
            if ((output_folder_list == ['for XML2 (Xbox)', 'for XML2 (PC)']) and (output_folder_name == 'for XML2 (PC)')):
                # When processing PC after a scaled Xbox asset, the scaling operation is no longer needed.
                optimization_list.remove('igResizeImage')
            optimizations.write_optimization(optimization_list, alchemy_version = 'Alchemy 3.2', scale_to = scale_factor)
            alchemy.call_alchemy(temp_file_hexed_path, alchemy_version = 'Alchemy 3.2', output_path = output_file_path, debug_mode = settings_dict.get('debug_mode', False), console = output_folder_name)