'''
This module is used to open and process XML files.
'''


from pathlib import Path
import xml.etree.ElementTree as ET

import arguments
import questions


def open_get_tree_and_root(file):
    '''This function is used to open an xml file and get its tree and root.'''
    # Parse the file to get the tree.
    try:
        tree = ET.parse(file)
    except Exception as e:
        questions.print_error(f'Failed to open {file} due to a formatting error.', error_text = e, system_exit = True)
    # Get the root from the tree.
    root = tree.getroot()
    return root


def get_output_path(game, character, asset_type_folder, sub_folder, asset_type, settings_dict):
    '''This function is used to get the output path for folder detection.'''
    # Set up the path to the xml file.
    xml_file_path = arguments.application_path / 'Folder Detection' / f'{character}.xml'
    # Check if the file exists.
    if not(xml_file_path.exists()):
        questions.print_error(f'Folder detection detected that {character}.xml is the xml file for this asset, but this file does not exist.', system_exit = True)
    # Open the xml file and get its root.
    paths_root = open_get_tree_and_root(xml_file_path)
    # Determine which dictionary should be used for the assets.
    if asset_type_folder.startswith('Default '):
        # These are my personal versions of default assets.
        elems_dict = {
            'Skin': {'parent_elem': 'd_skins', 'child_elem': 'skin'},
            'Mannequin': {'parent_elem': 'd_skins', 'child_elem': 'skin'},
            '3D Head': {'parent_elem': 'd_skins', 'child_elem': 'skin'},
            'Conversation Portrait': {'parent_elem': 'd_huds', 'child_elem': 'portrait'},
            'Character Select Portrait': {'parent_elem': 'd_csps', 'child_elem': 'portrait'},
            'Power Icons': {'parent_elem': 'd_icons', 'child_elem': 'icon'},
            'Comic Cover': {'parent_elem': 'd_covers', 'child_elem': 'cover'},
            'Concept Art': {'parent_elem': 'd_concepts', 'child_elem': 'concept'},
            'Loading Screen': {'parent_elem': 'd_lscreens', 'child_elem': 'lscreen'},
            'Other': {'parent_elem': 'd_others', 'child_elem': 'other'}
        }
    else:
        # These are standard assets.
        elems_dict = {
            'Skin': {'parent_elem': 'skins', 'child_elem': 'skin'},
            'Mannequin': {'parent_elem': 'skins', 'child_elem': 'skin'},
            '3D Head': {'parent_elem': 'skins', 'child_elem': 'skin'},
            'Conversation Portrait': {'parent_elem': 'skins', 'child_elem': 'skin'},
            'Character Select Portrait': {'parent_elem': 'skins', 'child_elem': 'skin'},
            'Power Icons': {'parent_elem': 'icons', 'child_elem': 'icon'},
            'Comic Cover': {'parent_elem': 'covers', 'child_elem': 'cover'},
            'Concept Art': {'parent_elem': 'concepts', 'child_elem': 'concept'},
            'Loading Screen': {'parent_elem': 'lscreens', 'child_elem': 'lscreen'},
            'Other': {'parent_elem': 'others', 'child_elem': 'other'}
        }
    # Find the element for the asset type.
    parent_elem = paths_root.find(elems_dict[asset_type]['parent_elem'])
    if parent_elem is None:
        questions.print_error(f'{xml_file_path} does not list an element for asset type {asset_type}. The element should be {elems_dict[asset_type]['parent_elem']}.', system_exit = True)
    # Get the main path for this game's assets.
    try:
        main_path = Path(parent_elem.get(game))
    except Exception as e:
        questions.print_error(f'Attempted to access the {game} attribute in {elems_dict[asset_type]['parent_elem']} within {xml_file_path.name} but failed.', error_text = e, system_exit = True)
    # Initialize a variable for the output subfolder.
    output_subfolder = None
    # Loop through the child elements of the parent element.
    for child_elem in parent_elem.findall(elems_dict[asset_type]['child_elem']):
        # Check if the element's tex_folder attribute matches with the skin's subfolder.
        if child_elem.get('tex_folder') == sub_folder:
            output_subfolder = child_elem.get('output_folder')
    # Determine if an output folder was found.
    if output_subfolder is None:
        questions.print_error(f'The detected texture folder for this asset is {sub_folder}, but there is no matching entry for this in {xml_file_path.name}.', system_exit = True)
    output_path = main_path / output_subfolder
    # Check if the output path exists.
    if not(output_path.exists()):
        questions.print_error(f'Folder detection detected {output_path} as the output file path for {game}, but this folder does not exist.', system_exit = True)
    questions.print_success(f'Folder detection successfully detected {output_path} as the output file path for {game}.')
    # Determine if it's necessary to print the debug information.
    if settings_dict.get('debug_mode', False) == True:
        questions.print_plain('\n\nDebug information from get_output_path in basic_xml_ops.py:')
        questions.print_debug('settings_dict', settings_dict)
        questions.print_plain('\n\n')
    return output_path