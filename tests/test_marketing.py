import io
import json
import unittest
from unittest.mock import patch, MagicMock

import requests

from paubox.paubox import PauboxApiClient


HOST = 'https://test.api/v1/email'
CONTACT_ID = '0192f0c4-0000-7000-8000-000000000001'
SEGMENT_ID = '0192f0c4-0000-7000-8000-000000000002'
TOPIC_ID = '0192f0c4-0000-7000-8000-000000000003'
BROADCAST_ID = '0192f0c4-0000-7000-8000-000000000004'
AUTOMATION_ID = '0192f0c4-0000-7000-8000-000000000005'
RUN_ID = '0192f0c4-0000-7000-8000-000000000006'
IMPORT_ID = '0192f0c4-0000-7000-8000-000000000007'
EXPORT_ID = '0192f0c4-0000-7000-8000-000000000008'
PROPERTY_ID = '0192f0c4-0000-7000-8000-000000000009'
VERSION_ID = '0192f0c4-0000-7000-8000-00000000000a'
FOLDER_ID = '0192f0c4-0000-7000-8000-00000000000b'


def mock_response(status=200, body=None):
    resp = MagicMock()
    resp.status_code = status
    resp.headers = {'Content-Type': 'application/json'}
    resp.text = json.dumps(body if body is not None else {})
    resp.content = resp.text.encode()
    resp.raise_for_status = MagicMock()
    return resp


def error_response(status, name, message):
    resp = requests.models.Response()
    resp.status_code = status
    resp._content = json.dumps({'statusCode': status, 'name': name, 'message': message}).encode()
    resp.headers['Content-Type'] = 'application/json'
    resp.url = HOST + '/contacts'
    return resp


def raw_error_response(status, body):
    resp = requests.models.Response()
    resp.status_code = status
    resp._content = json.dumps(body).encode()
    resp.headers['Content-Type'] = 'application/json'
    resp.url = HOST + '/contacts'
    return resp


