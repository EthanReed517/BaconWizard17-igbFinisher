'''
This module is used to process GameCube assets.
'''


import alchemy
import optimizations


def can_process_gc(settings_dict, texture_info_dict):
    '''This function determines if it's okay to process GameCube assets.'''
    can_process = True
    if settings_dict['GameCube'] == False:
        can_process = False
    else:
        if ' Env' in texture_info_dict['texture_type']:
            if not(texture_info_dict['texture_type'].endswith(f' Env{8}')):
                can_process = False
    if settings_dict['advanced_texture_ini'] is not None:
        can_process = False
    return can_process


def check_gc_scaling(settings_dict, asset_type, texture_info_dict):
    '''This function determines how much to scale the asset.'''
    scale_factor = 1.0
    if settings_dict['big_texture'] == True:
        scale_factor = 0.5
    else:
        if asset_type in ['Conversation Portrait', 'Character Select Portrait', 'Power Icons']:
            max_size = 128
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


def process_gc_asset(asset_type, temp_file_hexed_path, output_file_name, settings_dict, texture_info_dict, game, has_cel):
    '''This function process GameCube assets.'''
    can_process = can_process_gc(settings_dict, texture_info_dict)
    if can_process == True:
        optimization_list = []
        # For other models, add the collision generation if required.
        if ((asset_type == 'Other') and (settings_dict['generate_collision'] == True)):
            optimization_list.append('igCollideHullRaven')
        scale_factor = check_gc_scaling(settings_dict, asset_type, texture_info_dict)
        optimization_list.extend(['igResizeImage', 'igQuantizeRaven'])
        # The traditional conversion works on environment maps and is done after igQuantizeRaven to skip diffuse maps.
        optimization_list.append('igConvertImage (PNG8)')
        optimizations.write_optimization(optimization_list, alchemy_version = 'Alchemy 3.2', scale_to = scale_factor)
        if settings_dict['skip_subfolder'] == False:
            output_file_path = settings_dict[f'{game}_path'] / f'for {game} (GC)' / output_file_name
        else:
            output_file_path = settings_dict[f'{game}_path'] / output_file_name
        alchemy.call_alchemy(temp_file_hexed_path, alchemy_version = 'Alchemy 3.2', output_path = output_file_path)