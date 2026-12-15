"""
This library allows you to send emails through the Paubox Email API
application and get the email disposition of sent emails.
Paubox Client
"""

import json
import os
import warnings
from urllib.parse import quote
import requests
from .helpers.errors import handle_error

PAUBOX_API_BASE_URL = "https://api.paubox.com/v1/email"

class Response(object):
    """Response from Paubox Email API"""

    def __init__(self, response):
        self._response = response
        self._status_code = response.status_code
        self._headers = response.headers
        self._text = None
        self._content = response.content

    @property
    def status_code(self):
        """
        :return: Status code of Paubox API response
        """
        return self._status_code

    @property
    def headers(self):
        """
        :return: Headers of Paubox API response
        """
        return self._headers

    @property
    def text(self):
        """
        :return: Body of Paubox API response
        """
        if self._text is None:
            self._text = self._response.text
        return self._text

    @property
    def content(self):
        """
        :return: Body of Paubox API response as raw bytes
        """
        return self._content

    @property
    def to_dict(self):
        """
        :return: Body of Paubox API response as a dict
        """
        if self.text:
            return json.loads(self.text)
        return None

class PauboxApiClient(object):
    """
    Client to send requests to the Paubox Email API
    """
    def __init__(
            self,
            api_key=os.environ.get('PAUBOX_API_KEY'),
            host=os.environ.get('PAUBOX_HOST')):
        """
        Construct API client to the Paubox Email API
        :param api_key: Paubox API key.
        :type api_key: basestring
        :params host: Optional base URL override for API calls. Defaults to
            PAUBOX_API_BASE_URL; the PAUBOX_HOST environment variable is also
            an optional override.
        :type host: basestring
        """
        self.api_key = api_key
        self.host = host or PAUBOX_API_BASE_URL

    def send(self, mail):
        """
        Send messages through the Paubox API
        """
        key = "" if self.api_key is None else self.api_key
        headers = {
            'Content-Type':'application/json',
            'Authorization': "Token token=" + key
        }
        url = self.host + '/messages'
        try:
            response = requests.post(url, json=mail, headers=headers)
            response.raise_for_status()
        except requests.exceptions.HTTPError as error:
            raise handle_error(error)
        return Response(response)

    def get(self, tracking_code):
        """
        Get the disposition of messages through the Paubox API
        """
        key = "" if self.api_key is None else self.api_key
        params = {'sourceTrackingId': tracking_code}
        headers = {
            'Content-Type':'application/json',
            'Authorization': "Token token=" + key
        }
        url = self.host + '/message_receipt'
        try:
            response = requests.get(url, params=params, headers=headers)
            response.raise_for_status()
        except requests.exceptions.HTTPError as error:
            raise handle_error(error)
        return Response(response)

    def schedule(self, mail, scheduled_at):
        """
        Schedule a message for future delivery through the Paubox API.

        :param mail: Message payload (same format as send()).
        :param scheduled_at: ISO 8601 UTC datetime string (e.g. "2024-12-25T15:00:00Z").
        """
        key = "" if self.api_key is None else self.api_key
        headers = {
            'Content-Type': 'application/json',
            'Authorization': "Token token=" + key
        }
        body = {"data": {"message": mail.get("data", {}).get("message", mail), "scheduled_at": scheduled_at}}
        url = self.host + '/schedule'
        try:
            response = requests.post(url, json=body, headers=headers)
            response.raise_for_status()
        except requests.exceptions.HTTPError as error:
            raise handle_error(error)
        return Response(response)

    def get_scheduled(self, source_tracking_id):
        """
        Get the status of a scheduled message.
        """
        key = "" if self.api_key is None else self.api_key
        headers = {
            'Content-Type': 'application/json',
            'Authorization': "Token token=" + key
        }
        url = self.host + '/schedule/' + source_tracking_id
        try:
            response = requests.get(url, headers=headers)
            response.raise_for_status()
        except requests.exceptions.HTTPError as error:
            raise handle_error(error)
        return Response(response)

    def reschedule(self, source_tracking_id, scheduled_at):
        """
        Reschedule a pending scheduled message.

        :param source_tracking_id: The sourceTrackingId of the scheduled message.
        :param scheduled_at: New ISO 8601 UTC datetime string.
        """
        key = "" if self.api_key is None else self.api_key
        headers = {
            'Content-Type': 'application/json',
            'Authorization': "Token token=" + key
        }
        body = {"scheduled_at": scheduled_at}
        url = self.host + '/schedule/' + source_tracking_id
        try:
            response = requests.patch(url, json=body, headers=headers)
            response.raise_for_status()
        except requests.exceptions.HTTPError as error:
            raise handle_error(error)
        return Response(response)

    def cancel_scheduled(self, source_tracking_id):
        """
        Cancel a pending scheduled message.
        """
        key = "" if self.api_key is None else self.api_key
        headers = {
            'Content-Type': 'application/json',
            'Authorization': "Token token=" + key
        }
        url = self.host + '/schedule/' + source_tracking_id + '/cancel'
        try:
            response = requests.post(url, headers=headers)
            response.raise_for_status()
        except requests.exceptions.HTTPError as error:
            raise handle_error(error)
        return Response(response)

    def _auth_headers(self):
        key = "" if self.api_key is None else self.api_key
        return {
            'Content-Type': 'application/json',
            'Authorization': "Token token=" + key
        }

    def list_receiving_domains(self):
        url = self.host + '/receiving/domains'
        try:
            response = requests.get(url, headers=self._auth_headers())
            response.raise_for_status()
        except requests.exceptions.HTTPError as error:
            raise handle_error(error)
        return Response(response)

    def create_receiving_domain(self, slug=None):
        url = self.host + '/receiving/domains'
        body = {}
        if slug is not None:
            body['slug'] = slug
        try:
            response = requests.post(url, json=body, headers=self._auth_headers())
            response.raise_for_status()
        except requests.exceptions.HTTPError as error:
            raise handle_error(error)
        return Response(response)

    def get_receiving_domain(self, domain_id):
        url = self.host + '/receiving/domains/' + str(domain_id)
        try:
            response = requests.get(url, headers=self._auth_headers())
            response.raise_for_status()
        except requests.exceptions.HTTPError as error:
            raise handle_error(error)
        return Response(response)

    def delete_receiving_domain(self, domain_id):
        url = self.host + '/receiving/domains/' + str(domain_id)
        try:
            response = requests.delete(url, headers=self._auth_headers())
            response.raise_for_status()
        except requests.exceptions.HTTPError as error:
            raise handle_error(error)
        return Response(response)

    def list_receiving_mailboxes(self, domain_id):
        url = self.host + '/receiving/domains/' + str(domain_id) + '/mailboxes'
        try:
            response = requests.get(url, headers=self._auth_headers())
            response.raise_for_status()
        except requests.exceptions.HTTPError as error:
            raise handle_error(error)
        return Response(response)

    def create_receiving_mailbox(self, domain_id, name, password, quota_bytes=None):
        url = self.host + '/receiving/domains/' + str(domain_id) + '/mailboxes'
        body = {'name': name, 'password': password}
        if quota_bytes is not None:
            body['quota_bytes'] = quota_bytes
        try:
            response = requests.post(url, json=body, headers=self._auth_headers())
            response.raise_for_status()
        except requests.exceptions.HTTPError as error:
            raise handle_error(error)
        return Response(response)

    def get_receiving_mailbox(self, domain_id, mailbox_id):
        url = self.host + '/receiving/domains/' + str(domain_id) + '/mailboxes/' + str(mailbox_id)
        try:
            response = requests.get(url, headers=self._auth_headers())
            response.raise_for_status()
        except requests.exceptions.HTTPError as error:
            raise handle_error(error)
        return Response(response)

    def delete_receiving_mailbox(self, domain_id, mailbox_id):
        url = self.host + '/receiving/domains/' + str(domain_id) + '/mailboxes/' + str(mailbox_id)
        try:
            response = requests.delete(url, headers=self._auth_headers())
            response.raise_for_status()
        except requests.exceptions.HTTPError as error:
            raise handle_error(error)
        return Response(response)

    def list_received_emails(self, limit=None, after=None, before=None, search=None, sort=None, ascending=None):
        url = self.host + '/receiving'
        params = {}
        if limit is not None:
            params['limit'] = limit
        if after is not None:
            params['after'] = after
        if before is not None:
            params['before'] = before
        if search is not None:
            params['search'] = search
        if sort is not None:
            params['sort'] = sort
        if ascending is not None:
            if isinstance(ascending, bool):
                ascending = 'true' if ascending else 'false'
            params['ascending'] = ascending
        try:
            response = requests.get(url, params=params, headers=self._auth_headers())
            response.raise_for_status()
        except requests.exceptions.HTTPError as error:
            raise handle_error(error)
        return Response(response)

    def get_received_email(self, email_id):
        url = self.host + '/receiving/' + str(email_id)
        try:
            response = requests.get(url, headers=self._auth_headers())
            response.raise_for_status()
        except requests.exceptions.HTTPError as error:
            raise handle_error(error)
        return Response(response)

    def get_received_email_raw(self, email_id):
        url = self.host + '/receiving/' + str(email_id) + '/raw'
        try:
            response = requests.get(url, headers=self._auth_headers())
            response.raise_for_status()
        except requests.exceptions.HTTPError as error:
            raise handle_error(error)
        return Response(response)

    def list_received_email_attachments(self, email_id):
        url = self.host + '/receiving/' + str(email_id) + '/attachments'
        try:
            response = requests.get(url, headers=self._auth_headers())
            response.raise_for_status()
        except requests.exceptions.HTTPError as error:
            raise handle_error(error)
        return Response(response)

    def get_received_email_attachment(self, email_id, attachment_id=None, blob_id=None):
        """
        Returns the raw file, not JSON: bytes in ``response.content``, type and
        filename in the ``Content-Type`` / ``Content-Disposition`` headers.
        ``blob_id`` is a deprecated alias for ``attachment_id``.
        """
        if blob_id is not None:
            warnings.warn(
                "blob_id is deprecated; use attachment_id",
                DeprecationWarning,
                stacklevel=2,
            )
            if attachment_id is not None:
                raise TypeError("pass attachment_id or blob_id, not both")
            attachment_id = blob_id
        if attachment_id is None:
            raise TypeError("get_received_email_attachment() missing required argument: 'attachment_id'")
        url = self.host + '/receiving/' + str(email_id) + '/attachments/' + str(attachment_id)
        try:
            response = requests.get(url, headers=self._auth_headers())
            response.raise_for_status()
        except requests.exceptions.HTTPError as error:
            raise handle_error(error)
        return Response(response)

    @staticmethod
    def _path_segment(value, name):
        if value is None or str(value) in ('', '.', '..'):
            raise ValueError(f"{name} is required and must be an id")
        return quote(str(value), safe='@')

    @staticmethod
    def _query_params(params):
        cleaned = {}
        for key, value in params.items():
            if value is None:
                continue
            if isinstance(value, bool):
                value = 'true' if value else 'false'
            elif isinstance(value, (list, tuple)):
                value = ','.join(str(item) for item in value)
            cleaned[key] = value
        return cleaned

    def list_contacts(
            self, segment_id=None, search=None, deleted=None, status=None, limit=None,
            after=None, before=None
    ):
        url = self.host + '/contacts'
        params = self._query_params({
            'segment_id': segment_id,
            'search': search,
            'deleted': deleted,
            'status': status,
            'limit': limit,
            'after': after,
            'before': before,
        })
        try:
            response = requests.get(url, params=params, headers=self._auth_headers())
            response.raise_for_status()
        except requests.exceptions.HTTPError as error:
            raise handle_error(error)
        return Response(response)

    def create_contact(self, email, **fields):
        url = self.host + '/contacts'
        body = dict(fields, email=email)
        try:
            response = requests.post(url, json=body, headers=self._auth_headers())
            response.raise_for_status()
        except requests.exceptions.HTTPError as error:
            raise handle_error(error)
        return Response(response)

    def get_contact(self, contact):
        url = self.host + '/contacts/' + self._path_segment(contact, 'contact')
        try:
            response = requests.get(url, headers=self._auth_headers())
            response.raise_for_status()
        except requests.exceptions.HTTPError as error:
            raise handle_error(error)
        return Response(response)

    def update_contact(self, contact, **fields):
        url = self.host + '/contacts/' + self._path_segment(contact, 'contact')
        body = dict(fields)
        try:
            response = requests.patch(url, json=body, headers=self._auth_headers())
            response.raise_for_status()
        except requests.exceptions.HTTPError as error:
            raise handle_error(error)
        return Response(response)

    def delete_contact(self, contact):
        url = self.host + '/contacts/' + self._path_segment(contact, 'contact')
        try:
            response = requests.delete(url, headers=self._auth_headers())
            response.raise_for_status()
        except requests.exceptions.HTTPError as error:
            raise handle_error(error)
        return Response(response)

    def restore_contact(self, contact):
        url = self.host + '/contacts/' + self._path_segment(contact, 'contact') + '/restore'
        try:
            response = requests.post(url, headers=self._auth_headers())
            response.raise_for_status()
        except requests.exceptions.HTTPError as error:
            raise handle_error(error)
        return Response(response)

    def list_contact_segments(self, contact, limit=None, after=None, before=None):
        url = self.host + '/contacts/' + self._path_segment(contact, 'contact') + '/segments'
        params = self._query_params({'limit': limit, 'after': after, 'before': before})
        try:
            response = requests.get(url, params=params, headers=self._auth_headers())
            response.raise_for_status()
        except requests.exceptions.HTTPError as error:
            raise handle_error(error)
        return Response(response)

    def add_contact_to_segment(self, contact, segment_id):
        url = self.host + '/contacts/' + self._path_segment(contact, 'contact') + '/segments/' + self._path_segment(segment_id, 'segment_id')
        try:
            response = requests.post(url, headers=self._auth_headers())
            response.raise_for_status()
        except requests.exceptions.HTTPError as error:
            raise handle_error(error)
        return Response(response)

    def remove_contact_from_segment(self, contact, segment_id):
        url = self.host + '/contacts/' + self._path_segment(contact, 'contact') + '/segments/' + self._path_segment(segment_id, 'segment_id')
        try:
            response = requests.delete(url, headers=self._auth_headers())
            response.raise_for_status()
        except requests.exceptions.HTTPError as error:
            raise handle_error(error)
        return Response(response)

    def list_contact_topics(self, contact, limit=None, after=None, before=None):
        url = self.host + '/contacts/' + self._path_segment(contact, 'contact') + '/topics'
        params = self._query_params({'limit': limit, 'after': after, 'before': before})
        try:
            response = requests.get(url, params=params, headers=self._auth_headers())
            response.raise_for_status()
        except requests.exceptions.HTTPError as error:
            raise handle_error(error)
        return Response(response)

    def update_contact_topics(self, contact, topics):
        url = self.host + '/contacts/' + self._path_segment(contact, 'contact') + '/topics'
        body = {'topics': topics}
        try:
            response = requests.patch(url, json=body, headers=self._auth_headers())
            response.raise_for_status()
        except requests.exceptions.HTTPError as error:
            raise handle_error(error)
        return Response(response)

    def list_contact_activity(self, contact, type=None, limit=None, after=None, before=None):
        url = self.host + '/contacts/' + self._path_segment(contact, 'contact') + '/activity'
        params = self._query_params({
            'type': type,
            'limit': limit,
            'after': after,
            'before': before,
        })
        try:
            response = requests.get(url, params=params, headers=self._auth_headers())
            response.raise_for_status()
        except requests.exceptions.HTTPError as error:
            raise handle_error(error)
        return Response(response)

    def get_contact_engagement(self, contact):
        url = self.host + '/contacts/' + self._path_segment(contact, 'contact') + '/engagement'
        try:
            response = requests.get(url, headers=self._auth_headers())
            response.raise_for_status()
        except requests.exceptions.HTTPError as error:
            raise handle_error(error)
        return Response(response)

    def list_contact_consent_history(self, contact, limit=None, after=None, before=None):
        url = self.host + '/contacts/' + self._path_segment(contact, 'contact') + '/consent-history'
        params = self._query_params({'limit': limit, 'after': after, 'before': before})
        try:
            response = requests.get(url, params=params, headers=self._auth_headers())
            response.raise_for_status()
        except requests.exceptions.HTTPError as error:
            raise handle_error(error)
        return Response(response)

    def list_contact_properties(self, limit=None, after=None, before=None):
        url = self.host + '/contact-properties'
        params = self._query_params({'limit': limit, 'after': after, 'before': before})
        try:
            response = requests.get(url, params=params, headers=self._auth_headers())
            response.raise_for_status()
        except requests.exceptions.HTTPError as error:
            raise handle_error(error)
        return Response(response)

    def create_contact_property(self, key, type, **fields):
        url = self.host + '/contact-properties'
        body = dict(fields, key=key, type=type)
        try:
            response = requests.post(url, json=body, headers=self._auth_headers())
            response.raise_for_status()
        except requests.exceptions.HTTPError as error:
            raise handle_error(error)
        return Response(response)

    def get_contact_property(self, property_id):
        url = self.host + '/contact-properties/' + self._path_segment(property_id, 'property_id')
        try:
            response = requests.get(url, headers=self._auth_headers())
            response.raise_for_status()
        except requests.exceptions.HTTPError as error:
            raise handle_error(error)
        return Response(response)

    def update_contact_property(self, property_id, **fields):
        url = self.host + '/contact-properties/' + self._path_segment(property_id, 'property_id')
        body = dict(fields)
        try:
            response = requests.patch(url, json=body, headers=self._auth_headers())
            response.raise_for_status()
        except requests.exceptions.HTTPError as error:
            raise handle_error(error)
        return Response(response)

    def delete_contact_property(self, property_id):
        url = self.host + '/contact-properties/' + self._path_segment(property_id, 'property_id')
        try:
            response = requests.delete(url, headers=self._auth_headers())
            response.raise_for_status()
        except requests.exceptions.HTTPError as error:
            raise handle_error(error)
        return Response(response)

    def list_contact_imports(self, status=None, limit=None, after=None, before=None):
        url = self.host + '/contacts/imports'
        params = self._query_params({
            'status': status,
            'limit': limit,
            'after': after,
            'before': before,
        })
        try:
            response = requests.get(url, params=params, headers=self._auth_headers())
            response.raise_for_status()
        except requests.exceptions.HTTPError as error:
            raise handle_error(error)
        return Response(response)

    def create_contact_import(self, file_name, content_type, size_bytes):
        url = self.host + '/contacts/imports'
        body = {'file_name': file_name, 'content_type': content_type, 'size_bytes': size_bytes}
        try:
            response = requests.post(url, json=body, headers=self._auth_headers())
            response.raise_for_status()
        except requests.exceptions.HTTPError as error:
            raise handle_error(error)
        return Response(response)

    def get_contact_import(self, import_id):
        url = self.host + '/contacts/imports/' + self._path_segment(import_id, 'import_id')
        try:
            response = requests.get(url, headers=self._auth_headers())
            response.raise_for_status()
        except requests.exceptions.HTTPError as error:
            raise handle_error(error)
        return Response(response)

    def preview_contact_import(self, import_id):
        url = self.host + '/contacts/imports/' + self._path_segment(import_id, 'import_id') + '/preview'
        try:
            response = requests.get(url, headers=self._auth_headers())
            response.raise_for_status()
        except requests.exceptions.HTTPError as error:
            raise handle_error(error)
        return Response(response)

    def start_contact_import(self, import_id, column_map, **fields):
        url = self.host + '/contacts/imports/' + self._path_segment(import_id, 'import_id') + '/start'
        body = dict(fields, column_map=column_map)
        try:
            response = requests.post(url, json=body, headers=self._auth_headers())
            response.raise_for_status()
        except requests.exceptions.HTTPError as error:
            raise handle_error(error)
        return Response(response)

    def list_segments(self, type=None, limit=None, after=None, before=None):
        url = self.host + '/segments'
        params = self._query_params({
            'type': type,
            'limit': limit,
            'after': after,
            'before': before,
        })
        try:
            response = requests.get(url, params=params, headers=self._auth_headers())
            response.raise_for_status()
        except requests.exceptions.HTTPError as error:
            raise handle_error(error)
        return Response(response)

    def create_segment(self, name, **fields):
        url = self.host + '/segments'
        body = dict(fields, name=name)
        try:
            response = requests.post(url, json=body, headers=self._auth_headers())
            response.raise_for_status()
        except requests.exceptions.HTTPError as error:
            raise handle_error(error)
        return Response(response)

    def preview_segment(self, filter):
        url = self.host + '/segments/preview'
        body = {'filter': filter}
        try:
            response = requests.post(url, json=body, headers=self._auth_headers())
            response.raise_for_status()
        except requests.exceptions.HTTPError as error:
            raise handle_error(error)
        return Response(response)

    def get_segment_metrics(self, metrics=None, dimensions=None, segment_id=None):
        url = self.host + '/segments/metrics'
        params = self._query_params({
            'metrics': metrics,
            'dimensions': dimensions,
            'segment_id': segment_id,
        })
        try:
            response = requests.get(url, params=params, headers=self._auth_headers())
            response.raise_for_status()
        except requests.exceptions.HTTPError as error:
            raise handle_error(error)
        return Response(response)

    def get_segment(self, segment_id):
        url = self.host + '/segments/' + self._path_segment(segment_id, 'segment_id')
        try:
            response = requests.get(url, headers=self._auth_headers())
            response.raise_for_status()
        except requests.exceptions.HTTPError as error:
            raise handle_error(error)
        return Response(response)

    def update_segment(self, segment_id, **fields):
        url = self.host + '/segments/' + self._path_segment(segment_id, 'segment_id')
        body = dict(fields)
        try:
            response = requests.patch(url, json=body, headers=self._auth_headers())
            response.raise_for_status()
        except requests.exceptions.HTTPError as error:
            raise handle_error(error)
        return Response(response)

    def delete_segment(self, segment_id):
        url = self.host + '/segments/' + self._path_segment(segment_id, 'segment_id')
        try:
            response = requests.delete(url, headers=self._auth_headers())
            response.raise_for_status()
        except requests.exceptions.HTTPError as error:
            raise handle_error(error)
        return Response(response)

    def list_segment_contacts(self, segment_id, limit=None, after=None, before=None):
        url = self.host + '/segments/' + self._path_segment(segment_id, 'segment_id') + '/contacts'
        params = self._query_params({'limit': limit, 'after': after, 'before': before})
        try:
            response = requests.get(url, params=params, headers=self._auth_headers())
            response.raise_for_status()
        except requests.exceptions.HTTPError as error:
            raise handle_error(error)
        return Response(response)

    def add_segment_form(self, segment_id, form_id):
        url = self.host + '/segments/' + self._path_segment(segment_id, 'segment_id') + '/forms'
        body = {'form_id': form_id}
        try:
            response = requests.post(url, json=body, headers=self._auth_headers())
            response.raise_for_status()
        except requests.exceptions.HTTPError as error:
            raise handle_error(error)
        return Response(response)

    def remove_segment_form(self, segment_id, form_id):
        url = self.host + '/segments/' + self._path_segment(segment_id, 'segment_id') + '/forms/' + self._path_segment(form_id, 'form_id')
        try:
            response = requests.delete(url, headers=self._auth_headers())
            response.raise_for_status()
        except requests.exceptions.HTTPError as error:
            raise handle_error(error)
        return Response(response)

    def list_topics(self, limit=None, after=None, before=None):
        url = self.host + '/topics'
        params = self._query_params({'limit': limit, 'after': after, 'before': before})
        try:
            response = requests.get(url, params=params, headers=self._auth_headers())
            response.raise_for_status()
        except requests.exceptions.HTTPError as error:
            raise handle_error(error)
        return Response(response)

    def create_topic(self, name, default_subscription, **fields):
        url = self.host + '/topics'
        body = dict(fields, name=name, default_subscription=default_subscription)
        try:
            response = requests.post(url, json=body, headers=self._auth_headers())
            response.raise_for_status()
        except requests.exceptions.HTTPError as error:
            raise handle_error(error)
        return Response(response)

    def get_topic(self, topic_id):
        url = self.host + '/topics/' + self._path_segment(topic_id, 'topic_id')
        try:
            response = requests.get(url, headers=self._auth_headers())
            response.raise_for_status()
        except requests.exceptions.HTTPError as error:
            raise handle_error(error)
        return Response(response)

    def update_topic(self, topic_id, **fields):
        url = self.host + '/topics/' + self._path_segment(topic_id, 'topic_id')
        body = dict(fields)
        try:
            response = requests.patch(url, json=body, headers=self._auth_headers())
            response.raise_for_status()
        except requests.exceptions.HTTPError as error:
            raise handle_error(error)
        return Response(response)

    def delete_topic(self, topic_id):
        url = self.host + '/topics/' + self._path_segment(topic_id, 'topic_id')
        try:
            response = requests.delete(url, headers=self._auth_headers())
            response.raise_for_status()
        except requests.exceptions.HTTPError as error:
            raise handle_error(error)
        return Response(response)

    def list_events(self, system=None, search=None, limit=None, after=None, before=None):
        url = self.host + '/events'
        params = self._query_params({
            'system': system,
            'search': search,
            'limit': limit,
            'after': after,
            'before': before,
        })
        try:
            response = requests.get(url, params=params, headers=self._auth_headers())
            response.raise_for_status()
        except requests.exceptions.HTTPError as error:
            raise handle_error(error)
        return Response(response)

    def create_event(self, name, **fields):
        url = self.host + '/events'
        body = dict(fields, name=name)
        try:
            response = requests.post(url, json=body, headers=self._auth_headers())
            response.raise_for_status()
        except requests.exceptions.HTTPError as error:
            raise handle_error(error)
        return Response(response)

    def send_event(self, event, **fields):
        url = self.host + '/events/send'
        body = dict(fields, event=event)
        try:
            response = requests.post(url, json=body, headers=self._auth_headers())
            response.raise_for_status()
        except requests.exceptions.HTTPError as error:
            raise handle_error(error)
        return Response(response)

    def get_event(self, event):
        url = self.host + '/events/' + self._path_segment(event, 'event')
        try:
            response = requests.get(url, headers=self._auth_headers())
            response.raise_for_status()
        except requests.exceptions.HTTPError as error:
            raise handle_error(error)
        return Response(response)

    def update_event(self, event, schema):
        url = self.host + '/events/' + self._path_segment(event, 'event')
        body = {'schema': schema}
        try:
            response = requests.patch(url, json=body, headers=self._auth_headers())
            response.raise_for_status()
        except requests.exceptions.HTTPError as error:
            raise handle_error(error)
        return Response(response)

    def delete_event(self, event):
        url = self.host + '/events/' + self._path_segment(event, 'event')
        try:
            response = requests.delete(url, headers=self._auth_headers())
            response.raise_for_status()
        except requests.exceptions.HTTPError as error:
            raise handle_error(error)
        return Response(response)

    def list_broadcasts(self, status=None, limit=None, after=None, before=None):
        url = self.host + '/broadcasts'
        params = self._query_params({
            'status': status,
            'limit': limit,
            'after': after,
            'before': before,
        })
        try:
            response = requests.get(url, params=params, headers=self._auth_headers())
            response.raise_for_status()
        except requests.exceptions.HTTPError as error:
            raise handle_error(error)
        return Response(response)

    def create_broadcast(self, segment_id, from_, subject, **fields):
        url = self.host + '/broadcasts'
        body = dict(fields, segment_id=segment_id, subject=subject)
        body['from'] = from_
        try:
            response = requests.post(url, json=body, headers=self._auth_headers())
            response.raise_for_status()
        except requests.exceptions.HTTPError as error:
            raise handle_error(error)
        return Response(response)

    def get_broadcast_metrics(
            self, start_date=None, end_date=None, timezone=None, granularity=None,
            metrics=None, dimensions=None, broadcast_id=None, domain=None
    ):
        url = self.host + '/broadcasts/metrics'
        params = self._query_params({
            'start_date': start_date,
            'end_date': end_date,
            'timezone': timezone,
            'granularity': granularity,
            'metrics': metrics,
            'dimensions': dimensions,
            'broadcast_id': broadcast_id,
            'domain': domain,
        })
        try:
            response = requests.get(url, params=params, headers=self._auth_headers())
            response.raise_for_status()
        except requests.exceptions.HTTPError as error:
            raise handle_error(error)
        return Response(response)

    def get_broadcast(self, broadcast_id):
        url = self.host + '/broadcasts/' + self._path_segment(broadcast_id, 'broadcast_id')
        try:
            response = requests.get(url, headers=self._auth_headers())
            response.raise_for_status()
        except requests.exceptions.HTTPError as error:
            raise handle_error(error)
        return Response(response)

    def update_broadcast(self, broadcast_id, **fields):
        url = self.host + '/broadcasts/' + self._path_segment(broadcast_id, 'broadcast_id')
        body = dict(fields)
        if 'from_' in body:
            body['from'] = body.pop('from_')
        try:
            response = requests.patch(url, json=body, headers=self._auth_headers())
            response.raise_for_status()
        except requests.exceptions.HTTPError as error:
            raise handle_error(error)
        return Response(response)

    def delete_broadcast(self, broadcast_id):
        url = self.host + '/broadcasts/' + self._path_segment(broadcast_id, 'broadcast_id')
        try:
            response = requests.delete(url, headers=self._auth_headers())
            response.raise_for_status()
        except requests.exceptions.HTTPError as error:
            raise handle_error(error)
        return Response(response)

    def duplicate_broadcast(self, broadcast_id):
        url = self.host + '/broadcasts/' + self._path_segment(broadcast_id, 'broadcast_id') + '/duplicate'
        try:
            response = requests.post(url, headers=self._auth_headers())
            response.raise_for_status()
        except requests.exceptions.HTTPError as error:
            raise handle_error(error)
        return Response(response)

    def get_broadcast_audience(self, broadcast_id):
        url = self.host + '/broadcasts/' + self._path_segment(broadcast_id, 'broadcast_id') + '/audience'
        try:
            response = requests.get(url, headers=self._auth_headers())
            response.raise_for_status()
        except requests.exceptions.HTTPError as error:
            raise handle_error(error)
        return Response(response)

    def preview_broadcast(self, broadcast_id, **fields):
        url = self.host + '/broadcasts/' + self._path_segment(broadcast_id, 'broadcast_id') + '/preview'
        body = dict(fields)
        try:
            response = requests.post(url, json=body, headers=self._auth_headers())
            response.raise_for_status()
        except requests.exceptions.HTTPError as error:
            raise handle_error(error)
        return Response(response)

    def send_broadcast_test(self, broadcast_id, to, **fields):
        url = self.host + '/broadcasts/' + self._path_segment(broadcast_id, 'broadcast_id') + '/test'
        body = dict(fields, to=to)
        try:
            response = requests.post(url, json=body, headers=self._auth_headers())
            response.raise_for_status()
        except requests.exceptions.HTTPError as error:
            raise handle_error(error)
        return Response(response)

    def send_broadcast(self, broadcast_id, **fields):
        url = self.host + '/broadcasts/' + self._path_segment(broadcast_id, 'broadcast_id') + '/send'
        body = dict(fields)
        try:
            response = requests.post(url, json=body, headers=self._auth_headers())
            response.raise_for_status()
        except requests.exceptions.HTTPError as error:
            raise handle_error(error)
        return Response(response)

    def cancel_broadcast(self, broadcast_id):
        url = self.host + '/broadcasts/' + self._path_segment(broadcast_id, 'broadcast_id') + '/cancel'
        try:
            response = requests.post(url, headers=self._auth_headers())
            response.raise_for_status()
        except requests.exceptions.HTTPError as error:
            raise handle_error(error)
        return Response(response)

    def list_broadcast_recipients(
            self, broadcast_id, type, email=None, bounce_type=None, url=None,
            limit=None, after=None, before=None
    ):
        if not isinstance(type, str) or not type:
            raise ValueError("type is required")
        params = self._query_params({
            'type': type,
            'email': email,
            'bounce_type': bounce_type,
            'url': url,
            'limit': limit,
            'after': after,
            'before': before,
        })
        endpoint = self.host + '/broadcasts/' + self._path_segment(broadcast_id, 'broadcast_id') + '/recipients'
        try:
            response = requests.get(endpoint, params=params, headers=self._auth_headers())
            response.raise_for_status()
        except requests.exceptions.HTTPError as error:
            raise handle_error(error)
        return Response(response)

    def list_broadcast_clicked_links(self, broadcast_id, limit=None, after=None, before=None):
        url = self.host + '/broadcasts/' + self._path_segment(broadcast_id, 'broadcast_id') + '/clicked-links'
        params = self._query_params({'limit': limit, 'after': after, 'before': before})
        try:
            response = requests.get(url, params=params, headers=self._auth_headers())
            response.raise_for_status()
        except requests.exceptions.HTTPError as error:
            raise handle_error(error)
        return Response(response)

    def list_automations(self, status=None, limit=None, after=None, before=None):
        url = self.host + '/automations'
        params = self._query_params({
            'status': status,
            'limit': limit,
            'after': after,
            'before': before,
        })
        try:
            response = requests.get(url, params=params, headers=self._auth_headers())
            response.raise_for_status()
        except requests.exceptions.HTTPError as error:
            raise handle_error(error)
        return Response(response)

    def create_automation(self, name, **fields):
        url = self.host + '/automations'
        body = dict(fields, name=name)
        try:
            response = requests.post(url, json=body, headers=self._auth_headers())
            response.raise_for_status()
        except requests.exceptions.HTTPError as error:
            raise handle_error(error)
        return Response(response)

    def get_automation_metrics(
            self, start_date=None, end_date=None, timezone=None, granularity=None,
            metrics=None, dimensions=None, automation_id=None
    ):
        url = self.host + '/automations/metrics'
        params = self._query_params({
            'start_date': start_date,
            'end_date': end_date,
            'timezone': timezone,
            'granularity': granularity,
            'metrics': metrics,
            'dimensions': dimensions,
            'automation_id': automation_id,
        })
        try:
            response = requests.get(url, params=params, headers=self._auth_headers())
            response.raise_for_status()
        except requests.exceptions.HTTPError as error:
            raise handle_error(error)
        return Response(response)

    def get_automation(self, automation_id):
        url = self.host + '/automations/' + self._path_segment(automation_id, 'automation_id')
        try:
            response = requests.get(url, headers=self._auth_headers())
            response.raise_for_status()
        except requests.exceptions.HTTPError as error:
            raise handle_error(error)
        return Response(response)

    def update_automation(self, automation_id, **fields):
        url = self.host + '/automations/' + self._path_segment(automation_id, 'automation_id')
        body = dict(fields)
        try:
            response = requests.patch(url, json=body, headers=self._auth_headers())
            response.raise_for_status()
        except requests.exceptions.HTTPError as error:
            raise handle_error(error)
        return Response(response)

    def delete_automation(self, automation_id):
        url = self.host + '/automations/' + self._path_segment(automation_id, 'automation_id')
        try:
            response = requests.delete(url, headers=self._auth_headers())
            response.raise_for_status()
        except requests.exceptions.HTTPError as error:
            raise handle_error(error)
        return Response(response)

    def duplicate_automation(self, automation_id):
        url = self.host + '/automations/' + self._path_segment(automation_id, 'automation_id') + '/duplicate'
        try:
            response = requests.post(url, headers=self._auth_headers())
            response.raise_for_status()
        except requests.exceptions.HTTPError as error:
            raise handle_error(error)
        return Response(response)

    def stop_automation(self, automation_id, cancel_runs=None):
        url = self.host + '/automations/' + self._path_segment(automation_id, 'automation_id') + '/stop'
        body = {}
        if cancel_runs is not None:
            body['cancel_runs'] = cancel_runs
        try:
            response = requests.post(url, json=body, headers=self._auth_headers())
            response.raise_for_status()
        except requests.exceptions.HTTPError as error:
            raise handle_error(error)
        return Response(response)

    def list_automation_runs(
            self, automation_id, status=None, contact_id=None, limit=None, after=None,
            before=None
    ):
        url = self.host + '/automations/' + self._path_segment(automation_id, 'automation_id') + '/runs'
        params = self._query_params({
            'status': status,
            'contact_id': contact_id,
            'limit': limit,
            'after': after,
            'before': before,
        })
        try:
            response = requests.get(url, params=params, headers=self._auth_headers())
            response.raise_for_status()
        except requests.exceptions.HTTPError as error:
            raise handle_error(error)
        return Response(response)

    def get_automation_run(self, automation_id, run_id):
        url = self.host + '/automations/' + self._path_segment(automation_id, 'automation_id') + '/runs/' + self._path_segment(run_id, 'run_id')
        try:
            response = requests.get(url, headers=self._auth_headers())
            response.raise_for_status()
        except requests.exceptions.HTTPError as error:
            raise handle_error(error)
        return Response(response)

    def list_exports(self, limit=None, after=None, before=None):
        url = self.host + '/exports'
        params = self._query_params({'limit': limit, 'after': after, 'before': before})
        try:
            response = requests.get(url, params=params, headers=self._auth_headers())
            response.raise_for_status()
        except requests.exceptions.HTTPError as error:
            raise handle_error(error)
        return Response(response)

    def create_export(self, type, **fields):
        url = self.host + '/exports'
        body = dict(fields, type=type)
        try:
            response = requests.post(url, json=body, headers=self._auth_headers())
            response.raise_for_status()
        except requests.exceptions.HTTPError as error:
            raise handle_error(error)
        return Response(response)

    def get_export(self, export_id):
        url = self.host + '/exports/' + self._path_segment(export_id, 'export_id')
        try:
            response = requests.get(url, headers=self._auth_headers())
            response.raise_for_status()
        except requests.exceptions.HTTPError as error:
            raise handle_error(error)
        return Response(response)

    def list_audit_log(
            self, actor_type=None, actor_id=None, action=None, resource_type=None,
            resource_id=None, resource_name=None, start_date=None, end_date=None,
            limit=None, after=None, before=None
    ):
        url = self.host + '/audit-log'
        params = self._query_params({
            'actor_type': actor_type,
            'actor_id': actor_id,
            'action': action,
            'resource_type': resource_type,
            'resource_id': resource_id,
            'resource_name': resource_name,
            'start_date': start_date,
            'end_date': end_date,
            'limit': limit,
            'after': after,
            'before': before,
        })
        try:
            response = requests.get(url, params=params, headers=self._auth_headers())
            response.raise_for_status()
        except requests.exceptions.HTTPError as error:
            raise handle_error(error)
        return Response(response)

    def get_settings(self):
        url = self.host + '/settings'
        try:
            response = requests.get(url, headers=self._auth_headers())
            response.raise_for_status()
        except requests.exceptions.HTTPError as error:
            raise handle_error(error)
        return Response(response)

    def update_settings(self, **fields):
        url = self.host + '/settings'
        body = dict(fields)
        try:
            response = requests.patch(url, json=body, headers=self._auth_headers())
            response.raise_for_status()
        except requests.exceptions.HTTPError as error:
            raise handle_error(error)
        return Response(response)

    def list_templates(self, folder_id=None, limit=None, after=None, before=None):
        url = self.host + '/templates'
        params = self._query_params({
            'folder_id': folder_id,
            'limit': limit,
            'after': after,
            'before': before,
        })
        try:
            response = requests.get(url, params=params, headers=self._auth_headers())
            response.raise_for_status()
        except requests.exceptions.HTTPError as error:
            raise handle_error(error)
        return Response(response)

    def create_template(self, name, html, **fields):
        url = self.host + '/templates'
        body = dict(fields, name=name, html=html)
        if 'from_' in body:
            body['from'] = body.pop('from_')
        try:
            response = requests.post(url, json=body, headers=self._auth_headers())
            response.raise_for_status()
        except requests.exceptions.HTTPError as error:
            raise handle_error(error)
        return Response(response)

    def get_template(self, template):
        url = self.host + '/templates/' + self._path_segment(template, 'template')
        try:
            response = requests.get(url, headers=self._auth_headers())
            response.raise_for_status()
        except requests.exceptions.HTTPError as error:
            raise handle_error(error)
        return Response(response)

    def update_template(self, template, **fields):
        url = self.host + '/templates/' + self._path_segment(template, 'template')
        body = dict(fields)
        if 'from_' in body:
            body['from'] = body.pop('from_')
        try:
            response = requests.patch(url, json=body, headers=self._auth_headers())
            response.raise_for_status()
        except requests.exceptions.HTTPError as error:
            raise handle_error(error)
        return Response(response)

    def delete_template(self, template):
        url = self.host + '/templates/' + self._path_segment(template, 'template')
        try:
            response = requests.delete(url, headers=self._auth_headers())
            response.raise_for_status()
        except requests.exceptions.HTTPError as error:
            raise handle_error(error)
        return Response(response)

    def publish_template(self, template):
        url = self.host + '/templates/' + self._path_segment(template, 'template') + '/publish'
        try:
            response = requests.post(url, headers=self._auth_headers())
            response.raise_for_status()
        except requests.exceptions.HTTPError as error:
            raise handle_error(error)
        return Response(response)

    def duplicate_template(self, template):
        url = self.host + '/templates/' + self._path_segment(template, 'template') + '/duplicate'
        try:
            response = requests.post(url, headers=self._auth_headers())
            response.raise_for_status()
        except requests.exceptions.HTTPError as error:
            raise handle_error(error)
        return Response(response)

    def render_template(self, template, **fields):
        url = self.host + '/templates/' + self._path_segment(template, 'template') + '/render'
        body = dict(fields)
        try:
            response = requests.post(url, json=body, headers=self._auth_headers())
            response.raise_for_status()
        except requests.exceptions.HTTPError as error:
            raise handle_error(error)
        return Response(response)

    def revert_template(self, template, version_id):
        url = self.host + '/templates/' + self._path_segment(template, 'template') + '/revert'
        body = {'version_id': version_id}
        try:
            response = requests.post(url, json=body, headers=self._auth_headers())
            response.raise_for_status()
        except requests.exceptions.HTTPError as error:
            raise handle_error(error)
        return Response(response)

    def list_template_versions(self, template, limit=None, after=None, before=None):
        url = self.host + '/templates/' + self._path_segment(template, 'template') + '/versions'
        params = self._query_params({'limit': limit, 'after': after, 'before': before})
        try:
            response = requests.get(url, params=params, headers=self._auth_headers())
            response.raise_for_status()
        except requests.exceptions.HTTPError as error:
            raise handle_error(error)
        return Response(response)

    def get_template_version(self, template, version_id):
        url = self.host + '/templates/' + self._path_segment(template, 'template') + '/versions/' + self._path_segment(version_id, 'version_id')
        try:
            response = requests.get(url, headers=self._auth_headers())
            response.raise_for_status()
        except requests.exceptions.HTTPError as error:
            raise handle_error(error)
        return Response(response)

    def list_template_folders(self, limit=None, after=None, before=None):
        url = self.host + '/template-folders'
        params = self._query_params({'limit': limit, 'after': after, 'before': before})
        try:
            response = requests.get(url, params=params, headers=self._auth_headers())
            response.raise_for_status()
        except requests.exceptions.HTTPError as error:
            raise handle_error(error)
        return Response(response)

    def create_template_folder(self, name):
        url = self.host + '/template-folders'
        body = {'name': name}
        try:
            response = requests.post(url, json=body, headers=self._auth_headers())
            response.raise_for_status()
        except requests.exceptions.HTTPError as error:
            raise handle_error(error)
        return Response(response)

    def get_template_folder(self, folder_id):
        url = self.host + '/template-folders/' + self._path_segment(folder_id, 'folder_id')
        try:
            response = requests.get(url, headers=self._auth_headers())
            response.raise_for_status()
        except requests.exceptions.HTTPError as error:
            raise handle_error(error)
        return Response(response)

    def update_template_folder(self, folder_id, name):
        url = self.host + '/template-folders/' + self._path_segment(folder_id, 'folder_id')
        body = {'name': name}
        try:
            response = requests.patch(url, json=body, headers=self._auth_headers())
            response.raise_for_status()
        except requests.exceptions.HTTPError as error:
            raise handle_error(error)
        return Response(response)

    def delete_template_folder(self, folder_id):
        url = self.host + '/template-folders/' + self._path_segment(folder_id, 'folder_id')
        try:
            response = requests.delete(url, headers=self._auth_headers())
            response.raise_for_status()
        except requests.exceptions.HTTPError as error:
            raise handle_error(error)
        return Response(response)

    def list_suppressions(self, origin=None, reason=None, limit=None, after=None, before=None):
        url = self.host + '/suppressions'
        params = self._query_params({
            'origin': origin,
            'reason': reason,
            'limit': limit,
            'after': after,
            'before': before,
        })
        try:
            response = requests.get(url, params=params, headers=self._auth_headers())
            response.raise_for_status()
        except requests.exceptions.HTTPError as error:
            raise handle_error(error)
        return Response(response)

    def create_suppression(self, email, **fields):
        url = self.host + '/suppressions'
        body = dict(fields, email=email)
        try:
            response = requests.post(url, json=body, headers=self._auth_headers())
            response.raise_for_status()
        except requests.exceptions.HTTPError as error:
            raise handle_error(error)
        return Response(response)

    def get_suppression(self, suppression):
        url = self.host + '/suppressions/' + self._path_segment(suppression, 'suppression')
        try:
            response = requests.get(url, headers=self._auth_headers())
            response.raise_for_status()
        except requests.exceptions.HTTPError as error:
            raise handle_error(error)
        return Response(response)

    def delete_suppression(self, suppression):
        url = self.host + '/suppressions/' + self._path_segment(suppression, 'suppression')
        try:
            response = requests.delete(url, headers=self._auth_headers())
            response.raise_for_status()
        except requests.exceptions.HTTPError as error:
            raise handle_error(error)
        return Response(response)

    def add_suppressions(self, emails):
        url = self.host + '/suppressions/batch/add'
        body = {'emails': emails}
        try:
            response = requests.post(url, json=body, headers=self._auth_headers())
            response.raise_for_status()
        except requests.exceptions.HTTPError as error:
            raise handle_error(error)
        return Response(response)

    def upload_contact_import(self, file, **fields):
        url = self.host + '/contacts/imports'
        data = {}
        for key, value in fields.items():
            if isinstance(value, bool):
                value = 'true' if value else 'false'
            elif isinstance(value, (dict, list)):
                value = json.dumps(value)
            data[key] = value
        headers = self._auth_headers()
        del headers['Content-Type']
        try:
            response = requests.post(url, data=data, files={'file': file}, headers=headers)
            response.raise_for_status()
        except requests.exceptions.HTTPError as error:
            raise handle_error(error)
        return Response(response)

    def remove_suppressions(self, emails=None, ids=None):
        if (emails is None) == (ids is None):
            raise ValueError("pass exactly one of emails or ids")
        url = self.host + '/suppressions/batch/remove'
        body = {'emails': emails} if emails is not None else {'ids': ids}
        try:
            response = requests.post(url, json=body, headers=self._auth_headers())
            response.raise_for_status()
        except requests.exceptions.HTTPError as error:
            raise handle_error(error)
        return Response(response)