ROUTES = [
    ('list_contacts', (), 'get', '/contacts'),
    ('create_contact', ('jane@example.com',), 'post', '/contacts'),
    ('get_contact', (CONTACT_ID,), 'get', '/contacts/' + CONTACT_ID),
    ('update_contact', (CONTACT_ID,), 'patch', '/contacts/' + CONTACT_ID),
    ('delete_contact', (CONTACT_ID,), 'delete', '/contacts/' + CONTACT_ID),
    ('restore_contact', (CONTACT_ID,), 'post', '/contacts/' + CONTACT_ID + '/restore'),
    ('list_contact_segments', (CONTACT_ID,), 'get', '/contacts/' + CONTACT_ID + '/segments'),
    ('add_contact_to_segment', (CONTACT_ID, SEGMENT_ID), 'post', '/contacts/' + CONTACT_ID + '/segments/' + SEGMENT_ID),
    ('remove_contact_from_segment', (CONTACT_ID, SEGMENT_ID), 'delete', '/contacts/' + CONTACT_ID + '/segments/' + SEGMENT_ID),
    ('list_contact_topics', (CONTACT_ID,), 'get', '/contacts/' + CONTACT_ID + '/topics'),
    ('update_contact_topics', (CONTACT_ID, []), 'patch', '/contacts/' + CONTACT_ID + '/topics'),
    ('list_contact_activity', (CONTACT_ID,), 'get', '/contacts/' + CONTACT_ID + '/activity'),
    ('get_contact_engagement', (CONTACT_ID,), 'get', '/contacts/' + CONTACT_ID + '/engagement'),
    ('list_contact_consent_history', (CONTACT_ID,), 'get', '/contacts/' + CONTACT_ID + '/consent-history'),
    ('list_contact_properties', (), 'get', '/contact-properties'),
    ('create_contact_property', ('plan', 'string'), 'post', '/contact-properties'),
    ('get_contact_property', (PROPERTY_ID,), 'get', '/contact-properties/' + PROPERTY_ID),
    ('update_contact_property', (PROPERTY_ID,), 'patch', '/contact-properties/' + PROPERTY_ID),
    ('delete_contact_property', (PROPERTY_ID,), 'delete', '/contact-properties/' + PROPERTY_ID),
    ('list_contact_imports', (), 'get', '/contacts/imports'),
    ('create_contact_import', ('contacts.csv', 'text/csv', 10), 'post', '/contacts/imports'),
    ('get_contact_import', (IMPORT_ID,), 'get', '/contacts/imports/' + IMPORT_ID),
    ('preview_contact_import', (IMPORT_ID,), 'get', '/contacts/imports/' + IMPORT_ID + '/preview'),
    ('start_contact_import', (IMPORT_ID, {'email': 'Email'}), 'post', '/contacts/imports/' + IMPORT_ID + '/start'),
    ('list_segments', (), 'get', '/segments'),
    ('create_segment', ('Pro plan',), 'post', '/segments'),
    ('preview_segment', ({'type': 'and', 'rules': []},), 'post', '/segments/preview'),
    ('get_segment_metrics', (), 'get', '/segments/metrics'),
    ('get_segment', (SEGMENT_ID,), 'get', '/segments/' + SEGMENT_ID),
    ('update_segment', (SEGMENT_ID,), 'patch', '/segments/' + SEGMENT_ID),
    ('delete_segment', (SEGMENT_ID,), 'delete', '/segments/' + SEGMENT_ID),
    ('list_segment_contacts', (SEGMENT_ID,), 'get', '/segments/' + SEGMENT_ID + '/contacts'),
    ('add_segment_form', (SEGMENT_ID, 'form-1'), 'post', '/segments/' + SEGMENT_ID + '/forms'),
    ('remove_segment_form', (SEGMENT_ID, 'form-1'), 'delete', '/segments/' + SEGMENT_ID + '/forms/form-1'),
    ('list_topics', (), 'get', '/topics'),
    ('create_topic', ('Product news', 'opt_in'), 'post', '/topics'),
    ('get_topic', (TOPIC_ID,), 'get', '/topics/' + TOPIC_ID),
    ('update_topic', (TOPIC_ID,), 'patch', '/topics/' + TOPIC_ID),
    ('delete_topic', (TOPIC_ID,), 'delete', '/topics/' + TOPIC_ID),
    ('list_events', (), 'get', '/events'),
    ('create_event', ('plan_upgraded',), 'post', '/events'),
    ('send_event', ('plan_upgraded',), 'post', '/events/send'),
    ('get_event', ('plan_upgraded',), 'get', '/events/plan_upgraded'),
    ('update_event', ('plan_upgraded', {}), 'patch', '/events/plan_upgraded'),
    ('delete_event', ('plan_upgraded',), 'delete', '/events/plan_upgraded'),
    ('list_broadcasts', (), 'get', '/broadcasts'),
    ('create_broadcast', (SEGMENT_ID, 'news@example.com', 'Hi'), 'post', '/broadcasts'),
    ('get_broadcast_metrics', (), 'get', '/broadcasts/metrics'),
    ('get_broadcast', (BROADCAST_ID,), 'get', '/broadcasts/' + BROADCAST_ID),
    ('update_broadcast', (BROADCAST_ID,), 'patch', '/broadcasts/' + BROADCAST_ID),
    ('delete_broadcast', (BROADCAST_ID,), 'delete', '/broadcasts/' + BROADCAST_ID),
    ('duplicate_broadcast', (BROADCAST_ID,), 'post', '/broadcasts/' + BROADCAST_ID + '/duplicate'),
    ('get_broadcast_audience', (BROADCAST_ID,), 'get', '/broadcasts/' + BROADCAST_ID + '/audience'),
    ('preview_broadcast', (BROADCAST_ID,), 'post', '/broadcasts/' + BROADCAST_ID + '/preview'),
    ('send_broadcast_test', (BROADCAST_ID, ['qa@example.com']), 'post', '/broadcasts/' + BROADCAST_ID + '/test'),
    ('send_broadcast', (BROADCAST_ID,), 'post', '/broadcasts/' + BROADCAST_ID + '/send'),
    ('cancel_broadcast', (BROADCAST_ID,), 'post', '/broadcasts/' + BROADCAST_ID + '/cancel'),
    ('list_broadcast_recipients', (BROADCAST_ID, 'opened'), 'get', '/broadcasts/' + BROADCAST_ID + '/recipients'),
    ('list_broadcast_clicked_links', (BROADCAST_ID,), 'get', '/broadcasts/' + BROADCAST_ID + '/clicked-links'),
    ('list_automations', (), 'get', '/automations'),
    ('create_automation', ('Upgrade follow-up',), 'post', '/automations'),
    ('get_automation_metrics', (), 'get', '/automations/metrics'),
    ('get_automation', (AUTOMATION_ID,), 'get', '/automations/' + AUTOMATION_ID),
    ('update_automation', (AUTOMATION_ID,), 'patch', '/automations/' + AUTOMATION_ID),
    ('delete_automation', (AUTOMATION_ID,), 'delete', '/automations/' + AUTOMATION_ID),
    ('duplicate_automation', (AUTOMATION_ID,), 'post', '/automations/' + AUTOMATION_ID + '/duplicate'),
    ('stop_automation', (AUTOMATION_ID,), 'post', '/automations/' + AUTOMATION_ID + '/stop'),
    ('list_automation_runs', (AUTOMATION_ID,), 'get', '/automations/' + AUTOMATION_ID + '/runs'),
    ('get_automation_run', (AUTOMATION_ID, RUN_ID), 'get', '/automations/' + AUTOMATION_ID + '/runs/' + RUN_ID),
    ('list_exports', (), 'get', '/exports'),
    ('create_export', ('contacts',), 'post', '/exports'),
    ('get_export', (EXPORT_ID,), 'get', '/exports/' + EXPORT_ID),
    ('list_audit_log', (), 'get', '/audit-log'),
    ('get_settings', (), 'get', '/settings'),
    ('update_settings', (), 'patch', '/settings'),
    ('list_templates', (), 'get', '/templates'),
    ('create_template', ('Welcome', '<p>Hi</p>'), 'post', '/templates'),
    ('get_template', ('welcome',), 'get', '/templates/welcome'),
    ('update_template', ('welcome',), 'patch', '/templates/welcome'),
    ('delete_template', ('welcome',), 'delete', '/templates/welcome'),
    ('publish_template', ('welcome',), 'post', '/templates/welcome/publish'),
    ('duplicate_template', ('welcome',), 'post', '/templates/welcome/duplicate'),
    ('render_template', ('welcome',), 'post', '/templates/welcome/render'),
    ('revert_template', ('welcome', VERSION_ID), 'post', '/templates/welcome/revert'),
    ('list_template_versions', ('welcome',), 'get', '/templates/welcome/versions'),
    ('get_template_version', ('welcome', VERSION_ID), 'get', '/templates/welcome/versions/' + VERSION_ID),
    ('list_template_folders', (), 'get', '/template-folders'),
    ('create_template_folder', ('Newsletters',), 'post', '/template-folders'),
    ('get_template_folder', (FOLDER_ID,), 'get', '/template-folders/' + FOLDER_ID),
    ('update_template_folder', (FOLDER_ID, 'Archive'), 'patch', '/template-folders/' + FOLDER_ID),
    ('delete_template_folder', (FOLDER_ID,), 'delete', '/template-folders/' + FOLDER_ID),
    ('list_suppressions', (), 'get', '/suppressions'),
    ('create_suppression', ('jane@example.com',), 'post', '/suppressions'),
    ('get_suppression', ('jane@example.com',), 'get', '/suppressions/jane@example.com'),
    ('delete_suppression', ('jane@example.com',), 'delete', '/suppressions/jane@example.com'),
    ('add_suppressions', (['jane@example.com'],), 'post', '/suppressions/batch/add'),
    ('remove_suppressions', (['jane@example.com'],), 'post', '/suppressions/batch/remove'),
]


