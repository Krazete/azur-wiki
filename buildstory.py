import re
import json
from urllib.parse import quote
from argparse import ArgumentParser
from root import root

with open('output/slashname.json', 'r', encoding='utf-8') as fp:
    wikinames = json.load(fp)

langs = {
    'EN': 'English',
    'CN': 'Chinese',
    'JP': 'Japanese'
}
book = {}

tb = False # set True to quick fix Project Identity issues

def init_book():
    '''Initializes `child` object with JSON files downloaded from al-json repo.'''
    subpaths = {
        'ShareCfg/memory_group': 'group',
        'ShareCfg/memory_template': 'memory',
        'ShareCfg/secretary_special_ship': 'siren',
        'ShareCfg/ship_skin_template': 'skin',
        'sharecfgdata/ship_skin_template': 'skin2',
        'ShareCfg/name_code': 'code',
        'sharecfgdata/ship_data_statistics': 'stat',
        'GameCfg/story': 'story',
        'GameCfg/dungeon': 'battle'
    }
    for lang in langs:
        for subpath in subpaths:
            cat = subpaths[subpath]
            path = '{}/{}{}.json'.format(lang, subpath, 'jp' if cat == 'story' and lang == 'JP' else '')
            with open(root + path, 'r', encoding='utf-8') as fp:
                book.setdefault(cat, {})
                book[cat][lang] = json.load(fp)
        if tb:
            for i in range(1000, 2000):
                book['skin'][lang][str(i)] = {
                    'ship_group': 90284,
                    'shop_type_id': 9999
                }

def get_groupid(title, i=0):
    '''Get memory group id by title or title fragment.'''
    for gid in book['group']['EN']:
        if not gid.isdigit():
            continue
        if title in book['group']['EN'][gid]['title']:
            if i < 1:
                return gid
            i -= 1

def getwikiname(skinid, lang):
    stat = book['stat'][lang].get(str(skinid)) # TODO: dunno where, but there's a big problem with CN and JP names (like mistakenly calling random ships Enterprise or Little Cheshire)
    if stat and lang != 'EN':
        # print(stat.get('name'))
        return stat.get('name')
    skin = book['siren'][lang].get(
        str(skinid),
        book['skin2'][lang].get(
            str(skinid),
            book['skin'][lang].get(str(skinid))
        )
    )
    if not skin:
        return ''
    paint = skin.get('painting', '').lower()
    if paint not in [ # failure cases
        # 'npckenisibao_alter', # released
        'npclingmin_alter',
    ]:
        paint = re.sub(r'^npc|_(wjz|idolns|s|n)$', '', paint) # force standard sprite; may fail if nonexistent (e.g. new unreleased skin in Port Fashion Collection preview)
    if lang == 'EN':
        return re.sub(r'(Angel Paratroopers)', '\g<1>&sol;', wikinames.get(paint, '')) # fix the `/` for 2.5D collab ships
    sgid = skin.get('ship_group')
    stid = skin.get('shop_type_id')
    if not stid:
        return skin['name']
    for skid in book['skin'][lang]:
        if not skid.isdigit():
            continue
        skin2 = book['skin'][lang][skid]
        if skin2['ship_group'] == sgid and skin2['group_index'] == 0:
            skname = skin2['name'].strip()
            return '{}'.format(skname)
    return '{}/UNKNOWN'.format(skinid)

