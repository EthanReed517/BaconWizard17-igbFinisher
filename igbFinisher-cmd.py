'''
This module is the main function for igbFinisher that the rest of the program runs on.
'''


from os import environ, listdir, remove, system
from pathlib import Path
import sys
from time import sleep

import alchemy
import asset_recognition
import hex
import info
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
    questions.print_plain(f'\nVersion v{info.APP_VERSION}')
    questions.print_plain(f'{info.APP_URL}\n')
    questions.print_important(f"Welcome to BaconWizard17's {info.APP_NAME}!\n")


def get_application_path():
    if getattr(sys, 'frozen', False):
        # There is a frozen attribute, so this is running as the compiled exe.
        application_path = Path(sys.executable).parent
    else:
        application_path = Path(__file__).parent
    return application_path


if __name__ == '__main__':
    # Set the window title and display welcome info.
    system('title igb Finisher')
    display_info()
    # Perform initial checks and gather information.
    application_path = get_application_path()
    alchemy.check_alchemy_status()
    (input_file_path, settings_file_path) = settings.process_arguments(application_path)
    settings_dict = settings.parse_settings(settings_file_path)
    # Get the asset type.
    asset_type, settings_dict = asset_recognition.asset_recognition(input_file_path, settings_dict)
    # Get information from the model.
    settings_dict, hex_out_list, texture_info_dict = textures.get_texture_info(application_path, input_file_path, settings_dict, asset_type)
    geometry_list, has_cel, settings_dict = alchemy.get_model_stats(input_file_path, asset_type, settings_dict)
    # Set up the dictionary of processes by game.
    game_console_process_dict = {
        'XML1': [processing.process_xbox_asset, processing.process_ps2_asset, processing.process_gc_asset],
        'XML2': [processing.process_xbox_asset, processing.process_ps2_asset, processing.process_gc_asset, processing.process_psp_asset],
        'MUA1': [processing.process_pc_360_asset, processing.process_steam_ps3_asset, processing.process_wii_asset, processing.process_xbox_asset, processing.process_ps2_asset, processing.process_psp_asset],
        'MUA2': [processing.process_wii_asset, processing.process_ps2_asset, processing.process_psp_asset]
    }
    # Set up the dictionary of operations for getting the output name by asset type.
    output_name_process_dict = {
        'Skin': processing.set_up_skin_name,
        'Mannequin': processing.set_up_mannequin_name,
        '3D Head': processing.set_up_3d_head_name,
        'Conversation Portrait': processing.set_up_hud_name,
        'Character Select Portrait': processing.set_up_csp_name,
        'Loading Screen': processing.set_up_loading_name
    }
    # Set up temp files. Skins need their temp file set up as an animation DB, otherwise it's a copy.
    if asset_type == 'Skin':
        temp_file_path = alchemy.create_anim_db(input_file_path)
    else:
        temp_file_path = alchemy.set_up_temp_file(input_file_path)
    # Begin processing for each game if it is in use.
    questions.print_important(f'Processing {input_file_path.name} . . .')
    for game in settings.GAMES_LIST:
        if ((settings_dict[f'{game}_num'] is not None) and (settings_dict[f'{game}_path'] is not None)):
            questions.print_important(f'Processing for {game} . . .')
            # Set up the output file name. Anything that gets its full name from the special name uses the same function.
            try:
                output_file_name = output_name_process_dict[asset_type](settings_dict, game, has_cel)
            except KeyError:
                output_file_name = processing.set_up_special_name(input_file_path, settings_dict, game, has_cel)
            # Hex edit and process the file.
            temp_file_hexed_path = hex.hex_edit(temp_file_path, 'Skin', hex_out_list, texture_info_dict, geometry_list, game, settings_dict)
            for console_process in game_console_process_dict[game]:
                console_process(asset_type, temp_file_hexed_path, output_file_name, settings_dict, texture_info_dict, game, has_cel)
            # Delete the hex edited file.
            remove(temp_file_hexed_path)
    # Announce completion and clean up.
    remove(temp_file_path)
    questions.print_success(f'{input_file_path.name} processed successfully.')
    sleep(1)
    alchemy.clean_up_debug_temp(settings_dict)