class TestMarketingRoutes(unittest.TestCase):
    def setUp(self):
        self.client = PauboxApiClient(api_key='test_key', host=HOST)

    def test_every_operation_calls_its_route_with_the_email_api_key(self):
        self.assertEqual(len(ROUTES), 97)
        for name, args, method, path in ROUTES:
            with self.subTest(name=name):
                with patch('paubox.paubox.requests.' + method) as mock_call:
                    mock_call.return_value = mock_response(body={'object': 'x', 'id': 'y'})
                    getattr(self.client, name)(*args)
                    mock_call.assert_called_once()
                    self.assertEqual(mock_call.call_args[0][0], HOST + path)
                    headers = mock_call.call_args[1]['headers']
                    self.assertEqual(headers['Authorization'], 'Token token=test_key')


class TestContacts(unittest.TestCase):
    def setUp(self):
        self.client = PauboxApiClient(api_key='test_key', host=HOST)

    @patch('paubox.paubox.requests.post')
    def test_create_contact_sends_required_and_optional_fields(self, mock_post):
        mock_post.return_value = mock_response(201, {'object': 'contact', 'id': CONTACT_ID})
        resp = self.client.create_contact(
            'jane@example.com', first_name='Jane', properties={'plan': 'pro'}
        )
        self.assertEqual(resp.to_dict, {'object': 'contact', 'id': CONTACT_ID})
        self.assertEqual(mock_post.call_args[1]['json'], {
            'email': 'jane@example.com',
            'first_name': 'Jane',
            'properties': {'plan': 'pro'},
        })

    @patch('paubox.paubox.requests.get')
    def test_list_contacts_paging_and_filters(self, mock_get):
        mock_get.return_value = mock_response(body={'object': 'list', 'has_more': True, 'data': [{'id': CONTACT_ID}]})
        resp = self.client.list_contacts(
            limit=100, after=CONTACT_ID, deleted=False, status=['subscribed', 'unsubscribed']
        )
        self.assertTrue(resp.to_dict['has_more'])
        self.assertEqual(mock_get.call_args[1]['params'], {
            'limit': 100,
            'after': CONTACT_ID,
            'deleted': 'false',
            'status': 'subscribed,unsubscribed',
        })

    @patch('paubox.paubox.requests.get')
    def test_list_omits_unset_paging_params(self, mock_get):
        mock_get.return_value = mock_response(body={'object': 'list', 'has_more': False, 'data': []})
        self.client.list_contacts(before=CONTACT_ID)
        self.assertEqual(mock_get.call_args[1]['params'], {'before': CONTACT_ID})

    @patch('paubox.paubox.requests.get')
    def test_contact_addressed_by_email(self, mock_get):
        mock_get.return_value = mock_response(body={'object': 'contact', 'id': CONTACT_ID})
        self.client.get_contact('jane@example.com')
        self.assertEqual(mock_get.call_args[0][0], HOST + '/contacts/jane@example.com')

    @patch('paubox.paubox.requests.delete')
    def test_delete_contact_returns_delete_envelope(self, mock_delete):
        envelope = {'object': 'contact', 'id': CONTACT_ID, 'deleted': True}
        mock_delete.return_value = mock_response(body=envelope)
        resp = self.client.delete_contact(CONTACT_ID)
        self.assertEqual(resp.to_dict, envelope)
        self.assertTrue(resp.to_dict['deleted'])

    @patch('paubox.paubox.requests.get')
    def test_path_segments_are_encoded(self, mock_get):
        mock_get.return_value = mock_response()
        self.client.get_contact('a/b?c#d')
        self.assertEqual(mock_get.call_args[0][0], HOST + '/contacts/a%2Fb%3Fc%23d')

    @patch('paubox.paubox.requests.get')
    def test_dot_segments_and_empty_ids_are_rejected(self, mock_get):
        for value in ('', '.', '..', None):
            with self.subTest(value=value):
                with self.assertRaises(ValueError):
                    self.client.get_contact(value)
        mock_get.assert_not_called()

    @patch('paubox.paubox.requests.delete')
    @patch('paubox.paubox.requests.get')
    def test_dot_segments_are_rejected_in_every_position(self, mock_get, mock_delete):
        for value in ('.', '..'):
            with self.subTest(value=value):
                with self.assertRaises(ValueError):
                    self.client.remove_contact_from_segment(CONTACT_ID, value)
                with self.assertRaises(ValueError):
                    self.client.remove_segment_form(SEGMENT_ID, value)
                with self.assertRaises(ValueError):
                    self.client.get_template(value)
                with self.assertRaises(ValueError):
                    self.client.get_suppression(value)
        mock_get.assert_not_called()
        mock_delete.assert_not_called()

    @patch('paubox.paubox.requests.get')
    def test_space_is_encoded_as_percent_20(self, mock_get):
        mock_get.return_value = mock_response()
        self.client.get_event('order placed')
        self.assertEqual(mock_get.call_args[0][0], HOST + '/events/order%20placed')

    @patch('paubox.paubox.requests.get')
    def test_list_broadcast_recipients_requires_type(self, mock_get):
        with self.assertRaises(TypeError):
            self.client.list_broadcast_recipients(BROADCAST_ID)
        for value in ('', None):
            with self.subTest(value=value):
                with self.assertRaises(ValueError):
                    self.client.list_broadcast_recipients(BROADCAST_ID, value)
        mock_get.assert_not_called()

    @patch('paubox.paubox.requests.patch')
    def test_update_contact_topics(self, mock_patch):
        mock_patch.return_value = mock_response(body={'object': 'contact', 'id': CONTACT_ID})
        topics = [{'id': TOPIC_ID, 'subscription': 'opt_out'}]
        self.client.update_contact_topics('jane@example.com', topics)
        self.assertEqual(mock_patch.call_args[1]['json'], {'topics': topics})

    @patch('paubox.paubox.requests.patch')
    def test_update_contact_passes_null_to_clear_a_property(self, mock_patch):
        mock_patch.return_value = mock_response(body={'object': 'contact', 'id': CONTACT_ID})
        self.client.update_contact(CONTACT_ID, properties={'plan': None})
        self.assertEqual(mock_patch.call_args[1]['json'], {'properties': {'plan': None}})