def parse_scripts(scripts, lang, defaultTb):
    lines = []
    bgrn = None
    bgmrn = None
    nobgname = set()
    mismatches = set()
    for script in scripts:
        if isinstance(script, str):
            if script in scripts and isinstance(scripts[script], dict):
                script = scripts[script] # might be a simple indexed dict instead of a list
            else:
                print('Not a script:', script)
                continue
        skinid = script.get('actor')
        if skinid and skinid < 0: # specifically, -2
            skinid = defaultTb
        skinnameEN = getwikiname(skinid, 'EN')
        skinname = getwikiname(skinid, lang)
        if script.get('withoutActorName', False):
            actorname = 'LEAVEBLANK'
        else:
            actorname = script.get('actorName', '')
            if isinstance(actorname, int):
                actorname = getwikiname(actorname, lang)
            actorname = actorname.strip()
        if not actorname and skinnameEN != skinname:
            if 'Angel Paratroopers' in skinnameEN:
                actorname = skinname
            else:
                actorname = skinname.split('/')[0]
        actortext = script.get('say', '').strip()
        actortext = re.sub('\[', '【', actortext)
        actortext = re.sub('\]', '】', actortext)
        actortext = re.sub('\|', '', actortext)
        actortext = re.sub('\n', '<br>', actortext)
        if tb:
            skinnameEN = skinnameEN.replace('/OTHER', '')
            skinname = skinname.replace('/OTHER', '')
            actortext = re.sub('\{tb\}|\$\d+', '<{}>'.format(commander[lang]), actortext)
        actorname = re.sub('\{playername\}', commander[lang], actorname)
        actortext = re.sub('\{playername\}', commander[lang], actortext)

        subactors = []
        if 'subActors' in script: # todo: include subactors in output file
            for subactor in script['subActors']:
                if 'actor' in subactor:
                    subskinid = subactor['actor']
                    subskinnameEN = getwikiname(subskinid, 'EN')
                    subskinname = getwikiname(subskinid, lang)
                    print('SUBACTORS:', subskinnameEN, subskinname)
                    subactors.append(subskinnameEN)

        actorname = re.sub('[.·]?改', '', actorname) # kai

        br = []
        if 'bgName' in script and script['bgName'] != bgrn:
            bgrn = script['bgName']
            if bgrn.startswith('star_level_bg_'):
                filename = 'Skin BG {}.png'.format(bgrn[14:])
            else:
                bgmatch = re.match('^bg_(.+?)(?:_(bg|cg_?|cut|n|room)?(\d+))?$', bgrn)
                if bgmatch:
                    bggroups = bgmatch.groups()
                    bgcode = bggroups[0].strip()
                    if bgcode in bgnames:
                        bgtitle = bgnames[bgcode]
                        if bggroups[2]:
                            bgcg = {'cg': 'CG', 'cg_': 'CG', 'cut': 'Cut', 'n': 'Background Part', 'room': 'Room Background'}.get(bggroups[1], 'Background')
                            bgn = bggroups[2]
                            if bgcode in ['bsm', 'bsmre'] and bgcg == 'Background':
                                bgn = int(bgn) + 1
                            filename = 'Memory {} {} {}.png'.format(bgtitle, bgcg, bgn)
                        else:
                            filename = 'Memory {} Background.png'.format(bgtitle)
                    else:
                        filename = bgrn
                        nobgname.add(bgrn)
                else:
                    filename = bgrn + 'HMMMM'
                    nobgname.add(bgrn)
            if bgrn not in ignoredbgnames:
                br.append('[[File:{}|300px]]'.format(filename))
        if 'bgm' in script and script['bgm'] != bgmrn:
            bgmrn = script['bgm']
            br.append('bgm: {}'.format(bgmrn))
        if len(br) > 0:
            lines.append('| [] ' + '<br>'.join(br))

        if 'optionFlag' in script:
            actortext = 'Option {}<br>{}'.format(script['optionFlag'], actortext)

        for nc in book['code'][lang]:
            if not nc.isdigit():
                continue
            skinnameEN = re.sub('{{namecode:{}(:.+?)?}}'.format(nc), book['code']['EN'][nc]['name'], skinnameEN)
            skinname = re.sub('{{namecode:{}(:.+?)?}}'.format(nc), book['code'][lang][nc]['name'], skinname)
            actorname = re.sub('{{namecode:{}(:.+?)?}}'.format(nc), book['code'][lang][nc]['name'], actorname)
            actortext = re.sub('{{namecode:{}(:.+?)?}}'.format(nc), book['code'][lang][nc]['name'], actortext)
            for subactor in subactors:
                subactor = re.sub('{{namecode:{}(:.+?)?}}'.format(nc), book['code'][lang][nc]['name'], subactor)

        if skinnameEN in bannedbanners:
            if not actorname:
                actorname = skinname
            skinname = None
        paintingname = book['skin'][lang].get(str(skinid), {}).get('painting', '')

        # name quickfixes
        if 'TB/' in skinnameEN and skinnameEN != 'TB/Misc':
            skinnameEN = 'TB'
        if 'Navi/' in skinnameEN and skinnameEN != 'Navi/Home Relaxation':
            skinnameEN = 'Navi'
        # why did lora get all the necessary banners???
        
        if re.search('_\d+', paintingname) and '/' not in skinnameEN: # detect if numbered paintingname tried to call itself the default skin
            if (skinnameEN, paintingname) not in mismatches:
                mismatches.add((skinnameEN, paintingname))
                print('WARNING:', skinnameEN, paintingname, 'may have the incorrect skin.')

        skinnameEN = skinnameEN.replace('μ', 'µ').strip() # for muses
        skinnameEN = skinnameEN.replace(':', '').strip() # for arbiters
        actorname = actorname.replace(':', '').strip() # for arbiters
        actorname = re.sub(r'<.+?>', '', actorname) # remove styling
        actortext = re.sub(r'<.+?=.+?>(.+?)</.+?>', '\g<1>', actortext).replace('=', '&#61;') # remove styling and prevent named parameters

        if skinname and not paintingname.endswith('_hei'):
            if actorname == 'LEAVEBLANK':
                lines.append('| []')
            elif actorname in commander.values():
                lines.append('| [O:{}]'.format(commander[lang]))
            elif skinnameEN and actorname and skinnameEN.split('/')[0] != actorname:
                lines.append('| [S:{}:{}]'.format(skinnameEN, actorname))
            else:
                if skinnameEN == '':
                    print('WARNING: Null sprite called for actor {} with id {}.'.format(actorname, skinid))
                lines.append('| [S:{}]'.format(skinnameEN))
            for subactor in subactors:
                lines[-1] += '[S:{}]'.format(subactor)
            lines[-1] += ' {}'.format(actortext)
        elif actorname:
            lines.append('| [O:{}] {}'.format(actorname, actortext))
        elif actortext:
            lines.append('| [] {}'.format(actortext))
        
        if 'options' in script:
            for opti, option in enumerate(script['options']):
                optcon = option['content']
                for nc in book['code'][lang]:
                    if not nc.isdigit():
                        continue
                    optcon = re.sub('{{namecode:{}(:.+?)?}}'.format(nc), book['code'][lang][nc]['name'], optcon)
                lines.append('| [] \'\'\'Option {}\'\'\'<br>{}'.format(option.get('flag', opti + 1), optcon)) # usually Commander

        if 'sequence' in script:
            seqlist = []
            for seq in script['sequence']:
                seqlist.append(re.sub('<.+?>', '', seq[0]).replace('\n', '<br>'))
            seqlistall = '<br>'.join(seqlist).strip()
            if seqlistall:
                lines.append('| [] {}'.format(seqlistall))
    return lines, nobgname

