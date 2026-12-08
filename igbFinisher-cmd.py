'''
This module is the main function for igbFinisher that the rest of the program runs on.
'''


from os import environ, listdir, remove, system
from pathlib import Path
import sys
from time import sleep

import alchemy
import arguments
from arguments import args, application_path
import asset_recognition
import hex
import global_variables
import questions
import processing
import settings
import textures


def display_info():
    questions.print_plain('██╗ ██████╗ ██████╗ ███████╗██╗███╗   ██╗██╗███████╗██╗  ██╗███████╗██████╗ ')
    questions.print_plain('██║██╔════╝ ██╔══██╗██╔════╝██║████╗  ██║██║██╔════╝██║  ██║██╔════╝██╔══██╗')
    questions.print_plain('██║██║  ███╗██████╔╝█████╗  ██║██╔██╗ ██║██║███████╗███████║█████╗  ██████╔╝')
    questions.print_plain('██║██║   ██║██╔══██╗██╔══╝  ██║██║╚██╗██║██║╚════██║██╔══██║██╔══╝  ██╔══██╗')
    questions.print_plain('██║╚██████╔╝██████╔╝██║     ██║██║ ╚████║██║███████║██║  ██║███████╗██║  ██║')
    questions.print_plain('╚═╝ ╚═════╝ ╚═════╝ ╚═╝     ╚═╝╚═╝  ╚═══╝╚═╝╚══════╝╚═╝  ╚═╝╚══════╝╚═╝  ╚═╝')
    questions.print_plain(f'\nVersion v{global_variables.APP_VERSION}')
    questions.print_plain(f'{global_variables.APP_URL}\n')
    questions.print_important(f"Welcome to {global_variables.APP_AUTHOR}'s {global_variables.APP_NAME}!\n")


if __name__ == '__main__':
    # Get the arguments.
    arguments.parse_arguments()
    # Set the window title and display welcome info.
    system('title igb Finisher')
    display_info()
    # Perform initial checks and gather information.
    alchemy.check_alchemy_status()
    settings_dict = settings.parse_settings()
    hex.check_hex_version()
    global_variables.TEMP_FOLDER.mkdir(parents=True, exist_ok=True)
    if ((args.logging == False) and (global_variables.LOG_PATH.is_file())):
        remove(global_variables.LOG_PATH)
    # Get the asset type.
    asset_type, settings_dict = asset_recognition.asset_recognition(settings_dict)
    # Get information from the model.
    settings_dict, hex_out_list, texture_info_dict = textures.get_texture_info(settings_dict, asset_type)
    geometry_list, has_cel, settings_dict = alchemy.get_model_stats(asset_type, settings_dict)
    # Set up the dictionary of processes by game.
    game_console_process_dict = {
        'XML1': (processing.process_xbox_asset, processing.process_ps2_asset, processing.process_gc_asset),
        'XML2': (processing.process_xbox_asset, processing.process_ps2_asset, processing.process_gc_asset, processing.process_psp_asset),
        'MUA1': (processing.process_pc_360_asset, processing.process_steam_ps3_asset, processing.process_wii_asset, processing.process_xbox_asset, processing.process_ps2_asset, processing.process_psp_asset),
        'MUA2': (processing.process_wii_asset, processing.process_ps2_asset, processing.process_psp_asset)
    }
    # Set up temp files. Skins need their temp file set up as an animation DB, otherwise it's a copy.
    if asset_type == 'Skin':
        alchemy.create_anim_db()
    else:
        alchemy.set_up_temp_file()
    # Begin processing for each game if it is in use.
    questions.print_important(f'Processing {args.input_file_path.name} . . .')
    for game in global_variables.Game:
        if ((settings_dict[f'{game}_num'] is not None) and (settings_dict[f'{game}_path'] is not None)):
            questions.print_important(f'Processing for {game} . . .')
            # Set up the output file name. Anything that gets its full name from the special name uses the same function.
            if asset_type in global_variables.AssetTypeNamedTextures:
                output_file_name = processing.set_up_special_name(settings_dict, game, has_cel)
            else:
                output_file_name = processing.set_up_file_name(settings_dict, game, has_cel, asset_type)
            # Hex edit and process the file.
            hex.hex_edit(asset_type, hex_out_list, texture_info_dict, geometry_list, game, settings_dict)
            for console_process in game_console_process_dict[game]:
                console_process(asset_type, output_file_name, settings_dict, texture_info_dict, game, has_cel)
            # Delete the hex edited file.
            remove(global_variables.TEMP_IGB_HEXED_PATH)
    # Announce completion and clean up.
    remove(global_variables.TEMP_IGB_PATH)
    questions.print_success(f'{args.input_file_path.name} processed successfully.')
    sleep(1)
    alchemy.clean_up_debug_temp(settings_dict)