class TestContactPropertiesAndImports(unittest.TestCase):
    def setUp(self):
        self.client = PauboxApiClient(api_key='test_key', host=HOST)

    @patch('paubox.paubox.requests.post')
    def test_create_contact_property(self, mock_post):
        mock_post.return_value = mock_response(201, {'object': 'contact_property', 'id': PROPERTY_ID})
        self.client.create_contact_property('plan', 'string', label='Plan', fallback_value='free')
        self.assertEqual(mock_post.call_args[1]['json'], {
            'key': 'plan', 'type': 'string', 'label': 'Plan', 'fallback_value': 'free',
        })

    @patch('paubox.paubox.requests.post')
    def test_create_contact_import(self, mock_post):
        mock_post.return_value = mock_response(201, {'object': 'contact_import', 'id': IMPORT_ID, 'status': 'awaiting_upload'})
        resp = self.client.create_contact_import('contacts.csv', 'text/csv', 48213)
        self.assertEqual(resp.to_dict['status'], 'awaiting_upload')
        self.assertEqual(mock_post.call_args[1]['json'], {
            'file_name': 'contacts.csv', 'content_type': 'text/csv', 'size_bytes': 48213,
        })

    @patch('paubox.paubox.requests.post')
    def test_start_contact_import(self, mock_post):
        mock_post.return_value = mock_response(body={'object': 'contact_import', 'id': IMPORT_ID})
        self.client.start_contact_import(IMPORT_ID, {'email': 'Email'}, on_conflict='skip')
        self.assertEqual(mock_post.call_args[1]['json'], {
            'column_map': {'email': 'Email'}, 'on_conflict': 'skip',
        })

    @patch('paubox.paubox.requests.post')
    def test_upload_contact_import_is_multipart(self, mock_post):
        mock_post.return_value = mock_response(201, {'object': 'contact_import', 'id': IMPORT_ID})
        file = io.BytesIO(b'Email\njane@example.com\n')
        self.client.upload_contact_import(
            file,
            column_map={'email': 'Email'},
            on_conflict='upsert',
            trigger_automations=True,
        )
        kwargs = mock_post.call_args[1]
        self.assertEqual(mock_post.call_args[0][0], HOST + '/contacts/imports')
        self.assertIs(kwargs['files']['file'], file)
        self.assertEqual(kwargs['data'], {
            'column_map': '{"email": "Email"}',
            'on_conflict': 'upsert',
            'trigger_automations': 'true',
        })
        self.assertNotIn('Content-Type', kwargs['headers'])
        self.assertEqual(kwargs['headers']['Authorization'], 'Token token=test_key')


