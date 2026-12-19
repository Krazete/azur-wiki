import json
from root import root
from argparse import ArgumentParser
parser = ArgumentParser()
parser.add_argument('-e', '--edit', action='store_true', help='enable wiki editing')
args = parser.parse_args()
if args.edit:
    import re
    from uploader import signin, getresult
    alw = signin()
else:
    from mwclient import Site
    alw = Site('azurlane.koumakan.jp')

# https://azurlane.koumakan.jp/wiki/Special:CargoExport?tables=ship_skins&fields=ship_skins.ShipName%2Cship_skins.SkinNameEN%2Cship_skins.SkinNameCN%2Cship_skins.SkinNameJP&where=ship_skins.SkinNameCN+LIKE+%27%3F%25%27+OR+ship_skins.SkinNameJP+LIKE+%27%3F%25%27&format=json
cargoquery = alw.api('cargoquery',
    tables='ship_skins',
    fields='ship_skins.ShipName,ship_skins.SkinNameEN,ship_skins.SkinNameCN,ship_skins.SkinNameJP',
    where="ship_skins.SkinNameCN LIKE '?%' OR ship_skins.SkinNameJP LIKE '?%'",
    limit='max'
)
table = cargoquery['cargoquery']

data = {}
for lang in ['EN', 'CN', 'JP']:
    with open('{}/{}/sharecfgdata/ship_skin_template.json'.format(root, lang), 'r', encoding='utf-8') as fp:
        data[lang] = json.load(fp)

def fillin(dataShip, dataEN, dataCN, dataJP):
    name = '{}/Gallery'.format(dataShip)
    summary = '+{}{}{} for {}'.format(
        'CN' if dataCN else '',
        '&' if dataCN and dataJP else '',
        'JP' if dataJP else '',
        dataEN
    )
    if args.edit:
        page = alw.pages.get(name)
        text = page.text()
        shipskins = re.finditer(r'{{\s*?ShipSkin.+?SkinName(?:CN|JP)\s*?=\s*?\?.*?}}', p, re.DOTALL) # assumes no nested template
        
        content = ''
        prevend = 0
        for shipskin in shipskins:
            span = shipskin.span()
            content += text[prevend:span[0]] + re.sub(
                r'',
                '',
                text[span[0]:span[1]]
            )
            prevend = span[1]
        content += text[prevend:]

        print(name, content, summary, sep='\n'); exit(0)
        response = page.edit(content, summary, True)
        getresult(response, name, 5)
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
        errors.append(('Could not find "{}" for {}.'.format(wikiEN, wikiShip)))
for error in errors:
    print(error)
