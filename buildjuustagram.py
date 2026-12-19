import os
import json
import requests
from argparse import ArgumentParser
from root import root

langs = {
    'EN': 'English',
    'CN': 'Chinese',
    'JP': 'Japanese'
}
ins = {
    'chat_group': {},
    'chat_language': {},
    'language': {},
    'npc_template': {},
    'redpackage': {},
    'ship_group_template': {},
    'template': {},
}

def init_book():
    '''Initializes `child` object with JSON files downloaded from al-json repo.'''
    subpaths = {
        'ShareCfg/activity_ins_chat_group': 'group',
        'ShareCfg/activity_ins_chat_language': 'group',
        'ShareCfg/activity_ins_language': 'group',
        'ShareCfg/activity_ins_npc_template': 'group',
        'ShareCfg/activity_ins_redpackage': 'group',
        'ShareCfg/activity_ins_ship_group_template': 'group',
        'ShareCfg/activity_ins_template': 'group',
    }
    for lang in langs:
        for subpath in subpaths:
            cat = subpaths[subpath]
            path = '{}/{}.json'.format(lang, subpath)
            with open(root + path, 'r', encoding='utf-8') as fp:
                book.setdefault(cat, {})
                book[cat][lang] = json.load(fp)
        if tb:
            for i in range(1000, 2000):
                book['skin'][lang][str(i)] = {
                    'ship_group': 90284,
                    'shop_type_id': 9999
                }

def download_photos(i, j):
    with open(root + 'EN/ShareCfg/activity_ins_template.json', 'rb') as fp:
        ins = json.load(fp)
    for iid in ins:
        if iid != 'all':
            post = ins[iid]

            pid = str(post.get('id', -1))
            mid = post.get('message_persist', 'ins_-1')[4:]
            url = post.get('picture_persist', '')
            ext = url.split('.')[-1]

            if not url:
                if iid == pid == mid:
                    print('NOTE: Post {} has no photo.'.format(iid))
                else:
                    print('NOTE: Post {}/{:-<1}/{:-<1} has no photo.'.format(iid, pid, mid))
                continue

            id = iid
            if not iid == pid == mid:
                print('NOTE: Key/ID/Persist do not match ({}/{:-<1}/{:-<1}).'.format(iid, pid, mid), end=' ')
                if mid != '-1':
                    print('Using post key.')
                    id = iid
                elif pid != '-1':
                    print('Using post id.')
                    id = pid
                else:
                    print('Using message_persist.')
                    id = mid

            path = 'output/ins/Juustagram {}.{}'.format(id, ext)
            if not os.path.isfile(path):
                photo = requests.get(url).content
                os.makedirs('output/ins', exist_ok=True)
                with open(path, 'wb') as fp:
                    fp.write(photo)
                    print('DONE: {}'.format(path))

if __name__ == '__main__':
    parser = ArgumentParser()
    parser.add_argument('-d', '--download', action='store_true', help='download data files')
    parser.add_argument('-p', '--photos', action='store_true', help='download juustagram photos')
    parser.add_argument('-r', '--range', help='specify range of juustagram photos to download (e.g. 69-420)')
    args = parser.parse_args()
    if args.download:
        from downloader import update
        update(['CN', 'EN', 'JP'], [
            'ShareCfg/activity_ins_chat_group',
            'ShareCfg/activity_ins_chat_language',
            'ShareCfg/activity_ins_language',
            'ShareCfg/activity_ins_npc_template',
            'ShareCfg/activity_ins_redpackage',
            'ShareCfg/activity_ins_ship_group_template',
            'ShareCfg/activity_ins_template'
        ])
    if args.photos:
        if args.range:
            i, j = args.range.split('-')
            download_photos(int(i), int(j))
        else:
            download_photos()
