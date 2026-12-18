import os
import shutil
import re
import json
from time import sleep
from mwclient import Site

with open('output/skinname.json', 'r', encoding='utf-8') as fp:
    shipnames = json.load(fp)

def signin(): # use https://azurlane.koumakan.jp/wiki/Special:BotPasswords
    global alw
    if 'alw' not in globals():
        alw = Site('azurlane.koumakan.jp')
    if not alw.logged_in:
        with open('input/username', 'r') as fp:
            username = fp.read().strip()
        with open('input/password', 'r') as fp:
            password = fp.read().strip()
        alw.login(username, password)
    return alw

def getresult(response, pageid):
    result = response.get('result', 'Unknown')
    if result == 'Unknown':
        result = response.get('upload', {}).get('result', 'Unknown')
    print('{}: {}'.format(result, pageid))
    if result != 'Success':
        print(response)
    return result

def uploadimage(path, content='', summary='', ignore=False):
    with open(path, 'rb') as fp:
        pathsplit = path.split('/')
        response = alw.upload(fp, pathsplit[-1], content, ignore=ignore, comment=summary)
        result = getresult(response, pathsplit[-1])
        if result == 'Success':
            os.makedirs('Texture2D/_UPLOADED_/{}'.format('/'.join(pathsplit[1:-1])), exist_ok=True)
            shutil.move(path, 'Texture2D/_UPLOADED_/{}'.format('/'.join(pathsplit[1:])))
    sleep(0.5)

def updateimage(path, summary='update'):
    uploadimage(path, '', summary, True)

def cleanup():
    for root, dirs, files in os.walk('Texture2D'):
        if root != 'Texture2D' and '.DS_Store' in files: # for mac
            os.remove('{}/.DS_Store'.format(root))
            files.remove('.DS_Store')
        if len(dirs) + len(files) <= 0:
            os.rmdir(root)

def movepage(name, newname, reason=''):
    page = alw.pages.get(name)
    response = page.move(newname, reason)
    getresult(response, newname)
    sleep(1)
    response2 = page.append('{{delete}}')
    getresult(response2, name)
    sleep(1)

def editpage(name, content, summary=''):
    page = alw.pages.get(name)
    response = page.edit(content, summary, True)
    getresult(response, name)
    sleep(5)

ships = []
for paintingname in shipnames: # base names only
    if '_' not in re.sub(
        r'^vtuber_|_(alter|younv|idol|super|ger|cv|jp|doa|shanluan|tolove)$',
        '',
        paintingname
    ): # hololive|meta|child|muse|bulin|yorck|amagi|niizuki|collabs
        ships.append(shipnames[paintingname])
ships.sort(key=lambda ship: len(ship), reverse=True)

trash = [
    'CNBanner',
    'CNChibi',
    'CNChibiIcon', # redundant
    'CNIcon',
    'CNShipyardIcon',
    'Form2Chibi',
    'Form2ChibiIcon', # redundant
    'KeepsakeSelectIcon',
    'KeepsakeShopIcon',
    'NPC',
    'Shadow',
]

