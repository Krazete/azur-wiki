import os
import re
import json
import UnityPy
from UnityPy.files import BundleFile
from pathlib import Path

UnityPy.config.FALLBACK_UNITY_VERSION = "2022.3.62f3"

with open('output/skinname.json', 'r', encoding='utf-8') as fp:
    shipnames = json.load(fp)

assetbundles = UnityPy.load('AssetBundles')

outpaths = {
    'Texture2D': set(),
    # 'Sprite': set(),
    # 'TextAsset': set()
}

iconnames = {
    'activitymedal': 'AlbumSticker {}',
    'chatframe4display': 'ChatBox {}',
    'collectionfileillustration': 'Collectfile {}',
    'combatuistyle': 'BattleUI {}',
    'equips': 'EquipSkinIcon {}', # revert for non-skin gear
    'furnitureicon': 'FurnIcon {}',
    # 'iconframe4display': 'Chat Frame {}', # not standard yet; just id currently
    'mangapic': 'Manga {}',
    'medalalbum': 'Album {} (EVENT)',
    'skillicon': 'Skill {}',
    'spweapon': 'Augment {}',
    'strategyicon': 'Buff {}'
}

regexsubs = {
    'bg': {
        r'^star_level_bg_(.+)$': 'Skin BG \g<1>'
    },
    'gallerypic': {
        r'^gallerypic_loading_award(\d+)$': 'GalleryPicAward\g<1>'
    },
    # 'islandfurnitureicon': {
    #     r'^furniture_(\d+)$': 'IslandFurnIcon \g<1>'
    # },
    'islandskillicon': {
        r'^chara_all_skill_(\d+)$': 'IslandSkill \g<1>'
    },
    'levelmap': {
        r'^map_(\d+)$': 'Chapter \g<1>'
    },
    'props': {
        r'^ui(\d+)$': 'BattleUIPack \g<1>',
        r'^ui_(\d+)$': 'BattleUIIcon \g<1>'
    }
}

shipassets = {
    # keepsakes
    'cgpainting': '{}', # bigger; prefer over azur-paint extracted sprite
    'cgpaintingicon': '{}SelectIcon', # trash; thumbnail in keepsake selection menu
    'cgpaintingshopicon': '{}ShopIcon', # trash; thumbnail in shop menu
    'cgpaintingvitaeicon': '{}ShipyardIcon', # secretary selection portrait
    # skins
    'herohrzicon': '{}Banner',
    'qicon': '{}ChibiIcon',
    'shipmodels': '{}Chibi',
    'shipyardicon': '{}ShipyardIcon',
    'squareicon': '{}Icon',
}

ignored = [ # only directories of depth 1-2
    'activityuitable',
    'actremastermapbtn',
    'actremastermapbtn_mellow',
    'aircrafticon',
    'artresource',
    'backyardtheme',
    'buildingbg',
    'buildpainting',
    'bulletall',
    'chapter', # battle bg objects
    'char', # chibi spine models
    'chargo',
    'clutter',
    'collectionfiletitle',
    'coreactivityuitable', # menu text graphics
    'cue', # voice audio
    'dorm3d', # 3d models
    'effect',
    'extra_page',
    'font',
    'furnitrues',
    'guildpainting',
    'island/atlas',
    'island/character', # 3d models
    'island/effect',
    'island/item', # 3d models
    'island/scenesres',
    'island/timeline_scene',
    'island/unit_item',
    'item',
    'linkbutton',
    'linkbutton_mellow',
    'live2d',
    'map',
    'metapainting',
    'metaship',
    'metaworldboss',
    'model',
    'orbit',
    'painting',
    'paintingface',
    'plane',
    'scenes',
    'sfurniture',
    'shipdesignicon',
    'shopbanner',
    'shopbanner_remaster',
    'shopbanner_text',
    'shoppainting',
    'spineitem',
    'spinepainting',
    'storyicon',
    'technologyshipicon',
    'template',
    'xunzhang',
]

# extract asset types as listed in outpaths
for obj in assetbundles.objects:
    if not (obj.assets_file and obj.assets_file.assetbundle and obj.assets_file.assetbundle.m_Name):
        continue
    assetfile = obj.assets_file.assetbundle.m_Name
    if obj.type.name in outpaths:
        asset = obj.read()
        parent = Path(obj.type.name, assetfile).parent
        outpath = Path(parent, asset.m_Name)
        # prepend icon labels in certain folders
        if parent.name in iconnames:
            outpath = Path(parent, iconnames[parent.name].format(asset.m_Name))
        elif parent.name in regexsubs:
            for reg in regexsubs[parent.name]:
                sub = regexsubs[parent.name][reg]
                if re.match(reg, asset.m_Name):
                    outpath = Path(parent, re.sub(reg, sub, asset.m_Name))
                    continue
        # move ship assets to special folder
        elif parent.name in shipassets:
            template = shipassets[parent.name]
            parent = Path(parent.parent, 'SHIP')
            shipname = re.sub(':', '', shipnames.get(
                re.sub(r'^cg_(.+?)_\d+$', '\g<1>', asset.m_Name.lower().replace('_hx', '')),
                asset.m_Name
            ))
            if asset.m_Name.lower().startswith('cg_'):
                shipname += 'Keepsake'
            if '_hx' in asset.m_Name:
                shipname += 'CN'
            outpath = Path(parent, template.format(shipname))
        # don't save
        if not parent.parts[1:] or parent.parts[1] in ignored or '/'.join(parent.parts[1:3]) in ignored: # also ignores root folder files
            continue
        # increment duplicate names
        i = 0
        inc = ''
        while str(outpath) + inc in outpaths[obj.type.name]:
            i += 1
            inc = ' ({})'.format(i)
        outpath = str(outpath) + inc
        outpaths[obj.type.name].add(outpath)
        # save
        os.makedirs(parent, exist_ok=True)
        if obj.type.name in ['Texture2D', 'Sprite']:
            try:
                if parent.name in ['activitybanner', 'mainuibanner']:
                    asset.image.convert('RGB').save('{}.jpg'.format(outpath))
                else:
                    asset.image.save('{}.png'.format(outpath))
            except PermissionError:
                print('PermissionError for asset.image: \'{}\''.format(assetfile))
                continue
        else:
            with open(outpath, 'wb') as fp:
                fp.write(asset.script.tobytes())

# generate azur-paint commands
painting = Path('AssetBundles/painting')
if painting.is_dir():
    cmds = []
    for fn in os.listdir(painting):
        if Path(painting, fn).is_file() and '_tex' not in fn:
            shipname = re.sub(':', '', shipnames.get(re.sub('_n|_hx|_bj|_rw', '', fn.lower()), fn))
            cmds.append('{}{}python -m main2 {}-p {} -o "{}{}{}{}{}"'.format( # warning: often nonstandard
                'IGNORE: ' if '_bj' in fn or '_rw' in fn or '_wjz' in fn else '',
                'UNNAMED: ' if shipname == fn else '',
                '-c ' if '_n' in fn else '',
                fn,
                shipname,
                'CN' if '_hx' in fn else '',
                'WithoutBG' if '_n' in fn else '',
                'WithoutShipgirl' if '_bj' in fn else '',
                'WithoutRigging' if '_rw' in fn else '',
                'WithoutRigging' if '_wjz' in fn else ''
            ))
    if len(cmds):
        os.makedirs('Texture2D/SHIP', exist_ok=True)
        with open('Texture2D/SHIP/azur-paint.txt', 'wb') as fp:
            fp.write(bytes('\n'.join(cmds) + '\n', 'utf-8'))