def denamecode(line, lang):
    for nc in book['code'][lang]:
        if not nc.isdigit():
            continue
        line = re.sub('{{namecode:{}(:.+?)?}}'.format(nc), book['code'][lang][nc]['name'], line)
    return line

def build_memory(gid):
    bgs = set()
    lines = ['<tabber>']
    for lang in langs:
        if str(gid) not in book['group'][lang]:
            print('WARNING: Story', gid, 'is not available in', lang, '.')
            continue
        group = book['group'][lang][str(gid)]
        lines += [
            '{} Story='.format(langs[lang]),
            '=== {} ==='.format(group['title'].strip()),
            '{{#tag:tabber|'
        ]
        for i, mid in enumerate(group['memories']):
            memory = book['memory'][lang][str(mid)]
            number = memory['number'] if memory['number'] else i + 1
            linestart = [
                'Chapter {}='.format(number),
                '{{Story',
                '| Title = {}'.format(denamecode(memory['title'], lang).strip()),
                '| Unlock = {}'.format(denamecode(memory['condition'], lang).strip()),
                '| Language = {}'.format(lang)
            ]
            if int(gid) == 98: # Fate Simulation
                linestart[0] = '{}='.format(denamecode(getwikiname(
                    book['story'][lang][memory['story'].lower()]['scripts'][0].get('actor'), # get actor in 1st script
                    lang
                ), lang))
            if int(gid) == 166: # Hall of Fame
                actor = memory['ship_group'] # only hall of fame stories use this parameter
                linestart[0] = '{}='.format(denamecode(getwikiname('{}0'.format(actor), 'EN'), 'EN'))
            lines += linestart
            sid = memory['story']
            if sid.lower() in book['story'][lang]:
                story = book['story'][lang][sid.lower()]
            else: # battle sim
                story = {'scripts': []}
                battle = book['battle'][lang][sid.lower()]
                triggers = []
                for stage in battle['stages']:
                    for wave in stage['waves']:
                        if wave['triggerType'] == 3:
                            triggers.append(wave['triggerParams']['id'])
                for trigger in triggers:
                    story['scripts'] = story['scripts'] + book['story'][lang][trigger.lower()]['scripts']

            if 'scripts' in story:
                scriptlines, nobgname = parse_scripts(story['scripts'], lang, story.get('defaultTb'))
                lines += scriptlines
                bgs = bgs.union(nobgname)
            lines += ['}}', '{{!}}-{{!}}']
        lines.pop()
        lines += ['}}', '|-|']
    lines.pop()

    groupEN = book['group']['EN'][str(gid)]

    lines += [
        '</tabber>',
        '<noinclude>',
        '{{MemoryNavbox}}',
        '</noinclude>',
        '[[Category:{} Memories|{}]]'.format(
            memory_type[groupEN['type']][groupEN['subtype']],
            groupEN['title']
        )
    ]
    print('UNKNOWN BGS:', bgs)
    return '\n'.join(lines) + '\n'