class TestSegmentsTopicsEvents(unittest.TestCase):
    def setUp(self):
        self.client = PauboxApiClient(api_key='test_key', host=HOST)

    @patch('paubox.paubox.requests.post')
    def test_create_segment_with_filter(self, mock_post):
        mock_post.return_value = mock_response(201, {'object': 'segment', 'id': SEGMENT_ID})
        rule = {'type': 'rule', 'field': 'contact.properties.plan', 'operator': 'eq', 'value': 'pro'}
        self.client.create_segment('Pro plan', filter=rule)
        self.assertEqual(mock_post.call_args[1]['json'], {'name': 'Pro plan', 'filter': rule})

    @patch('paubox.paubox.requests.get')
    def test_segment_metrics_joins_array_params(self, mock_get):
        mock_get.return_value = mock_response(body={'object': 'segment_metrics'})
        self.client.get_segment_metrics(metrics=['all_contacts', 'subscribers'], dimensions=['segment'], segment_id=[SEGMENT_ID])
        self.assertEqual(mock_get.call_args[1]['params'], {
            'metrics': 'all_contacts,subscribers',
            'dimensions': 'segment',
            'segment_id': SEGMENT_ID,
        })

    @patch('paubox.paubox.requests.post')
    def test_add_segment_form(self, mock_post):
        mock_post.return_value = mock_response(201, {'object': 'segment', 'id': SEGMENT_ID})
        self.client.add_segment_form(SEGMENT_ID, 'form-1')
        self.assertEqual(mock_post.call_args[1]['json'], {'form_id': 'form-1'})

    @patch('paubox.paubox.requests.post')
    def test_create_topic(self, mock_post):
        mock_post.return_value = mock_response(201, {'object': 'topic', 'id': TOPIC_ID})
        self.client.create_topic('Product news', 'opt_in', visibility='public')
        self.assertEqual(mock_post.call_args[1]['json'], {
            'name': 'Product news', 'default_subscription': 'opt_in', 'visibility': 'public',
        })

    @patch('paubox.paubox.requests.delete')
    def test_delete_topic_envelope(self, mock_delete):
        mock_delete.return_value = mock_response(body={'object': 'topic', 'id': TOPIC_ID, 'deleted': True})
        self.assertTrue(self.client.delete_topic(TOPIC_ID).to_dict['deleted'])

    @patch('paubox.paubox.requests.post')
    def test_send_event(self, mock_post):
        mock_post.return_value = mock_response(202, {'object': 'event', 'event': 'plan_upgraded', 'contact_id': CONTACT_ID})
        resp = self.client.send_event('plan_upgraded', email='jane@example.com', payload={'plan': 'pro'})
        self.assertEqual(resp.status_code, 202)
        self.assertEqual(mock_post.call_args[1]['json'], {
            'event': 'plan_upgraded', 'email': 'jane@example.com', 'payload': {'plan': 'pro'},
        })

    @patch('paubox.paubox.requests.get')
    def test_list_events_system_flag(self, mock_get):
        mock_get.return_value = mock_response(body={'object': 'list', 'has_more': False, 'data': []})
        self.client.list_events(system=True, limit=5)
        self.assertEqual(mock_get.call_args[1]['params'], {'system': 'true', 'limit': 5})


