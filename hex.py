'''
This module is used to hex edit files.
'''


import os
from pathlib import Path
from shutil import copy

from arguments import args
import questions


def update_hex_out_list(hex_out_list, asset_type, texture_info_dict, geometry_list, game, settings_dict):
    '''This function updates the hex out list and adds game-specific information.'''
    # Set the game number.
    game_num = settings_dict[f'{game}_num']
    # Determine if the character number ends in XX.
    if game_num.endswith('XX'):
        game_num_hex = f'{game_num[0-2]}01'
    else:
        game_num_hex = game_num
    # Start a list of in values (this will check for duplicates) and initialize a list of byte data to hex out.
    hex_in_values = []
    hex_out_list_byte = []
    # Loop through the values in the hex out list.
    for hex_out_pair in hex_out_list:
        # Get the items of the pair.
        hex_in_value = hex_out_pair[0]
        hex_out_value = hex_out_pair[1]
        # Add the in value to the list of in values.
        hex_in_values.append(hex_in_value)
        # Determine if the out value has the skin number.
        if '12301' in hex_out_value:
            hex_out_value = hex_out_value.replace('12301', game_num_hex)
        # Add the converted data to the byte data list.
        hex_out_list_byte.append([bytearray(hex_in_value, 'utf-8'), bytearray(hex_out_value, 'utf-8')])
    # Loop through the textures.
    for texture_dict in texture_info_dict['textures_list']:
        hex_in_value = str(texture_dict['Name'])
        # Determine if the input value was previously accounted for.
        if not(hex_in_value in hex_in_values):
            # Get the hex out value.
            hex_out_value = hex_in_value.replace('12301', game_num_hex)
            hex_out_list_byte.append([bytearray(hex_in_value, 'utf-8'), bytearray(hex_out_value, 'utf-8')])
    # Loop through the geometry names.
    for geometry_name in geometry_list:
        # Determine if this is just the plain '12301' geometry (which is accounted for separately).
        if not(geometry_name == '12301'):
            # Determine if the input value was previously accounted for.
            if not(geometry_name in hex_in_values):
                # Get the hex out value.
                hex_out_value = geometry_name.replace('12301', game_num_hex)
                hex_out_list_byte.append([bytearray(geometry_name, 'utf-8'), bytearray(hex_out_value, 'utf-8')])
    # Skins need the the igActor01Appearance and igActor01Skeleton values.
    if asset_type == 'Skin':
        hex_out_list_byte.append([bytearray('igActor01Appearance', 'utf-8'), bytearray(game_num_hex, 'utf-8')])
        hex_out_list_byte.append([bytearray('igActor01Skeleton', 'utf-8'), bytearray(f'{game_num_hex}_skel', 'utf-8')])
    # Convert igBlend transparency attributes to igAlpha transparency attributes if needed.
    if settings_dict['igBlend_to_igAlpha_transparency'] == True:
        hex_out_list_byte.append([bytearray('igBlendStateAttr', 'utf-8'), bytearray('igAlphaStateAttr', 'utf-8')])
        hex_out_list_byte.append([bytearray('igBlendFunctionAttr', 'utf-8'), bytearray('igAlphaFunctionAttr', 'utf-8')])
    # Add the final 12301 value, which will get anything that's left.
    hex_out_list_byte.append([bytearray('12301', 'utf-8'), bytearray(game_num_hex, 'utf-8')])
    return hex_out_list_byte


def hex_editor(temp_file_path, temp_file_hexed_path, hex_out_list_byte):
    '''This function hex edits files.'''
    # Read the file in byte mode
    with open(temp_file_path, 'rb') as f:
        byte = f.read()
    # Loop through the entries in the hex out list.
    for hex_out_pair in hex_out_list_byte:
        # Get the parts of the pair.
        hex_in = hex_out_pair[0]
        hex_out = hex_out_pair[1]
        # Add whitespace if the old value is longer..
        if len(hex_in) >= len(hex_out):
            hex_out_adjusted = hex_out + bytearray(([0] * (len(hex_in) - len(hex_out))))
            byte = byte.replace(hex_in, hex_out_adjusted)
    # Replace the same file with the new byte data
    with open(temp_file_hexed_path, 'wb') as f:
        f.write(byte)


def hex_edit(temp_file_path, asset_type, hex_out_list, texture_info_dict, geometry_list, game, settings_dict):
    '''This function coordinates the hex editing.'''
    # Add the game-specific information to the hex out list.
    hex_out_list_byte = update_hex_out_list(hex_out_list, asset_type, texture_info_dict, geometry_list, game, settings_dict)
    # Set up the path to the hex edited file.
    temp_file_hexed_path = Path(os.environ['TEMP']) / 'temph.igb'
    # Perform the hex editing.
    hex_editor(temp_file_path, temp_file_hexed_path, hex_out_list_byte)
    return temp_file_hexed_path


def check_hex_version():
    '''This function verifies that the input file is an Alchemy 2.5 file.'''
    with open(args.input_file_path, "rb") as f:
        f.seek(0x2C)
        byte = f.read(1)
        if byte == b"\x04":
            questions.print_success(f'{args.input_file_path.name} was confirmed to be an Alchemy 2.5 file.')
        elif byte == b'x06':
            questions.print_error(f'{args.input_file_path.name} is an Alchemy 3.2 file. igbFinisher requires an Alchemy 2.5 file exported directly from 3ds Max 5.', system_exit=True)
        elif byte == b'x08':
            questions.print_error(f'{args.input_file_path.name} is an Alchemy 3.5/4/5 file. igbFinisher requires an Alchemy 2.5 file exported directly from 3ds Max 5.', system_exit=True)
        elif not byte:
            questions.print_error(f'{args.input_file_path.name} is too small to be a proper igb file.', system_exit=True)
        else:
            questions.print_error(f'The Alchemy version of {args.input_file_path.name} could not be determined. igbFinisher requires an Alchemy 2.5 file exported directly from 3ds Max 5.', system_exit=True)