# find stories with certain sprite ids
def get_groupids_by_painting(name):
    '''Find stories that include the specified shipgirl by name, skin name, or skin id.'''
    for skid in book['skin']['EN']:
        if not skid.isdigit():
            continue
        skin = book['skin']['EN'][skid]
        if name.lower() in skin.get('name').lower() or name.lower() in skin.get('painting').lower():
            # skid = skin['ship_group'] # should be the same already
            print('{} ({})'.format(skin.get('name'), skin.get('painting')))
            
            stids = []
            for stid in book['story']['EN']:
                story = book['story']['EN'][stid]
                if skid in str(story): # hacky search
                    stids.append(story['id']) # capitalization difference between stid and story['id']
            mids = []
            for mid in book['memory']['EN']:
                if not mid.isdigit():
                    continue
                memory = book['memory']['EN'][mid]
                if memory.get('story') in stids:
                    mids.append(memory['id']) # mid is str, memory['id'] is int
            titles = set()
            for gid in book['group']['EN']:
                if not gid.isdigit():
                    continue
                group = book['group']['EN'][gid]
                for gmid in group.get('memories', []):
                    if gmid in mids:
                        titles.add(group['title'])
            for title in titles:
                print('-', title)

# manually built lists

commander = {
    'EN': 'Commander',
    'CN': '指挥官',
    'JP': '指揮官',
    '': '{playername}'
}

memory_type = {
    1: {0: 'Campaign'},
    2: {
        1: 'Event',
        2: 'Special',
        3: 'Permanent'
    },
    3: {0: 'Character'},
    4: {0: 'Character'} # Hall of Fame
}

