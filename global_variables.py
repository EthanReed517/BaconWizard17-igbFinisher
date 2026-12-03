'''
This module holds important global variables for igbFinisher.
'''


from os import environ
from pathlib import Path


APP_NAME = 'igbFinisher'
APP_VERSION = '5.0.0'
APP_AUTHOR = 'BaconWizard17'
APP_DESCRIPTION = 'A program to process igb files after exporting from 3ds Max.'
APP_URL = 'https://marvelmods.com/forum/index.php/topic,11440.0.html'
APP_GITHUB = 'https://github.com/EthanReed517/BaconWizard17-igbFinisher'
ASSET_TYPES_3D = ('Skin', 'Mannequin', '3D Head', 'Other')
ASSET_TYPES_2D_PORTRAITS = ('Conversation Portrait', 'Character Select Portrait')
ASSET_TYPES_2D_BIG = ('Comic Cover', 'Concept Art', 'Loading Screen')
ASSET_TYPES_2D = (*ASSET_TYPES_2D_PORTRAITS, 'Power Icons', *ASSET_TYPES_2D_BIG)
ASSET_TYPES = (*ASSET_TYPES_3D[0:-1], *ASSET_TYPES_2D, ASSET_TYPES_3D[-1])
ASSET_TYPES_NAMED_TEXTURES = ('Power Icons', 'Comic Cover', 'Concept Art', 'Other')
GAMES_LIST = ('XML1', 'XML2', 'MUA1', 'MUA2')
CONSOLES_LIST = ('PC', 'Steam', 'GameCube', 'PS2', 'PS3', 'PSP', 'Wii', 'Xbox', 'Xbox 360')
TEMP_FOLDER = Path(environ['TEMP']) / 'igbFinisher'
TEMP_IGB_PATH = TEMP_FOLDER / 'temp.igb'
TEMP_IGB_HEXED_PATH = TEMP_FOLDER / 'temph.igb'
TEMP_TXT_PATH = TEMP_FOLDER / 'temp.txt'
TEMP_OPT_PATH = TEMP_FOLDER / 'opt.ini'
TEMP_OPT2_PATH = TEMP_FOLDER / 'opt2.ini'