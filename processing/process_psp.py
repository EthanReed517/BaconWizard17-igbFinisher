'''
This module is used to process PSP assets.
'''


from os import environ, remove
from pathlib import Path

import alchemy
import global_variables
import optimizations
import processing


def can_process_psp(settings_dict, texture_info_dict, game, has_cel, output_file_name):
    '''This function determines if it's okay to process PSP assets.'''
    can_process = True
    output_folder_name = f'for {game} (PSP)'
    if settings_dict['PSP'] == False:
        can_process = False
    else:
        if ' Env' in texture_info_dict['texture_type']:
            if not(texture_info_dict['texture_type'].endswith(' Env8')):
                can_process = False
        if game == 'XML2':
            # For XML2, PSP never uses cel shading. The descriptor is not needed if the asset has no cel.
            if has_cel == True:
                can_process = False
            else:
                if ' - No Cel' in output_file_name:
                    output_file_name = output_file_name.replace(' - No Cel', '')
                if ' (No Cel)' in output_file_name:
                    output_file_name = output_file_name.replace(' (No Cel)', '')
        else:
            # MUA1 and MUA2 can be processed together if the outputs are the same; processing only needs to be done once.
            if ((settings_dict['MUA1_num'] == settings_dict['MUA2_num']) and (settings_dict['MUA1_path'] == settings_dict['MUA2_path']) and (settings_dict['MUA1_num_XX'] == settings_dict['MUA2_num_XX']) and (settings_dict['MUA1_special_name'] == settings_dict['MUA2_special_name'])):
                if game == 'MUA1':
                    output_folder_name = 'for MUA1 (PSP) and MUA2 (PSP)'
                else:
                    can_process = False
    if settings_dict['advanced_texture_ini'] is not None:
        can_process = False
    return can_process, output_folder_name, output_file_name


def check_psp_scaling(settings_dict, asset_type, texture_info_dict):
    '''This function determines how much to scale the asset.'''
    scale_factor = 1.0
    if settings_dict['big_texture'] == True:
        scale_factor = 0.5
    else:
        if asset_type in ['Conversation Portrait', 'Character Select Portrait']:
            max_size = 64
        elif asset_type in ['Comic Cover', 'Concept Art', 'Loading Screen']:
            max_size = 512
        else:
            max_size = 128
        if texture_info_dict['max_texture_size'] > max_size:
            scale_factor = max_size / texture_info_dict['max_texture_size']
        # If the texture size is the max size or smaller, and it's a 3D asset, the scale factor should be half.
        elif not(asset_type in ['Conversation Portrait', 'Character Select Portrait', 'Power Icons', 'Comic Cover', 'Concept Art', 'Loading Screen']):
            scale_factor = 0.5
    if asset_type == 'Skin':
        if settings_dict['secondary_skin'] == True:
            scale_factor *= 0.5
    return scale_factor


def process_psp_asset(asset_type, output_file_name, settings_dict, texture_info_dict, game, has_cel):
    '''This function process PSP Assets.'''
    can_process, output_folder_name, output_file_name = can_process_psp(settings_dict, texture_info_dict, game, has_cel, output_file_name)
    if can_process == True:
        alchemy_32_optimization_list = []
        alchemy_5_optimizations_list = []
        # For other models, add the collision generation if required.
        if ((asset_type == 'Other') and (settings_dict['generate_collision'] == True)):
            alchemy_32_optimization_list.append('igCollideHullRaven')
        scale_factor = check_psp_scaling(settings_dict, asset_type, texture_info_dict)
        alchemy_32_optimization_list.extend(['igResizeImage', 'igQuantizeRaven'])
        if ' Env' in texture_info_dict['texture_type']:
            # Add the conversion to PNG8 the default way, which will convert the environment maps.
            alchemy_32_optimization_list.append('igConvertImage (PNG8)')
        optimizations.write_optimization(alchemy_32_optimization_list, alchemy_version = 'Alchemy 3.2', scale_to = scale_factor)
        temp_file_hexed_32_path = global_variables.TEMP_IGB_HEXED_PATH.with_name('temph2.igb')
        alchemy.call_alchemy(global_variables.TEMP_IGB_HEXED_PATH, alchemy_version = 'Alchemy 3.2', output_path = temp_file_hexed_32_path, console = output_folder_name)
        if settings_dict['skip_subfolder'] == False:
            output_file_path = settings_dict[f'{game}_path'] / output_folder_name / output_file_name
        else:
            output_file_path = settings_dict[f'{game}_path'] / output_file_name
        if ((game == 'XML2') and (asset_type == 'Skin')):
            # XML2 PSP skins need special optimizations.
            alchemy_5_optimizations_list.append('igOptimizeActorSkinsInScenes')
            secondary_optimization_list = ['igConvertGeometryAttr (PSP)', 'igConvertTransform', 'igCollapseAllHierarchies', 'igPromoteAllAttrs', 'igCollapseAllHierarchies', 'igPromoteAllAttrs', 'igCollapseAllHierarchies', 'igCollapseGeometry', 'igCollapseHierarchy (igGeometry)', 'igLimitActorBlendPalettes', 'igCollapseHierarchy (igBlendMatrixSelect)', 'igMSStripTriangles', 'igSetVertexStreamAccessMode', 'igBuildNativeGeometry']
            optimizations.write_optimization(secondary_optimization_list, optimization_path = (global_variables.TEMP_OPT2_PATH))
        else:
            alchemy_5_optimizations_list.append('igConvertGeometryAttr')
        optimizations.write_optimization(alchemy_5_optimizations_list)
        alchemy.call_alchemy(temp_file_hexed_32_path, output_path = output_file_path, console = output_folder_name)
        remove(temp_file_hexed_32_path)
        processing.log_output(output_file_path)