class TestBroadcastsAndAutomations(unittest.TestCase):
    def setUp(self):
        self.client = PauboxApiClient(api_key='test_key', host=HOST)

    @patch('paubox.paubox.requests.post')
    def test_create_broadcast_maps_from(self, mock_post):
        mock_post.return_value = mock_response(201, {'object': 'broadcast', 'id': BROADCAST_ID})
        self.client.create_broadcast(SEGMENT_ID, 'news@example.com', 'October', name='October update', html='<p>Hi</p>')
        self.assertEqual(mock_post.call_args[1]['json'], {
            'segment_id': SEGMENT_ID,
            'from': 'news@example.com',
            'subject': 'October',
            'name': 'October update',
            'html': '<p>Hi</p>',
        })

    @patch('paubox.paubox.requests.patch')
    def test_update_broadcast_maps_from_keyword(self, mock_patch):
        mock_patch.return_value = mock_response(body={'object': 'broadcast', 'id': BROADCAST_ID})
        self.client.update_broadcast(BROADCAST_ID, from_='team@example.com', subject='New')
        self.assertEqual(mock_patch.call_args[1]['json'], {'from': 'team@example.com', 'subject': 'New'})

    @patch('paubox.paubox.requests.post')
    def test_send_broadcast(self, mock_post):
        mock_post.return_value = mock_response(body={'object': 'broadcast', 'id': BROADCAST_ID, 'status': 'scheduled'})
        resp = self.client.send_broadcast(BROADCAST_ID, scheduled_at='in 2 hours', expected_recipients_count=1200)
        self.assertEqual(resp.to_dict['status'], 'scheduled')
        self.assertEqual(mock_post.call_args[1]['json'], {
            'scheduled_at': 'in 2 hours', 'expected_recipients_count': 1200,
        })

    @patch('paubox.paubox.requests.post')
    def test_send_broadcast_now_sends_empty_body(self, mock_post):
        mock_post.return_value = mock_response(body={'object': 'broadcast', 'id': BROADCAST_ID, 'status': 'queued'})
        self.client.send_broadcast(BROADCAST_ID)
        self.assertEqual(mock_post.call_args[1]['json'], {})

    @patch('paubox.paubox.requests.post')
    def test_cancel_broadcast(self, mock_post):
        mock_post.return_value = mock_response(body={'object': 'broadcast', 'id': BROADCAST_ID, 'status': 'draft'})
        self.assertEqual(self.client.cancel_broadcast(BROADCAST_ID).to_dict['status'], 'draft')

    @patch('paubox.paubox.requests.post')
    def test_send_broadcast_test(self, mock_post):
        mock_post.return_value = mock_response(body={'object': 'broadcast_test'})
        self.client.send_broadcast_test(BROADCAST_ID, ['qa@example.com'], test_values={'first_name': 'Q'})
        self.assertEqual(mock_post.call_args[1]['json'], {
            'to': ['qa@example.com'], 'test_values': {'first_name': 'Q'},
        })

    @patch('paubox.paubox.requests.get')
    def test_broadcast_metrics_params(self, mock_get):
        mock_get.return_value = mock_response(body={'object': 'broadcast_metrics'})
        self.client.get_broadcast_metrics(
            start_date='2026-10-01', granularity='weekly', metrics=['sent', 'opened'], broadcast_id=[BROADCAST_ID]
        )
        self.assertEqual(mock_get.call_args[1]['params'], {
            'start_date': '2026-10-01',
            'granularity': 'weekly',
            'metrics': 'sent,opened',
            'broadcast_id': BROADCAST_ID,
        })

    @patch('paubox.paubox.requests.get')
    def test_list_broadcast_recipients_filters(self, mock_get):
        mock_get.return_value = mock_response(body={'object': 'list', 'has_more': False, 'data': []})
        self.client.list_broadcast_recipients(BROADCAST_ID, type='clicked', url='https://example.com/x', limit=50)
        self.assertEqual(mock_get.call_args[0][0], HOST + '/broadcasts/' + BROADCAST_ID + '/recipients')
        self.assertEqual(mock_get.call_args[1]['params'], {
            'type': 'clicked', 'url': 'https://example.com/x', 'limit': 50,
        })

    @patch('paubox.paubox.requests.post')
    def test_create_automation(self, mock_post):
        mock_post.return_value = mock_response(201, {'object': 'automation', 'id': AUTOMATION_ID})
        steps = [{'key': 'start', 'type': 'trigger', 'config': {'event_name': 'plan_upgraded'}}]
        self.client.create_automation('Upgrade follow-up', steps=steps, connections=[])
        self.assertEqual(mock_post.call_args[1]['json'], {
            'name': 'Upgrade follow-up', 'steps': steps, 'connections': [],
        })

    @patch('paubox.paubox.requests.post')
    def test_stop_automation_cancel_runs(self, mock_post):
        mock_post.return_value = mock_response(body={'object': 'automation', 'id': AUTOMATION_ID, 'status': 'disabled'})
        self.client.stop_automation(AUTOMATION_ID, cancel_runs=True)
        self.assertEqual(mock_post.call_args[1]['json'], {'cancel_runs': True})
        self.client.stop_automation(AUTOMATION_ID)
        self.assertEqual(mock_post.call_args[1]['json'], {})

    @patch('paubox.paubox.requests.get')
    def test_automation_metrics_and_runs(self, mock_get):
        mock_get.return_value = mock_response(body={'object': 'list', 'has_more': False, 'data': []})
        self.client.get_automation_metrics(automation_id=[AUTOMATION_ID, RUN_ID], timezone='America/New_York')
        self.assertEqual(mock_get.call_args[1]['params'], {
            'automation_id': AUTOMATION_ID + ',' + RUN_ID, 'timezone': 'America/New_York',
        })
        self.client.list_automation_runs(AUTOMATION_ID, status='running', after=RUN_ID)
        self.assertEqual(mock_get.call_args[1]['params'], {'status': 'running', 'after': RUN_ID})


