'''
This module holds important global variables for igbFinisher.
'''


from dataclasses import dataclass
from enum import StrEnum
from pathlib import Path
import tempfile

from arguments import application_path


def merge_strenums(class_name: str, *sources: type[StrEnum] | tuple[str, str]) -> type[StrEnum]:
    '''Combines multiple StrEnums and/or (NAME, 'value') pairs into a new StrEnum.'''
    members: dict[str, str] = {}
    for source in sources:
        if isinstance(source, type) and issubclass(source, StrEnum):
            members.update({m.name: m.value for m in source})
        else:
            name, value = source
            members[name] = value
    return StrEnum(class_name, members)


@dataclass(frozen=True, slots=True)
class _Paths:
    TEMP_FOLDER: Path = Path(tempfile.gettempdir()) / 'igbFinisher'
    APPLICATION_PATH: Path = application_path
    
    @property
    def TEMP_IGB_PATH(self) -> Path:
        return self.TEMP_FOLDER / 'temp.igb'
    
    @property
    def TEMP_IGB_HEXED_PATH(self) -> Path:
        return self.TEMP_FOLDER / 'temph.igb'
    
    @property
    def TEMP_TXT_PATH(self) -> Path:
        return self.TEMP_FOLDER / 'temp.txt'
    
    @property
    def TEMP_OPT_PATH(self) -> Path:
        return self.TEMP_FOLDER / 'opt.ini'
    
    @property
    def TEMP_OPT2_PATH(self) -> Path:
        return self.TEMP_FOLDER / 'opt2.ini'
    
    @property
    def LOG_PATH(self) -> Path:
        return self.APPLICATION_PATH / 'output.log'


class AppInfo(StrEnum):
    APP_NAME = 'igbFinisher'
    APP_VERSION = '5.0.0'
    APP_AUTHOR = 'BaconWizard17'
    APP_DESCRIPTION = 'A program to process igb files after exporting from 3ds Max.'
    APP_URL = 'https://marvelmods.com/forum/index.php/topic,11440.0.html'
    APP_GITHUB = 'https://github.com/EthanReed517/BaconWizard17-igbFinisher'


class Game(StrEnum):
    XML1 = 'XML1'
    XML2 = 'XML2'
    MUA1 = 'MUA1'
    MUA2 = 'MUA2'


class Console(StrEnum):
    PC = 'PC'
    STEAM = 'Steam'
    GAMECUBE = 'GameCube'
    PS2 = 'PS2'
    PS3 = 'PS3'
    PSP = 'PSP'
    WII = 'Wii'
    XBOX = 'Xbox'
    XBOX_360 = 'Xbox_360'


class AssetType3D(StrEnum):
    SKIN = 'Skin'
    MANNEQUIN = 'Mannequin'
    HEAD_3D = '3D Head'
    OTHER = 'Other'


class AssetType2DPortraits(StrEnum):
    CONVERSATION_PORTRAIT = 'Conversation Portrait'
    CHARACTER_SELECT_PORTRAIT = 'Character Select Portrait'


class AssetType2DBig(StrEnum):
    COMIC_COVER = 'Comic Cover'
    CONCEPT_ART = 'Concept Art'
    LOADING_SCREEN = 'Loading Screen'


AssetType2D = merge_strenums(
    'AssetType2D',
    AssetType2DPortraits,
    ('POWER_ICONS', 'Power Icons'),
    AssetType2DBig,
)

AssetTypeNamedTextures = merge_strenums(
    'AssetTypeNamesTextures',
    (AssetType2D.POWER_ICONS.name, AssetType2D.POWER_ICONS.value),
    (AssetType2DBig.COMIC_COVER.name, AssetType2DBig.COMIC_COVER.value),
    (AssetType2DBig.CONCEPT_ART.name, AssetType2DBig.CONCEPT_ART.value),
    (AssetType3D.OTHER.name, AssetType3D.OTHER.value)
)

AssetType = merge_strenums(
    'AssetType',
    StrEnum('AssetType3DMain', {m.name: m.value for m in list(AssetType3D)[0:-1]}),
    AssetType2D,
    (AssetType3D.OTHER.name, AssetType3D.OTHER.value),
)

global_paths = _Paths()