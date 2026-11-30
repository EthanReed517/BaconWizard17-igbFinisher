'''
This module is used to open and process XML files.
'''


import xml.etree.ElementTree as ET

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