bgnames = {
    'bg_bigbuli': 'The Golden Doubulin',
    # Parallel Superimposition
    'aircraft_future': 'Aircraft Future',
    'aostelab': 'Aoste Lab',
    'camelot': 'Pledge of the Radiant Court',
    'cccpv2': 'Khorovod of Dawn\'s Rime',
    'endingsong': 'Rondo at Rainbow\'s End',
    'highschool_future': 'Highschool Future',
    'port_chongdong': 'Situational Port',
    'port_ny_future': 'New York Port Future',
    'qiongding': 'Skybound Oratorio',
    'roma': 'Aquilifer\'s Ballade',
    'starsea_core': 'Causality Transposition',
    'story': 'Story',
    'story_task': 'Task',
    'story_tower': 'Virtual Tower',
    'wuzang': 'Violet Tempest, Blooming Lycoris',
    'xiangting': 'Ashen Simulacrum',
    'zhedie': 'Parallel Superimposition',
    # Snowrealm Peregrination
    'deepecho': 'Abyssal Refrain',
    'guild_blue': 'Guild Blue',
    'guild_red_n': 'Guild Red Background Part 2',
    'xuejing': 'Snowrealm Peregrination',
    # Zero to Hero
    'mmorpg': 'From Zero to Hero',
    'story_chuansong': 'Fantastical Encounter',
    'story_school': 'School',
    'unnamearea': 'Unnamed Area',
    # Confluence of Nothingness
    'bsm': 'Scherzo of Iron and Blood',
    'bsmre': 'Confluence of Nothingness',
    'xinnong2': 'Dreamwaker\'s Butterfly',
    'fuxiangxian': 'Inverted Orthant',
    'story_tiancheng': 'Crimson Echoes',
    'battle_night': 'Night Battle',
    'underwater': 'Underwater',
    'story_italy': 'Italy',
    # Pledge of the Radiant Court
    'midgard': 'Tower of Transcendence',
    # Reflections of the Oasis
    'alexandria': 'Reflections of the Oasis',
    # Windborne / Wild West
    'tieyiqingfeng': 'Windborne Steel Wings',
    'westdaily': 'Wild West Vacation Log',
    'renaya': 'The Flame-Touched Dagger',
    'banama': 'Microlayer Medley',
    # 'moran': 'Tranquil Sea, Distant Thunder', # unsure if this event is the first appearance; also weird that only _3 is used
    'luoxuan': 'Mirror Involution',
    'story_nagato': 'Ink-Stained Steel Sakura',
    'firedust': 'Revelations of Dust',
    'map_tiancheng': 'Crimson Echoes Map',
    'yunxian': 'Effulgence Before Eclipse',
    'story_outdoor': 'Outdoors',
    'bianzhihua': 'Whence Flowers Bear No Fruit',
    # Ode
    'canghongzhiyan': 'Ode of Everblooming Crimson',
    'port_niuyue': 'New York Port',
    'port_shenbidebao': 'St. Petersburg Port',
    'port_jier': 'Kiel Port',
    'port_talantuo': 'Taranto Port',
    'port_buleisite': 'Brest Port',
    'port_liwupu': 'Liverpool Port',
    'port_chuanwu1': 'Outpost Port Background 1',
    # 'bg_zhuiluo_2': '',
    'burningsea': 'Burning Sea',
    # Dream Park
    'fantasyland': 'Dreamy Day in Dream Park',
    'hms': 'Aurora Noctis',
    'zhuguang': 'Light-Chasing Sea of Stars',
    # Sleeping Sea
    'jufengv1': 'Tempesta and the Fountain of Youth',
    'jufengv2': 'Tempesta and the Sleeping Sea',
    # To LOVE-Ru
    'tolove': 'Dangerous Inventions Incoming!',
    # Substellar
    'yuhui': 'Substellar Crepuscule',
    'daofeng': 'Upon the Shimmering Blue',
    'underheaven': 'The Fool\'s Scales',
    'guild_blue_n': 'Guild Blue Background Part 2',
    # Paradiso
    'shenguang': 'Paradiso of Shackled Light',
    # Valley Hospital
    'deepvalley': 'Letters from Valley Hospital',
    # Tulipa
    'yujin': 'Toward Tulipa\'s Seas',
    # Neversetting Sun
    # 'huiguangzhicheng': '???',
    # Rose
    'villaisland': 'Midsummer Returns! The Villa Reconstruction',
    'gaotaqiangwei': 'A Rose on the High Tower',
    'huiguangzhicheng': 'Light of the Martyrium',
    # 
    'spycity': 'The Neon City Investigator',
    'yumia': 'The Alchemist and the Tower of Horizons',
    'qiyuan': 'Secrets of the Abyss',
    'ninjacity': 'Turmoil in the Ninja Castle',
    'amahara': 'A Dance for Amahara Above',
    'helena': 'Memories in Echo',
    'jufengv3': 'Tempesta and Islas de Libertád',
    'dal1': 'DATE A LANE Background 1',
    'dal2': 'DATE A LANE Background 2',
    'dal3': 'DATE A LANE Background 3',
    'dal4': 'DATE A LANE Background 4',
    'blackfriday': 'The New Sales Campaign Just Dropped!',
    'tianqiong': 'To a Brighter World',
    'guangying': 'Light & Shadow Fashion Shoot!',
    'chunyan': 'Spring Auction Adventure',
    'italyv2': 'Daedalian Hymn',
    'logo_oxs': 'OXS',
    'port_NY_future': 'New York Port Future',
    'manyouzhe': 'The Vagabond\'s Recruitment Plan',
    'doav3': 'Beachside Brilliance',
    'map_doa': 'Vacation Lane Map',
    'hrr': 'Alliance Before the Hagiobull',
    'fujinwan': 'The Opulent! The Glamorous! Luxury Bay!',
    'qimiaoye': 'Miracle by Midnight',
    'baiye': 'Authentic Horror Story Escape from White Night Manor!',
    'escape_manor': 'Authentic Horror Story Escape from White Night Manor! Map',
    'binhaijisu': 'Scorching Summer Wavechasers',
    'xingguangcheng': 'Depths of the Astrarium',
    'logo_croweheed': 'Croweheed',
    'logo_rotwolf': 'Rotwolf',
    'yichangderichangjinxingzhong': 'A Slightly Paranormal State of Affairs',
    'youyingmicheng': 'Tales of the Paranormal',
    'wuaihuilang': 'Tempesta and the Corridor of Fog',
    '2.5ds': 'It\'s Showtime! Angels\' Azur Stage - Club Exhibition',
    'zhenlixueyuan': 'The Transfer Student of Veritas Academy',
    'logo_jinghuan': 'Liga de Pedrería',
    # 'world_shop_bg': 'World Shop', # doesn't work; pattern doesn't match
    'holyiris': 'To You, My Hero',
    # Project Identity
    'project_tb': 'Project Identity TB',
    'project_oceana': 'Project Identity Oceana',
    'project_explorer': 'Project Identity Explorer',
    # Port Backgrounds / Other # need to remove "Memory" prefix and "Background" suffix
    'main_day': 'MainDayBG',
    'main_twilight': 'MainTwilightBG',
    'main_night': 'MainNightBG',
    'story_mikasa': 'Bg mikasa 1',
    'story_room': 'Room',
    'story_nepu1': 'Visitors From Another Dimension Background 1',
    'story_nepu2': 'Visitors From Another Dimension Background 2',
    '': '',
}

