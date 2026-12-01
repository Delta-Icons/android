import io
import os
import runpy
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from datetime import datetime, timedelta, timezone
from email.message import EmailMessage
from email.utils import format_datetime
from pathlib import Path
from unittest.mock import patch
from zipfile import ZipFile

import yaml


SCRIPTS = Path(__file__).resolve().parents[1]


def message(body, attachment=False):
    mail = EmailMessage()
    mail['From'] = 'sender@example.invalid'
    mail['Date'] = format_datetime(datetime.now(timezone.utc))
    mail.set_content(body)
    if attachment:
        data = io.BytesIO()
        with ZipFile(data, 'w') as archive:
            archive.writestr('appfilter.xml', '<resources><!--Attached App-->'
                             '<item component="ComponentInfo{org.attached/.Main}" /></resources>')
        mail.add_attachment(data.getvalue(), maintype='application', subtype='zip', filename='icons.zip')
    return mail.as_bytes()


class MailTests(unittest.TestCase):
    def setUp(self):
        self.enterContext(patch.object(sys, 'path', [str(SCRIPTS), *sys.path]))
        import shared
        self.root = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.requests = self.root / 'requests.yml'
        self.requests.write_text('{}')
        self.enterContext(patch.dict(shared.paths, requests=str(self.requests)))
        self.receipts = self.root / 'receipts'
        self.receipts.touch()
        self.enterContext(patch.dict(os.environ, EMAIL_ADDRESS='fixture', EMAIL_PASSWORD='fixture'))
        self.mail = self.enterContext(patch('imaplib.IMAP4_SSL')).return_value.__enter__.return_value
        self.mail.select.return_value = ('OK', [])
        self.mail.response.return_value = ('UIDVALIDITY', [b'100'])
        self.mail.uid.side_effect = self.uid
        self.unseen = {}

    def uid(self, command, *args):
        if command == 'SEARCH':
            self.assertEqual(args, (None, 'UNSEEN'))
            return 'OK', [b' '.join(self.unseen)]
        if command == 'FETCH':
            self.assertEqual(args[1], '(BODY.PEEK[])')
            return 'OK', [(b'', self.unseen[args[0]])]
        self.assertEqual((command, *args[1:]), ('STORE', '+FLAGS.SILENT', r'(\Seen)'))
        del self.unseen[args[0]]
        return 'OK', []

    def invoke(self, *args):
        argv = ['process_emails.py', '--local', str(self.root / 'emails'), '--receipts', str(self.receipts), *args]
        with patch.object(sys, 'argv', argv), redirect_stdout(io.StringIO()) as log:
            runpy.run_path(str(SCRIPTS / argv[0]), run_name='__main__')
        return log.getvalue()

    def test_failed_push_then_failed_acknowledgement(self):
        self.unseen = {b'10': message('request', attachment=True), b'11': message('org.text/.Main'),
                       b'12': message('private malformed content')}
        log = self.invoke('-d', '-p')
        self.assertIn('malformed', log)
        self.assertNotIn('private malformed content', log)
        self.assertEqual(len(self.unseen), 3)
        # A failed push leaves the next checkout at the old state.
        self.requests.write_text('{}')
        self.receipts.write_text('')
        self.invoke('-d', '-p')
        saved = self.requests.read_text()
        data = yaml.safe_load(saved)
        self.assertEqual(data['org.text/.Main']['name'], 'org.text')
        self.assertEqual(data['org.attached/.Main']['name'], 'Attached App')
        # A successful push followed by a failed acknowledgement leaves mail unread.
        self.invoke('-d', '-p')
        self.assertEqual(self.requests.read_text(), saved)
        self.assertEqual(data['org.text/.Main']['reqt'], 1)
        self.unseen[b'13'] = message('org.later/.Main')
        self.invoke('--acknowledge')
        self.assertEqual(set(self.unseen), {b'12', b'13'})

    def test_store_refusal_falls_back_and_retries_only_unconfirmed_mail(self):
        self.unseen = {b'1': message('org.one/.Main'), b'2': message('org.two/.Main'),
                       b'3': message('org.three/.Main')}
        self.invoke('-d', '-p')
        committed = self.requests.read_bytes()

        def refused(command, *args):
            if command == 'STORE' and args[0] != b'3':
                return 'NO', [b'private server diagnostic']
            if command == 'FETCH' and args[1] == '(BODY[HEADER.FIELDS (DATE)])':
                if args[0] == b'1':
                    del self.unseen[b'1']
                return 'OK', []
            if command == 'FETCH' and args[1] == '(FLAGS)':
                flags = b'' if args[0] in self.unseen else b'\\Seen'
                return 'OK', [b'1 (FLAGS (' + flags + b') UID ' + args[0] + b')']
            return self.uid(command, *args)

        self.mail.uid.side_effect = refused
        log = self.invoke('--acknowledge')
        self.assertIn('unconfirmed for 1', log)
        self.assertNotIn('private server diagnostic', log)
        self.assertEqual(set(self.unseen), {b'2'})
        self.mail.uid.side_effect = self.uid
        self.invoke('-d', '-p')
        self.invoke('--acknowledge')
        self.assertFalse(self.unseen)
        self.assertEqual(self.requests.read_bytes(), committed)

    def test_empty_mailbox_expires_old_requests(self):
        self.requests.write_text(yaml.safe_dump({'org.old/.Main': {
            'reqt': 1, 'reql': datetime.now() - timedelta(days=91)}}))
        self.invoke('-p', '-d')
        self.assertEqual(yaml.safe_load(self.requests.read_text()), {})

    def test_dump_can_be_called_without_cli_arguments(self):
        from process_emails import dump_emails

        self.unseen[b'1'] = message('org.text/.Main')
        files = dump_emails(username='fixture', password='fixture', local=self.root, remote='Test Folder')
        self.mail.select.assert_called_once_with('"Test Folder"', readonly=False)
        self.assertEqual(len(files), 1)
        self.assertTrue(files[0].is_file())
        self.assertFalse(self.unseen)