patterns = {
    r'/activitybanner/': '[[Category:Event banners]]',
    r'/activitymedal/': '[[Category:Commemorative Album stickers]]',
    r'/bg/Skin BG': '[[Category:Skin Backgrounds]]',
    r'/bg/Memory .+ Background \d+\.png': '[[Category:Memory backgrounds]]',
    r'/bg/Memory .+ CG \d+\.png': '[[Category:Memory artwork]]',
    r'/chatframe4display/': '[[Category:Chat styles]]', # TODO; not definite yet
    r'/collectionfileillustration/': '[[Category:Collection Archives images]]',
    r'/combatuistyle/': '[[Category:Battle UI previews]]',
    r'/commanderhrz/': '[[Category:Meowfficer images]]',
    r'/commandericon/': '[[Category:Meowfficer images]]',
    r'/commanderpainting/': '[[Category:Meowfficer images]]',
    r'/commanderskillicon/': '[[Category:Meowfficer skill icons]]',
    # r'/crusingwindow/': '[[Category:Event banners]]', # discontinued after Season 23
    r'/emoji': '[[Category:Chat stickers]]',
    r'/equips/EquipSkinIcon': '[[Category:Equipment Skins]]',
    r'/equips/\d+\.png': '[[Category:EQUIPMENTTYPE]]',
    r'/gallerypic/': '[[Category:Gallery Artwork]]', # only if it's exclusive to the gallery
    r'/gamehallicon/': '[[Category:Arcade banners]]',
    r'/iconframe/': '[[Category:Portrait frames]]',
    r'/iconframe4display/': '[[Category:Portrait frames]]',
    r'/islandskillicon/': '[[Category:Island Planner icons]]',
    r'/levelmap/': '[[Category:Campaign]]',
    r'/loadingbg/': '[[Category:Loading Screens]]',
    r'/mainuibanner/': '[[Category:Event banners]]',
    r'/mangapic/': '[[Category:Comics]]',
    r'/MEDALLION/': '[[Category:Medallions]]',
    r'/medalalbum/': '[[Category:Commemorative Album thumbnails]]',
    r'/memoryicon/.+Memory\.png': '[[Category:Character Memory folders]]',
    r'/memoryicon/': '[[Category:Memory thumbnails]]',
    r'/props/All(EQ)?SUnit\d*\.png': '[[Category:Resource icons]]',
    r'/props/BattleUI': '[[Category:Shop icons]]',
    r'/props/CombatDataPack\d*\.png': '[[Category:Resource icons]]',
    r'/props/Stickers \d+\.png': '[[Category:Chat stickers]]',
    r'/props/UR Voucher .+\.png': '[[Category:Event point icons]]',
    r'/props/.+ Pt\.png': '[[Category:Event point icons]]',
    r'/props/.+ GearSkinBox\.png': '[[Category:Equipment skin boxes]]',
    r'/props/.+ SelectionSkinBox\.png': '[[Category:Equipment skin boxes]]',
    # r'/SHIP/': '{{SkinFileData|SHIPGIRLNAME}}', # handled separately
    r'/skillicon/': '[[Category:Ship skill icons]]',
    r'/spweapon/': '[[Category:Augment Module]]',
    r'/strategyicon/': '[[Category:Buff icons]]',
}

if __name__ == '__main__':
    py = 'from uploader import signin, uploadimage, updateimage, cleanup\nsignin()'
    lastroot = None
    lastship = None
    for root, dirs, files in os.walk('Texture2D'):
        if re.match(r'(Texture2D|Sprite)[/\\](_UPLOADED_|ui)([/\\].+)?', root):
            continue
        if root != lastroot:
            py += '\n'
            lastroot = root
        files.sort() # for mac
        for file in files:
            if file.endswith('.jpg') or file.endswith('.png'):
                path = '{}/{}'.format(root.replace('\\', '/'), file)
                content = ''
                if re.search(r'/SHIP/', path):
                    content = '{{SkinFileData|SHIPGIRLNAME}}'
                    for ship in ships:
                        if re.search(r'/SHIP/{}'.format(re.escape(ship)), path):
                            content = '{{{{SkinFileData|{}}}}}'.format(ship)
                            break
                    if ship != lastship:
                        if lastship:
                            py += '\n'
                        lastship = ship
                    for suffix in trash:
                        if suffix in path:
                            py += '# '
                            break
                else:
                    for pattern in patterns:
                        if re.search(pattern, path):
                            content = patterns[pattern]
                            break
                py += 'uploadimage(\'{}\', \'{}\')\n'.format(
                    path.replace('\'', '\\\''),
                    content.replace('\'', '\\\'')
                ).replace(', \'\'', '')
    py += '\ncleanup()\n'
    with open('UPLOADING.py', 'w', encoding='utf-8') as fp:
        fp.write(py)