ignoredbgnames = [
    'bg_unnamearea_0', # sakura islands map
    'bg_zhuiluo_2', # big lava 'x' island map
    'blackbg',
    'star_level_bg_1100',
    'star_level_bg_1104', # white screen???
    # strategy map plans with markers and stuff
    'storymap_taipingyang',
    'storymap_taipingyang_99',
    'storymap_maliyana',
    'storymap_maliyana_99',
    'bg_moran_3', # dead sakura tree
    'bg_map_northsea',
]

bannedbanners = [
    # 'Dr. Anzeel',
    # 'Dr. Aoste',
    # 'Bon Homme Richard',
    # 'Jintsuu META',
    # 'Yorktown META',
    # 'Arbiter The Devil XV',
    # 'Arbiter The Tower XVI',
    'Star Beast',
    # 'Arbiter The Magician I',
    'Flammi',
    'Error XIII',
]

if 0: # testing
    # gid = get_groupid('Causality')
    # gid = get_groupid('Superimposition')
    # gid = get_groupid('Peregrination')
    gid = get_groupid('Zero')
    mid = build_memory(gid)
    with open('output/story.wiki', 'w', encoding='utf-8') as fp:
        fp.write(mid)

    # get_groupids_by_painting('anzeel') # anjie
    # get_groupids_by_painting('aoste') # aosita
    # get_groupids_by_painting('silver fox') # silverfox
    get_groupids_by_painting('colette') # kelei

    def findeq(key, pattern): # check stories for `=` (named parameter bug)
        checked = [
            'Veiled in White',
            'A Bump in the Rainy Night',
            'Confluence of Nothingness',
            'Prologue',
        ]
        checked404 = [
            'KONGXIANGJIAOHUIDIAN31-3',
            'WORLD508C',
            'WORLD508E',
            'WORLD508G',
        ]

        def getmemory(id, lang, z):
            for mid in book['memory'][lang]:
                memory = book['memory'][lang][mid]
                if memory['story'] == id:
                    for gid in book['group'][lang]:
                        group = book['group'][lang][gid]
                        if memory['id'] in group['memories']:
                            titleEN = book['group']['EN'][gid]['title']
                            print('\t' if titleEN in checked else '', z, lang, titleEN, group['id'], id, say, sep=' | ')
                            return True
            return False

        x = 0
        for lang in langs:
            for sid in book['story'][lang]:
                story = book['story'][lang][sid]
                for script in story.get('scripts', {}):
                    if key in script:
                        say = str(script[key])
                        if re.findall(pattern, say):
                            x += 1
                            if getmemory(story['id'], lang, 'A'):
                                continue
                            breakout = False
                            for bid in book['battle'][lang]:
                                battle = book['battle'][lang][bid]
                                for stage in battle['stages']:
                                    for wave in stage['waves']:
                                        if wave['triggerType'] == 3:
                                            if wave['triggerParams']['id'] == story['id']:
                                                if getmemory(str(battle['id']), lang, 'B'):
                                                    breakout = True
                                                    break
                                        if 'spawn' in wave:
                                            for spawn in wave['spawn']:
                                                if 'phase' in spawn:
                                                    for phase in spawn['phase']:
                                                        if 'story' in phase:
                                                            if phase['story'] == story['id']:
                                                                if getmemory(str(battle['id']), lang, 'C'):
                                                                    breakout = True
                                                                    break
                                        if breakout:
                                            break
                                    if breakout:
                                        break
                                if breakout:
                                    break
                            if breakout:
                                continue
                            print('\t' if story['id'] in checked404 else '', '-', lang, 'NOT FOUND', story['id'], say, sep=' | ')
        print(x)
    findeq('say', '^[^<]*=') # =
    findeq('bgName', 'hongran') # Tranquil Sea, Distant Thunder
    findeq('actor', '900355') # hermit meta
    # findeq('actorName', 'Omitter')

    get_groupids_by_painting('Omitter')
    get_groupids_by_painting('Compiler')
    get_groupids_by_painting('Observer')
    get_groupids_by_painting('Purifier')
    # get_groupids_by_painting('Tester')
    get_groupids_by_painting('unknown1') # Tester

    get_groupids_by_painting('Empress')
    get_groupids_by_painting('Temperance')
    get_groupids_by_painting('Strength')
    get_groupids_by_painting('Hierophant')
    get_groupids_by_painting('Hermit')

    get_groupids_by_painting('TB')
    get_groupids_by_painting('linghangyuan')

