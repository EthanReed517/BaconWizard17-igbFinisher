'''
This module is used to process MUA1 PC and Xbox 360 assets.
'''


from os import makedirs, remove
from shutil import copy

import alchemy
import hex
import optimizations
import processing


def can_process_pc_360(settings_dict, texture_info_dict):
    '''This function determines if it's okay to process MUA1 PC/360 assets.'''
    can_process = True
    output_folder_list = [f'for MUA1 (360)']
    if ' Env' in texture_info_dict['texture_type']:
        can_process = False
    else:
        if ((settings_dict['PC'] == True) or (settings_dict['PC'] == 'MUA1')):
            if settings_dict['Xbox_360'] == True:
                if ((settings_dict['force_adv_tex_folders'] == True) or (settings_dict['advanced_texture_ini'] is not None)):
                    output_folder_list = ['for MUA1 (PC)', 'for MUA1 (360)']
                else:
                    output_folder_list = ['for MUA1 (PC and 360)']
            else:
                output_folder_list = ['for MUA1 (PC)']
        else:
            if settings_dict['Xbox_360'] == False:
                can_process = False
    return can_process, output_folder_list


def check_360_scaling(asset_type, game, alchemy_32_optimization_list, output_folder_list, max_texture_size):
    '''This function checks if 360 assets need to be scaled.'''
    scale_factor = 1.0
    if not(output_folder_list == ['for MUA1 (PC)']):
        if asset_type in ['Comic Cover', 'Concept Art', 'Loading Screen']:
            if max_texture_size > 2048:
                scale_factor = 2048 / max_texture_size
                alchemy_32_optimization_list.append('igResizeImage')
                # Only 360 needs to be scaled, not PC. If scaling, 360 needs to go first.
                if output_folder_list == ['for MUA1 (PC and 360)']:
                    output_folder_list = ['for MUA1 (360)', 'for MUA1 (PC)']
                elif output_folder_list ['for MUA1 (PC)', 'for MUA1 (Xbox)']:
                    output_folder_list = ['for MUA1 (360)', 'for MUA1 (PC)']
    return alchemy_32_optimization_list, output_folder_list, scale_factor


def process_pc_360_asset(asset_type, temp_file_hexed_path, output_file_name, settings_dict, texture_info_dict, game, has_cel):
    '''This function process MUA1 PC/Xbox 360 assets.'''
    can_process, output_folder_list = can_process_pc_360(settings_dict, texture_info_dict)
    if can_process == True:
        temp_file_hexed_32_path = temp_file_hexed_path.with_name('temph2.igb')
        alchemy_32_optimization_list = []
        alchemy_5_optimization_list = []
        # For other models, add the collision generation if required.
        if ((asset_type == 'Other') and (settings_dict['generate_collision'] == True)):
            alchemy_32_optimization_list.append('igCollideHullRaven')
        alchemy_32_optimization_list, output_folder_list, scale_factor = check_360_scaling(asset_type, game, alchemy_32_optimization_list, output_folder_list, texture_info_dict['max_texture_size'])
        # Opaque textures 256x256 or below should be PNG8. Over that size, they should be DXT1.
        if texture_info_dict['max_texture_size'] <= 256:
            if texture_info_dict['texture_type'].startswith('Opaque'):
                alchemy_32_optimization_list.append('igQuantizeRaven')
            else:
                processing.transparent_texture_names(temp_file_hexed_path)
                alchemy_32_optimization_list.append('igQuantizeRaven (exclude)')
        else:
            # DXT1 conversion automatically preserves transparency
            alchemy_5_optimization_list.append('igConvertImage (DXT1)')
        # Advanced textures follow the same logic for texture format.
        if settings_dict['advanced_texture_ini'] is not None:
            alchemy_5_optimization_list.append('igRavenSetupMUAMaterial')
            if texture_info_dict['max_texture_size'] <= 256:
                alchemy_5_optimization_list.append('igConvertImage (PNG8)')
            else:
                alchemy_5_optimization_list.extend(['igConvertImage (DXT1)', 'igConvertImage (DXT5)'])
        for output_folder_name in output_folder_list:
            # When processing PC after a scaled 360 asset, the scaling operation is no longer needed.
            if ((output_folder_list == ['for MUA1 (360)', 'for MUA1 (PC)']) and (output_folder_name == 'for MUA1 (PC)')):
                alchemy_32_optimization_list.remove('igResizeImage')
            if not(alchemy_32_optimization_list == []):
                optimizations.write_optimization(alchemy_32_optimization_list, alchemy_version = 'Alchemy 3.2', scale_to = scale_factor)
                alchemy.call_alchemy(temp_file_hexed_path, alchemy_version = 'Alchemy 3.2', output_path = temp_file_hexed_32_path, debug_mode = settings_dict.get('debug_mode', False), console = output_folder_name)
            else:
                copy(temp_file_hexed_path, temp_file_hexed_32_path)
            # Add the global color optimization for skins only.
            if ((asset_type == 'Skin') and not('igGenerateGlobalColor' in alchemy_5_optimization_list)):
                alchemy_5_optimization_list.append('igGenerateGlobalColor')
            if not('igConvertGeometryAttr' in alchemy_5_optimization_list):
                alchemy_5_optimization_list.append('igConvertGeometryAttr')
            if settings_dict['skip_subfolder'] == False:
                output_file_path = settings_dict[f'{game}_path'] / output_folder_name / output_file_name
            else:
                output_file_path = settings_dict[f'{game}_path'] / output_file_name
            if settings_dict['advanced_texture_ini'] is not None:
                # The PC uses green normal maps for advanced textures, while the 360 uses blue.
                if output_folder_name == 'for MUA1 (PC)':
                    optimizations.write_optimization(alchemy_5_optimization_list, advanced_texture_ini = settings_dict['advanced_texture_ini'], normal_map_type = 'green')
                    normal_map_suffix = '_n_g.png'
                else:
                    optimizations.write_optimization(alchemy_5_optimization_list, advanced_texture_ini = settings_dict['advanced_texture_ini'], normal_map_type = 'blue')
                    normal_map_suffix = '_n_b.png'
                alchemy.call_alchemy(temp_file_hexed_32_path, debug_mode = settings_dict.get('debug_mode', False), console = output_folder_name)
                makedirs(output_file_path.parent, exist_ok = True)
                hex.hex_editor(temp_file_hexed_32_path, output_file_path, [[bytearray(normal_map_suffix, 'utf-8'), bytearray('_n.png', 'utf-8')]])
            else:
                optimizations.write_optimization(alchemy_5_optimization_list)
                alchemy.call_alchemy(temp_file_hexed_32_path, output_path = output_file_path, debug_mode = settings_dict.get('debug_mode', False), console = output_folder_name)
            remove(temp_file_hexed_32_path)