'''
Notes on Names, Data Templates, and Categories

SHIP Images
    {{SkinFileData|<Ship Name>}}
Skill Icon
    [[Category:Ship skill icons]]
Event Buff Icon
    [[Category:Buff icons]]

Siren Images
    Key Visual
        [[Category:Sirens]]
    Banner
        [[Category:Siren banner images]]
    Square Icon
        [[Category:Siren icons]]
    Chibi
        [[Category:Siren Chibi]]
    Chibi Icon
        [[Category:Siren Chibi icons]]
Human Images
    Key Visual
        [[Category:Humans]]
    Banner
        [[Category:Human banner images]]
    Square Icon
        [[Category:Human icons]]

Backgrounds
    star_level_bg_<BG ID>.png
        Skin BG <BG ID>.png
        [[Category:Skin Backgrounds]]
    bg_<Event ID>_<#>.png
        Memory <Event Name> Background <#>.png
        [[Category:Memory backgrounds]]
    bg_<Event ID>_cg<#>.png
        Memory <Event Name> CG <#>.png
        [[Category:Memory artwork]]
Event Point Icon
    <Name> Pt.png
    [[Category:Event point icons]]
Trust Point Icon
    <Ship Name> Pt.png
    [[Category:Event point icons]]
Retrofit Material Icon
    <Name>.png
    [[Category:Retrofit material icons]]

Event Banner
    <Event Name> Event Banner EN.jpg
    [[Category:Event banners]]
Permanent Event Banner
    <Event Name> Permanent Event Banner.jpg
    [[Category:Permanent event banners]]
Blueprint Completion Plan
    PR<Season Number> Catchup <Ship Name> Event Banner EN.jpg
    [[Category:Event banners]]
Cruise Mission Menu
    Cruise Missions Season <Season Number>.png
    [[Category:Event banners]]
Loading Screen
    Bg <YYYY>.<MM>.<DD> <Index>.png
    [[Category:Loading Screens]]
Manga / Comic
    [[Category:Comics]]

Memory Icon
    Memory <Story Title>.png
    [[Category:Memory thumbnails]]
Character Memory Folder
    <Ship Name>Memory.png
    [[Category:Character Memory folders]]
Hall of Fame Memory Icon
    <Ship Name>HallofFame.png
    [[Category:Memory thumbnails]]
Secret CD
    <Ship Name>Secret.png
Commemorative Album Icon
    Album <Event Name>.png
    [[Category:Commemorative Album thumbnails]]

Operation Siren Collection Archives Pictures
    [[Category:Collection Archives images]]

Commemorative Album Sticker
    [[Category:Commemorative Album stickers]]
Medallions
    <Medal Name> <Medal Rank>.png
    [[Category:Medallions]]

Gear / Equipment Skin
    [[Category:Equipment Skins]]
Gear / Equipment Skin Box
    <Box Name> GearSkinBox.png
    {{ItemData|Props/<File Name>|<Box ID>|Gear Skin Box (<Box Name>)}}
    [[Category:Equipment skin boxes]]
Gear / Equipment Skin Box (ALL)
    <Box Name> SelectionSkinBox.png
    {{ItemData|Props/<File Name>|<Box ID>|Selection Gear Skin Box (<Box Name>)}}
    [[Category:Equipment skin boxes]]

Augment
    [[Category:Augment Module]]
Gear / Equipment
    <Gear ID>.png
    check equip_data_statistics.json for gear categories
    [[Category:Auxiliary]]
    [[Category:Cargo]]
    [[Category:Depth Charge]]
    [[Category:Equipment]]
    [[Category:Sonar]]
    [[Category:AA Gun]]
    [[Category:BB Gun]]
    [[Category:CA Gun]]
    [[Category:CB Gun]]
    [[Category:CL Gun]]
    [[Category:DD Gun]]
    [[Category:ASW Bomber]]
    [[Category:Dive Bomber]]
    [[Category:Fighter]]
    [[Category:Seaplane]]
    [[Category:Torpedo Bomber]]
    [[Category:Submarine Torpedo]]
    [[Category:Torpedo]]
    sometimes:
        [[Category:Research-only Equipment]]

Portrait Frame
    <Frame ID>.png
    [[Category:Portrait frames]]

Sticker Set Icon
    Stickers <Prop ID>.png

Research Blueprint
    <Ship Name>SUnit.png
    no category
Research Blueprint (ALL)
    AllSUnit<Series Number>.png
    [[Category:Resource icons]]
Research Equipment Blueprint
    AllEQSUnit<Series Number>.png
    [[Category:Resource icons]]
Research Combat Data Packs
    CombatDataPack<Series Number>.png
    [[Category:Resource icons]]

META Crystal
    <Ship Name> METACrystal.png
UR Voucher
    UR Voucher <Ship Name>.png
    [[Category:Event point icons]]

Arcade Games
    <Game Name> Arcade Banner.png
    [[Category:Arcade banners]]

Akashi Shop Icons
    [[Category:Shop icons]]

Battle UI
    [[Category:Battle UI previews]]

Miscellaneous
    [[Category:Resource icons]]
'''