def get_story_by(bgName=None, memoryiconName=None):
    sids = []
    if bgName:
        for sid in book['story']['EN']:
            story = book['story']['EN'][sid]
            if 'scripts' in story:
                for chapter in story['scripts']:
                    if 'bgName' in chapter:
                        bg = chapter['bgName']
                        if bgName in bg:
                            sids.append(story['id'])
                            break
    mids = []
    for mid in book['memory']['EN']:
        if not mid.isdigit():
            continue
        if book['memory']['EN'][mid]['story'] in sids or memoryiconName in book['memory']['EN'][mid]['icon']:
            mids.append(int(mid))
    titles = set()
    for gid in book['group']['EN']:
        if not gid.isdigit():
            continue
        for mid in mids:
            if mid in book['group']['EN'][gid]['memories']:
                titles.add(book['group']['EN'][gid]['title'])
    for title in titles:
        print(title)
# get_story_by('tianqiong')

if __name__ == '__main__':
    parser = ArgumentParser()
    parser.add_argument('-d', '--download', action='store_true', help='download data files')
    parser.add_argument('-t', '--title', default='', help='build story by title')
    parser.add_argument('-i', '--index', type=int, default=0, help='index of results to output')
    parser.add_argument('-p', '--painting', default='', help='get story ids by sprite name')
    parser.add_argument('-b', '--background', default='', help='get story titles by background name')
    parser.add_argument('-f', '--folder', default='', help='get story titles by folder name')
    args = parser.parse_args()
    if args.download:
        import buildskinname
        from downloader import dl_story
        buildskinname.main(True)
        dl_story()
    init_book()
    if args.title:
        gid = get_groupid(args.title, args.index)
        mid = build_memory(gid)
        with open('output/story.wiki', 'w', encoding='utf-8') as fp:
            fp.write(mid)
        print('https://azurlane.koumakan.jp/wiki/Memories/{}?action=raw'.format(quote(book['group']['EN'][gid]['title'])))
    if args.painting:
        get_groupids_by_painting(args.painting)
    if args.background:
        get_story_by(bgName=args.background)
    if args.folder:
        get_story_by(memoryiconName=args.folder)