class TestExportsAuditSettings(unittest.TestCase):
    def setUp(self):
        self.client = PauboxApiClient(api_key='test_key', host=HOST)

    @patch('paubox.paubox.requests.post')
    def test_create_export(self, mock_post):
        mock_post.return_value = mock_response(202, {'object': 'export', 'id': EXPORT_ID, 'status': 'queued'})
        resp = self.client.create_export('contacts', segment_id=SEGMENT_ID, layout='classic')
        self.assertEqual(resp.to_dict['status'], 'queued')
        self.assertEqual(mock_post.call_args[1]['json'], {
            'type': 'contacts', 'segment_id': SEGMENT_ID, 'layout': 'classic',
        })

    @patch('paubox.paubox.requests.get')
    def test_list_audit_log_filters(self, mock_get):
        mock_get.return_value = mock_response(body={'object': 'list', 'has_more': False, 'data': []})
        self.client.list_audit_log(action='broadcast.scheduled', start_date='2026-10-01', limit=50)
        self.assertEqual(mock_get.call_args[1]['params'], {
            'action': 'broadcast.scheduled', 'start_date': '2026-10-01', 'limit': 50,
        })

    @patch('paubox.paubox.requests.patch')
    def test_update_settings(self, mock_patch):
        mock_patch.return_value = mock_response(body={'object': 'settings'})
        business = {'company_name': 'Acme', 'physical_address': '1 Main St'}
        resp = self.client.update_settings(business=business)
        self.assertEqual(resp.to_dict['object'], 'settings')
        self.assertEqual(mock_patch.call_args[1]['json'], {'business': business})


class TestTemplatesAndSuppressions(unittest.TestCase):
    def setUp(self):
        self.client = PauboxApiClient(api_key='test_key', host=HOST)

    @patch('paubox.paubox.requests.post')
    def test_create_template_maps_from_keyword(self, mock_post):
        mock_post.return_value = mock_response(201, {'object': 'template', 'id': 'tpl'})
        self.client.create_template('Welcome', '<p>Hi</p>', alias='welcome', from_='team@example.com')
        self.assertEqual(mock_post.call_args[1]['json'], {
            'name': 'Welcome', 'html': '<p>Hi</p>', 'alias': 'welcome', 'from': 'team@example.com',
        })

    @patch('paubox.paubox.requests.get')
    def test_list_templates_folder_and_paging(self, mock_get):
        mock_get.return_value = mock_response(body={'object': 'list', 'has_more': False, 'data': []})
        self.client.list_templates(folder_id=FOLDER_ID, limit=10)
        self.assertEqual(mock_get.call_args[1]['params'], {'folder_id': FOLDER_ID, 'limit': 10})

    @patch('paubox.paubox.requests.post')
    def test_render_and_revert_template(self, mock_post):
        mock_post.return_value = mock_response(body={'object': 'template'})
        self.client.render_template('welcome', variables={'first_name': 'Jane'})
        self.assertEqual(mock_post.call_args[1]['json'], {'variables': {'first_name': 'Jane'}})
        self.client.revert_template('welcome', VERSION_ID)
        self.assertEqual(mock_post.call_args[1]['json'], {'version_id': VERSION_ID})

    @patch('paubox.paubox.requests.post')
    def test_create_template_folder(self, mock_post):
        mock_post.return_value = mock_response(201, {'object': 'template_folder', 'id': FOLDER_ID})
        self.client.create_template_folder('Newsletters')
        self.assertEqual(mock_post.call_args[1]['json'], {'name': 'Newsletters'})

    @patch('paubox.paubox.requests.get')
    def test_list_suppressions_filters(self, mock_get):
        mock_get.return_value = mock_response(body={'object': 'list', 'has_more': False, 'data': []})
        self.client.list_suppressions(origin='manual', reason='bounce', limit=25)
        self.assertEqual(mock_get.call_args[1]['params'], {'origin': 'manual', 'reason': 'bounce', 'limit': 25})

    @patch('paubox.paubox.requests.post')
    def test_create_and_batch_add_suppressions(self, mock_post):
        mock_post.return_value = mock_response(201, {'object': 'suppression', 'id': 'sup'})
        self.client.create_suppression('jane@example.com', reason='manual')
        self.assertEqual(mock_post.call_args[1]['json'], {'email': 'jane@example.com', 'reason': 'manual'})
        self.client.add_suppressions(['a@example.com', 'b@example.com'])
        self.assertEqual(mock_post.call_args[1]['json'], {'emails': ['a@example.com', 'b@example.com']})

    @patch('paubox.paubox.requests.post')
    def test_remove_suppressions_by_emails_or_ids(self, mock_post):
        mock_post.return_value = mock_response(body={'object': 'list', 'data': []})
        self.client.remove_suppressions(emails=['a@example.com'])
        self.assertEqual(mock_post.call_args[1]['json'], {'emails': ['a@example.com']})
        self.client.remove_suppressions(ids=[CONTACT_ID])
        self.assertEqual(mock_post.call_args[1]['json'], {'ids': [CONTACT_ID]})

    @patch('paubox.paubox.requests.post')
    def test_remove_suppressions_needs_exactly_one_selector(self, mock_post):
        with self.assertRaises(ValueError):
            self.client.remove_suppressions()
        with self.assertRaises(ValueError):
            self.client.remove_suppressions(emails=['a@example.com'], ids=[CONTACT_ID])
        mock_post.assert_not_called()

    @patch('paubox.paubox.requests.delete')
    def test_delete_suppression_envelope(self, mock_delete):
        envelope = {'object': 'suppression', 'id': 'sup', 'deleted': True}
        mock_delete.return_value = mock_response(body=envelope)
        self.assertEqual(self.client.delete_suppression('jane@example.com').to_dict, envelope)


