#!/usr/bin/env python

from argparse import ArgumentParser
from re import compile, search, IGNORECASE

from base64 import urlsafe_b64decode
from datetime import datetime
from hashlib import sha1, sha256
from imaplib import IMAP4_SSL, ParseFlags
from io import BytesIO
from os import environ
from pathlib import Path
from os.path import relpath
from zipfile import ZipFile
from xmltodict import parse as xmlparse

from html2text import HTML2Text
from mailparser import parse_from_bytes

from shared import paths, stores
from process_requests import read, write


GREEDY_COUNTER = 1
REQUEST_LIFETIME = 90 # days

HOST = 'imap.gmail.com'
PORT = 993
LOCAL = paths['emails']
REMOTE = 'Requests'


def create_parser():
    parser = ArgumentParser()
    
    parser.add_argument('-d',
                        dest='dump',
                        help='dump emails',
                        action='store_true')
    parser.add_argument('--host',
                        dest='host',
                        help=f"IMAP host (default: '{HOST}')",
                        default=HOST)
    parser.add_argument('--port',
                        dest='port',
                        help=f"IMAP port (default: '{PORT}')",
                        default=PORT)
    parser.add_argument('--user',
                        dest='username',
                        help='IMAP username (defaults to EMAIL_ADDRESS)',
                        default=environ.get('EMAIL_ADDRESS'))
    parser.add_argument('--pass',
                        dest='password',
                        help='IMAP password (defaults to EMAIL_PASSWORD)',
                        default=environ.get('EMAIL_PASSWORD'))
    parser.add_argument('--remote',
                        dest='remote',
                        help=f"remote email folder to parse (default: '{REMOTE}')",
                        default=environ.get('EMAIL_FOLDER') or REMOTE)
    parser.add_argument('--unread',
                        dest='unread',
                        help='keep emails unread in remote folder',
                        action='store_true')
    parser.add_argument('--local',
                        dest='local',
                        help=f"local folder where to dump/parse emails (default: '{relpath(LOCAL)}')",
                        default=paths['emails'])
    parser.add_argument('-p',
                        dest='parse',
                        help='parse dumped emails',
                        action='store_true')
    parser.add_argument('--receipts', type=Path, help='file of previously processed IMAP message IDs')
    parser.add_argument('--acknowledge', action='store_true', help='mark committed receipts as read')
    return parser


def checked(response):
    status, data = response
    if status != 'OK':
        raise RuntimeError(f'IMAP operation failed ({status})')
    return data


def mark_read(mail, uid):
    result = mail.uid('STORE', uid, '+FLAGS.SILENT', r'(\Seen)')
    if result[0] != 'NO':
        checked(result)
        return True

    # Fetching a header without PEEK also sets the Seen flag on a writable mailbox.
    result = mail.uid('FETCH', uid, '(BODY[HEADER.FIELDS (DATE)])')
    if result[0] == 'NO':
        return False
    checked(result)
    result = mail.uid('FETCH', uid, '(FLAGS)')
    if result[0] == 'NO':
        return False
    return any(b'\\Seen' in ParseFlags(row) for row in checked(result) if isinstance(row, bytes))


def dump_emails(host=HOST, port=PORT, username=None, password=None, local=LOCAL,
                remote=REMOTE, unread=False, receipts=(), acknowledge=False):
    if not username or not password:
        raise ValueError('IMAP username and password are required')

    files = []
    unconfirmed = 0
    folder = Path(local)
    if not acknowledge:
        folder.mkdir(parents=True, exist_ok=True)
    with IMAP4_SSL(host, int(port)) as mail:
        mail.login(username, password)
        mailbox = '"' + remote.replace('\\', '\\\\').replace('"', '\\"') + '"'
        checked(mail.select(mailbox, readonly=unread and not acknowledge))
        validity = mail.response('UIDVALIDITY')[1][0]
        if not validity or not validity.isdigit():
            raise RuntimeError('IMAP server did not return UIDVALIDITY')
        namespace = '\0'.join((host, str(port), username, remote, validity.decode())).encode()
        uids = checked(mail.uid('SEARCH', None, 'UNSEEN'))[0].split()
        for uid in uids:
            receipt = sha256(namespace + b'\0' + uid).hexdigest()
            if receipt in receipts:
                if acknowledge and not mark_read(mail, uid):
                    unconfirmed += 1
                continue
            if acknowledge:
                continue
            data = checked(mail.uid('FETCH', uid, '(BODY.PEEK[])'))
            body = next((part[1] for part in data if isinstance(part, tuple)), None)
            if body is None:
                raise RuntimeError('IMAP message disappeared during fetch')
            path = folder / f'{receipt}.eml'
            path.write_bytes(body)
            files.append(path)
            if not unread and not mark_read(mail, uid):
                raise RuntimeError('IMAP server did not confirm the read flag')
    if unconfirmed:
        warning = '::warning::' if environ.get('GITHUB_ACTIONS') == 'true' else 'Warning: '
        print(f'{warning}Read flag unconfirmed for {unconfirmed} processed messages. '
              'Unread messages will be retried on the next acknowledgement.')
    return files


