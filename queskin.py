import os
import json
from root import root
from difflib import Differ
from argparse import ArgumentParser
parser = ArgumentParser()
parser.add_argument('-r', '--read', action='store_true', help='retrieve list of missing skin name list (run cargo query)')
parser.add_argument('-w', '--write', action='store_true', help='fill in missing skin names (edit wiki pages)')
args = parser.parse_args()
if args.write:
    import re
    from uploader import signin, getresult
    alw = signin()
else:
    from mwclient import Site
    alw = Site('azurlane.koumakan.jp')

if args.read: # cannot cargoquery when signed in for some reason
    # https://azurlane.koumakan.jp/wiki/Special:CargoExport?tables=ship_skins&fields=ship_skins.ShipName%2Cship_skins.SkinNameEN%2Cship_skins.SkinNameCN%2Cship_skins.SkinNameJP&where=ship_skins.SkinNameCN+LIKE+%27%3F%25%27+OR+ship_skins.SkinNameJP+LIKE+%27%3F%25%27&format=json
    cargoquery = alw.api('cargoquery',
        tables='ship_skins',
        fields='ship_skins.ShipName,ship_skins.SkinNameEN,ship_skins.SkinNameCN,ship_skins.SkinNameJP',
        where="ship_skins.SkinNameCN LIKE '?%' OR ship_skins.SkinNameJP LIKE '?%'",
        limit='max'
    )
    table = cargoquery['cargoquery']
    os.makedirs('input', exist_ok=True)
    with open('input/missingSkinTLs.json', 'w') as fp:
        json.dump(table, fp, indent=4)
else:
    with open('input/missingSkinTLs.json', 'r') as fp:
        table = json.load(fp)

data = {}
for lang in ['EN', 'CN', 'JP']:
    with open('{}/{}/sharecfgdata/ship_skin_template.json'.format(root, lang), 'r', encoding='utf-8') as fp:
        data[lang] = json.load(fp)
    with open('{}/{}/sharecfg/ship_skin_illustration.json'.format(root, lang), 'r', encoding='utf-8') as fp:
        keepsakes = json.load(fp)
        for i in keepsakes['all']:
            keepsake = keepsakes[str(i)]
            kid = 'K{}'.format(i)
            data[lang][kid] = {
                'name': keepsake['name_illustration'],
                'ship_group': keepsake['ship_id']
            }
            data[lang]['all'].append(kid)

def fillin(dataShip, dataEN, dataCN, dataJP):
    name = '{}/Gallery'.format(dataShip)
    summary = '+{}{}{} for {}'.format(
        'CN' if dataCN else '',
        '&' if dataCN and dataJP else '',
        'JP' if dataJP else '',
        dataEN
    )
    expected = (dataCN != None) + (dataJP != None)
    if args.write:
        page = alw.pages.get(name)
        text = page.text()
        shipskins = re.finditer(r'{{\s*ShipSkin.+?}}', text, re.DOTALL) # assumes no nested template
        
        content = ''
        prevend = 0
        fills = 0
        for shipskin in shipskins:
            span = shipskin.span()
            template = text[span[0]:span[1]]
            if re.search(r'SkinNameEN\s*=\s*{}'.format(dataEN), template):
                filledtemplate = re.sub( # assumes each parameter is on a separate line
                    r'SkinNameCN\s*=.+',
                    'SkinNameCN = {}'.format(dataCN),
                    re.sub(
                        r'SkinNameJP\s*=.+',
                        'SkinNameJP = {}'.format(dataJP),
                        template
                    )
                )
                fills += 1
            else:
                filledtemplate = template
            content += text[prevend:span[0]] + filledtemplate
            prevend = span[1]
        content += text[prevend:]

        diff = list(Differ().compare(text.splitlines(keepends=True), content.splitlines(keepends=True)))
        diff0 = [line[0] for line in diff]
        minus = diff0.count('-')
        plus = diff0.count('+')
        # fills = 999999999 # testing mode; force else
        if fills == 1 and minus == expected and plus == expected:
            response = page.edit(content, summary, True)
            getresult(response, name, 5)
            # exit(0) # testing mode; exit after 1 edit
        else:
            print(''.join(diff))
            print('Fills:', fills)
            print('Minus:', minus)
            print('Plus:', plus)
            print('Exiting early at {}\'s "{}" skin.'.format(dataShip, dataEN))
            exit(0)
    else:
        print('{}: {}'.format(name, summary))
        print('\t{}\t{}'.format(dataCN, dataJP))

errors = []
for tr in table:
    row = tr['title']
    wikiShip = row['ShipName'].strip()
    wikiEN = row['SkinNameEN'].strip()
    wikiJP = row['SkinNameCN'].strip()
    wikiCN = row['SkinNameJP'].strip()
    for id in data['EN']['all']:
        strid = str(id)
        bid = '{}0'.format(data['EN'][strid]['ship_group']) # base ship id
        if bid not in data['EN']:
            continue
        dataShip = data['EN'][bid]['name'].strip()
        dataEN = data['EN'][strid]['name'].strip()
        dataCN = data['CN'][strid]['name'].strip()
        dataJP = data['JP'][strid]['name'].strip()
        if dataShip == wikiShip and dataEN == wikiEN:
            fillin(
                dataShip,
                dataEN,
                None if dataCN == wikiCN else dataCN,
                None if dataJP == wikiJP else dataJP
            )
            break
    else:
        errors.append(('Could not find {}\'s "{}" skin.'.format(wikiShip, wikiEN)))
for error in errors:
    print(error)
