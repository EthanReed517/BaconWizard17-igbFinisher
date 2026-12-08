'''
This module is used to process GameCube assets.
'''


from os import environ, remove
from pathlib import Path

import alchemy
import global_variables
import optimizations
import processing


def can_process_wii(settings_dict, texture_info_dict, game, output_file_name):
    '''This function determines if it's okay to process Wii assets.'''
    can_process = True
    output_folder_name = f'for {game} (Wii)'
    if settings_dict['Wii'] == False:
        can_process = False
    else:
        if ' Env' in texture_info_dict['texture_type']:
            if not(texture_info_dict['texture_type'].endswith(' Env32')):
                can_process = False
        if ((settings_dict['MUA1_num'] == settings_dict['MUA2_num']) and (settings_dict['MUA1_path'] == settings_dict['MUA2_path']) and (settings_dict['MUA1_num_XX'] == settings_dict['MUA2_num_XX']) and (settings_dict['MUA1_special_name'] == settings_dict['MUA2_special_name'])):
            # MUA1 and MUA2 can be processed together if the outputs are the same; processing only needs to be done once.
            if game == 'MUA1':
                output_folder_name = 'for MUA1 (Wii) and MUA2 (Wii)'
            else:
                can_process = False
    if settings_dict['advanced_texture_ini'] is not None:
        can_process = False
    return can_process, output_folder_name


def check_wii_scaling(settings_dict, asset_type, texture_info_dict, optimizations_list):
    '''This function determines how much to scale the asset.'''
    scale_factor = 1.0
    if settings_dict['big_texture'] == False:
        if asset_type in ['Comic Cover', 'Concept Art', 'Loading Screen']:
            if texture_info_dict['max_texture_size'] > 1024:
                scale_factor = 1024 / texture_info_dict['max_texture_size']
                optimizations_list.append('igResizeImage')
    return scale_factor, optimizations_list


def process_wii_asset(asset_type, output_file_name, settings_dict, texture_info_dict, game, has_cel):
    '''This function process Wii assets.'''
    can_process, output_folder_name = can_process_wii(settings_dict, texture_info_dict, game, output_file_name)
    if can_process == True:
        optimizations_list = []
        # For other models, add the collision generation if required.
        if ((asset_type == 'Other') and (settings_dict['generate_collision'] == True)):
            optimization_list.append('igCollideHullRaven')
        scale_factor, optimizations_list = check_wii_scaling(settings_dict, asset_type, texture_info_dict, optimizations_list)
        optimizations_list.append('igConvertImage (DXT1)')
        optimizations.write_optimization(optimizations_list, alchemy_version = 'Alchemy 3.2', scale_to = scale_factor)
        if settings_dict['skip_subfolder'] == False:
            output_file_path = settings_dict[f'{game}_path'] / output_folder_name / output_file_name
        else:
            output_file_path = settings_dict[f'{game}_path'] / output_file_name
        alchemy.call_alchemy(global_variables.TEMP_IGB_HEXED_PATH, alchemy_version = 'Alchemy 3.2', output_path = output_file_path)
        processing.log_output(output_file_path)