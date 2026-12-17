import os
import re
import json
import UnityPy
from UnityPy.files import BundleFile
from pathlib import Path
from argparse import ArgumentParser
from root import root

UnityPy.config.FALLBACK_UNITY_VERSION = "2022.3.62f3"

medals = {}

condition_fixes = {
    r'Midsummer Returns: The Villa Reconstruction': 'A Rose on the High Tower#Midsummer Returns! The Villa Reconstruction|Midsummer Returns! The Villa Reconstruction',
    r'The Secrets of the Abyss': 'Secrets of the Abyss',
    r'The Opulent! The Glamorous! Luxury Bay!': 'Alliance Before the Hagiobull#The Opulent! The Glamorous! Luxury Bay!|The Opulent! The Glamorous! Luxury Bay!',
    r'Scorching Summer Wavechasers': 'Depths of the Astrarium#Scorching Summer Wavechasers|Scorching Summer Wavechasers',
    r'A Slightly Paranormal State of Affairs': 'Tales of the Paranormal#A Slightly Paranormal State of Affairs|A Slightly Paranormal State of Affairs',
}

def init_medals():
    with open(root + 'EN/ShareCfg/medal_template.json', 'r', encoding='utf-8') as fp:
        medal_template = json.load(fp)
        for id in medal_template:
            if id != 'all':
                try:
                    icon = medal_template[id]['icon']
                except:
                    continue
                if 'name' in medal_template[id] and '子' in medal_template[id]['name']:
                    continue
                medals[icon] = medal_template[id]

def abget_medals():
    assetbundles = UnityPy.load('AssetBundles/medal')
    for obj in assetbundles.objects:
        if not (obj.assets_file and obj.assets_file.assetbundle and obj.assets_file.assetbundle.m_Name):
            continue
        assetfile = obj.assets_file.assetbundle.m_Name
        if obj.type.name == 'Texture2D':
            asset = obj.read()
            try:
                int(asset.m_Name)
            except:
                continue
            outname = '{} {}'.format(medals[asset.m_Name]['name'], medals[asset.m_Name]['rank'])
            os.makedirs('Texture2D/MEDALLION', exist_ok=True)
            asset.image.save('Texture2D/MEDALLION/{}.png'.format(outname))

def build_medal():
    lines = [
        'Medals are miscellaneous items that can be used to decorate your Profile once unlocked. They do not provide any benefits at all, and are not to be confused with the Medals for Dorm decoration.',
        '',
        'Medals can be checked in the Medallion monument of the [[Academy]].',
        '',
        'Each Medal has multiple Ranks, and Rank 5 is the highest Medal rank possible currently.',
        '',
        '== Regular ==',
        '|- (this line will pop)'
    ]
    limited = []
    # regular medals
    currentname = ''
    for icon in medals:
        name = medals[icon]['name']
        if name != currentname:
            lines.pop()
            if currentname:
                lines.append('|}')
            if 'Event' in [medals[icon]['explain1'], medals[icon]['explain2']]:
                limited.append(icon)
                continue
            # explainsAreSwapped = medals[icon]['explain1'].endswith('.') or medals[icon]['explain2'] == 'Event'
            lines += [
                '',
                '=== {} ==='.format(name),
                '',
                '\'\'{}\'\''.format(re.sub('\s+', ' ', medals[icon]['desc'])),
                # '',
                # '{} {}'.format(
                #     medals[icon]['explain2'] if explainsAreSwapped else medals[icon]['explain1'],
                #     medals[icon]['explain1'] if explainsAreSwapped else medals[icon]['explain2']
                # ),
                '',
                '{| class="wikitable"',
                '!Rank',
                '!Icon',
                '!Requirements',
                '|-'
            ]
            currentname = name
        if medals[icon]['condition'] != 'Coming Soon':
            lines += [
                '|{}'.format(medals[icon]['rank']),
                '|[[File:{} {}.png|50px]]'.format(name, medals[icon]['rank']),
                '|{}'.format(medals[icon]['condition']),
                '|-'
            ]
    lines[-1] = '|}'
    # limited medals
    lines += [
        '',
        '== Limited ==',
        '',
        '{| class="wikitable"',
        '!Icon',
        '!Name',
        '!Description',
        '!Requirements',
        '|-'
    ]
    for icon in limited:
        name = medals[icon]['name']
        rank = medals[icon]['rank']
        condition = medals[icon]['condition']
        condition = re.sub(r'"(.+?)"', '[[\g<1>]]', condition)
        condition = re.sub(r'(stickers (?:from|in) )([\w\s\',:&!]+)', '\g<1>[[\g<2>]]', condition)
        condition = re.sub(r'\[\[(?:the )?(.+?) event\]\]', '[[\g<1>]]', condition)
        for pattern in condition_fixes:
            fix = condition_fixes[pattern]
            condition = re.sub(pattern, fix, condition)
        if medals[icon]['rank'] != 1:
            print('WARNING: Medal {} has a non-unary rank.'.format(rank))
        lines += [
            '|[[File:{} {}.png|50px]]'.format(name, rank),
            '|\'\'\'{}\'\'\''.format(name),
            '|\'\'{}\'\''.format(re.sub('\n+', '<br>', medals[icon]['desc'])),
            '|{}'.format(condition), # replace quotes with hyperlink to event page
            '|-'
        ]
    lines[-1] = '|}'
    lines += [
        '',
        '== Roster ==',
        '',
        'These medals are unlocked in [[Operation Valentine]] by raising the Sweet Memories Level for chosen shipgirls. A new medal rank is unlocked every 10 levels.',
        '',
        '{| class="wikitable"',
        '!Rank',
        '!Frame',
        '!Requirements',
        '|-',
        '|1',
        '|[[File:Sweet Memories Medal 1.png|50px]]',
        '|200 {{Point|Sweet Memories Pt}} Sweet Memories (Level 1)',
        '|-',
        '|2',
        '|[[File:Sweet Memories Medal 2.png|50px]]',
        '|2000 {{Point|Sweet Memories Pt}} Sweet Memories (Level 10)',
        '|-',
        '|3',
        '|[[File:Sweet Memories Medal 3.png|50px]]',
        '|4000 {{Point|Sweet Memories Pt}} Sweet Memories (Level 20)',
        '|-',
        '|4',
        '|[[File:Sweet Memories Medal 4.png|50px]]',
        '|6000 {{Point|Sweet Memories Pt}} Sweet Memories (Level 30)',
        '|-',
        '|5',
        '|[[File:Sweet Memories Medal 5.png|50px]]',
        '|8000 {{Point|Sweet Memories Pt}} Sweet Memories (Level 40)',
        '|-',
        '|6',
        '|[[File:Sweet Memories Medal 6.png|50px]]',
        '|10000 {{Point|Sweet Memories Pt}} Sweet Memories (Level 50)',
        '|}'
    ]
    page = '\n'.join(lines)
    with open('output/medallion.wiki', 'w', encoding='utf-8') as fp:
        fp.write(page) # will need revision

if __name__ == '__main__':
    parser = ArgumentParser()
    parser.add_argument('-d', '--download', action='store_true', help='download data files')
    parser.add_argument('-e', '--extract', action='store_true', help='extract images from AssetBundles')
    parser.add_argument('-b', '--build', action='store_true', help='build Medallion page')
    args = parser.parse_args()
    if args.download:
        from downloader import update
        update(['EN'], ['ShareCfg/medal_template'])
    init_medals()
    if args.extract:
        abget_medals()
    if args.build:
        build_medal()