def parse_request(raw):
    mail = parse_from_bytes(raw)
    sender = mail.from_[0][1]
    date = mail.date.replace(tzinfo=None)
    pattern = compile(r'[a-zA-Z0-9._]+/[a-zA-Z0-9._$]+')
    if mail.attachments:
        payload = urlsafe_b64decode(mail.attachments[0]['payload'])
        with ZipFile(BytesIO(payload)) as archive:
            xml = xmlparse(archive.read('appfilter.xml'), process_comments=True)['resources']
        component = search(r'ComponentInfo\{([^}]+)\}', xml['item']['@component'], IGNORECASE)
        if not component or not pattern.fullmatch(component[1]):
            raise ValueError('Invalid component')
        compinfo = component[1]
        name = xml.get('#comment') or compinfo.split('/')[0]
    else:
        text = HTML2Text()
        text.ignore_links = True
        compinfo = next((word for word in text.handle(mail.body).split() if pattern.fullmatch(word)), None)
        if not compinfo:
            raise ValueError('Missing component')
        name = compinfo.split('/')[0]
    return sender, date, name, compinfo


def parse_emails(local=LOCAL, files=None):
    now = datetime.now()
    requests = read(paths['requests'])
    expired = [key for key, value in requests.items() if (now - value['reql']).days > REQUEST_LIFETIME]
    for key in expired:
        del requests[key]

    greedy_users = {}
    handled = set()
    changed = bool(expired)
    for path in files if files is not None else sorted(Path(local).glob('*.eml')):
        raw = path.read_bytes()
        try:
            sender, date, name, compinfo = parse_request(raw)
        except Exception as error:
            # Parser exceptions can contain private mail contents.
            warning = '::warning::' if environ.get('GITHUB_ACTIONS') == 'true' else 'Warning: '
            print(f'{warning}Skipped malformed request ({type(error).__name__})', flush=True)
            continue

        handled.add(path.stem)
        if greedy_users.get(sender, 0) > GREEDY_COUNTER:
            continue
        greedy_users.setdefault(sender, 1)
        if compinfo in requests:
            greedy_users[sender] += 1
            request = requests[compinfo]
            request['reqt'] += 1
            request['reql'] = max(request['reql'], date)
        else:
            package = compinfo.split('/')[0]
            requests[compinfo] = {
                'name': name, 'reqt': 1, 'reql': date,
                'hash': sha1(compinfo.encode()).hexdigest(),
                'urls': [url.format(package) for url in stores],
            }
        changed = True
    if changed:
        write(paths['requests'], requests)
    return handled


if __name__ == '__main__':
    parser = create_parser()
    args = parser.parse_args()
    if args.receipts and not (args.acknowledge or (args.dump and args.parse)):
        parser.error('--receipts requires --acknowledge or both -d and -p')
    if args.acknowledge and (not args.receipts or args.dump or args.parse):
        parser.error('--acknowledge requires --receipts and runs separately from -d and -p')

    receipts = set(args.receipts.read_text().splitlines()) if args.receipts else set()
    files = None
    mailbox = dict(host=args.host, port=args.port, username=args.username, password=args.password,
                   local=args.local, remote=args.remote)
    if args.dump or args.acknowledge:
        files = dump_emails(**mailbox, unread=args.unread or args.parse,
                            receipts=receipts, acknowledge=args.acknowledge)
    if args.parse:
        handled = parse_emails(args.local, files)
        if args.dump and handled and not args.receipts and not args.unread:
            dump_emails(**mailbox, receipts=handled, acknowledge=True)
        if args.receipts and handled:
            args.receipts.write_text(''.join(f'{key}\n' for key in sorted(receipts | handled)))