class TestMarketingErrors(unittest.TestCase):
    def setUp(self):
        self.client = PauboxApiClient(api_key='test_key', host=HOST)

    @patch('builtins.print')
    @patch('paubox.paubox.requests.post')
    def test_error_envelope_raises_http_error_keeping_name(self, mock_post, _print):
        mock_post.return_value = error_response(409, 'conflict', 'a contact with this email already exists')
        with self.assertRaises(requests.exceptions.HTTPError) as ctx:
            self.client.create_contact('jane@example.com')
        error = ctx.exception
        self.assertEqual(error.response.status_code, 409)
        self.assertEqual(error.response.json()['name'], 'conflict')
        self.assertEqual(error.response.json()['statusCode'], 409)

    @patch('builtins.print')
    @patch('paubox.paubox.requests.get')
    def test_validation_error(self, mock_get, _print):
        mock_get.return_value = error_response(422, 'validation_error', '`limit`: must be between 1 and 100')
        with self.assertRaises(requests.exceptions.HTTPError) as ctx:
            self.client.list_contacts(limit=500)
        self.assertEqual(ctx.exception.response.json()['name'], 'validation_error')

    @patch('builtins.print')
    @patch('paubox.paubox.requests.get')
    def test_marketing_bad_key_body(self, mock_get, _print):
        mock_get.return_value = raw_error_response(
            403, {'statusCode': 403, 'name': 'invalid_api_key', 'message': 'API key is invalid'}
        )
        with self.assertRaises(requests.exceptions.HTTPError) as ctx:
            self.client.list_contacts()
        error = ctx.exception
        self.assertEqual(error.name, 'invalid_api_key')
        self.assertEqual(error.message, 'API key is invalid')
        self.assertIsNone(error.title)
        self.assertIsNone(error.details)
        self.assertEqual(error.code, 403)

    @patch('builtins.print')
    @patch('paubox.paubox.requests.post')
    @patch('paubox.paubox.requests.get')
    def test_errors_list_bad_key_body(self, mock_get, mock_post, _print):
        body = {'errors': [{
            'code': 401,
            'details': 'Access token is missing or does not match endpoint username',
            'title': 'Invalid Access Token',
        }]}
        mock_get.return_value = raw_error_response(401, body)
        mock_post.return_value = raw_error_response(401, body)
        calls = [
            lambda: self.client.list_templates(),
            lambda: self.client.create_template_folder('Folder'),
            lambda: self.client.add_suppressions(['a@example.com']),
        ]
        for call in calls:
            with self.subTest(call=call):
                with self.assertRaises(requests.exceptions.HTTPError) as ctx:
                    call()
                error = ctx.exception
                self.assertEqual(error.response.status_code, 401)
                self.assertEqual(error.name, 'Invalid Access Token')
                self.assertEqual(error.title, 'Invalid Access Token')
                self.assertEqual(error.details, 'Access token is missing or does not match endpoint username')
                self.assertEqual(error.message, 'Access token is missing or does not match endpoint username')
                self.assertEqual(error.code, 401)

    @patch('builtins.print')
    @patch('paubox.paubox.requests.get')
    def test_non_json_error_body(self, mock_get, _print):
        resp = requests.models.Response()
        resp.status_code = 502
        resp._content = b'<html>Bad Gateway</html>'
        resp.url = HOST + '/contacts'
        mock_get.return_value = resp
        with self.assertRaises(requests.exceptions.HTTPError) as ctx:
            self.client.list_contacts()
        error = ctx.exception
        self.assertIsNone(error.name)
        self.assertIsNone(error.message)
        self.assertIsNone(error.code)

    @patch('builtins.print')
    @patch('paubox.paubox.requests.delete')
    def test_not_found(self, mock_delete, _print):
        mock_delete.return_value = error_response(404, 'not_found', 'segment not found')
        with self.assertRaises(requests.exceptions.HTTPError) as ctx:
            self.client.delete_segment(SEGMENT_ID)
        self.assertEqual(ctx.exception.response.json()['name'], 'not_found')
        self.assertEqual(ctx.exception.name, 'not_found')
        self.assertEqual(ctx.exception.message, 'segment not found')


if __name__ == '__main__':
    unittest.main()
