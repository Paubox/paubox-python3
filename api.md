# Paubox Python3 SDK — API Reference

## Overview

The SDK exposes three independent clients and a shared `Response` class:

| Class | Module | Auth required | Base URL |
|---|---|---|---|
| `PauboxApiClient` | `paubox.paubox` | Yes — `Token token=<key>` | Default `https://api.paubox.com/v1/email` (`PAUBOX_HOST` / `host` argument as optional override) |
| `PauboxFormsClient` | `paubox.forms` | Public endpoints: no. Management/export endpoints: yes — `Bearer <scoped api key>` | `https://api.paubox.com/v1/forms` |
| `PauboxWebhooksClient` | `paubox.webhooks` | Yes — `Bearer <scoped api key>` | `https://api.paubox.com/v1/webhooks` |
| `Response` | `paubox.paubox` | — | — |

All three are importable directly from the top-level package:

```python
import paubox
paubox.PauboxApiClient(...)
paubox.PauboxFormsClient(...)
# paubox.Response is returned by client methods, not instantiated directly
```

---

## `Response`

Wraps a `requests.Response` object returned by all client methods.

### Properties

| Property | Type | Description |
|---|---|---|
| `status_code` | `int` | HTTP status code |
| `headers` | `dict` | Response headers |
| `text` | `str` | Raw response body |
| `content` | `bytes` | Raw response body as bytes — use for binary responses (CSV/PDF exports) |
| `to_dict` | `dict` or `None` | Response body parsed as JSON; `None` if body is empty |

---

## Email API — `PauboxApiClient`

### Constructor

```python
PauboxApiClient(api_key=None, host=None)
```

| Parameter | Type | Default | Description |
|---|---|---|---|
| `api_key` | `str` | `os.environ.get('PAUBOX_API_KEY')` | Paubox Email API key. No username/endpoint name is needed — the key alone authenticates. |
| `host` | `str` | `os.environ.get('PAUBOX_HOST')`, falling back to `https://api.paubox.com/v1/email` (`PAUBOX_API_BASE_URL`) | Optional override of the Email API base URL |

### `send(mail)`

Send a message through the Paubox Email API.

```
POST {host}/messages
Authorization: Token token={api_key}
```

**Parameters**

| Parameter | Type | Description |
|---|---|---|
| `mail` | `dict` | Formatted message dict. Use `Mail.get()` or build manually (see README). |

**Returns** `Response` — `status_code` 200 on success. `response.to_dict['sourceTrackingId']` contains the tracking ID.

**Raises** `requests.exceptions.HTTPError` on failure.

**Example**

```python
from paubox.helpers.mail import Mail
import paubox

client = paubox.PauboxApiClient("YOUR_API_KEY")
mail = Mail("sender@yourdomain.com", "Hello!", ["recipient@example.com"], {"text/plain": "Hi"})
response = client.send(mail.get())
tracking_id = response.to_dict["sourceTrackingId"]
```

### `get(tracking_code)`

Retrieve the delivery disposition of a sent message.

```
GET {host}/message_receipt?sourceTrackingId={tracking_code}
Authorization: Token token={api_key}
```

**Parameters**

| Parameter | Type | Description |
|---|---|---|
| `tracking_code` | `str` | `sourceTrackingId` returned from `send()` |

**Returns** `Response` — disposition data in `response.to_dict`.

**Raises** `requests.exceptions.HTTPError` on failure.

---

## Email API — contacts, segments, broadcasts and more (`PauboxApiClient`)

Paubox Marketing is part of the Paubox Email API. Contacts, contact properties, contact imports, segments, topics, events, broadcasts, automations, exports, the audit log, settings, templates, template folders and suppressions are all methods on `PauboxApiClient`. They use the same base URL (`https://api.paubox.com/v1/email`, or your `host` override) and the same `Authorization: Token token=<api_key>` header as `send()`. A key with the `email_api` or the `marketing` scope works; there is no separate key.

### Conventions

- **Arguments.** Path ids and required body fields are positional. Optional body fields are keyword arguments named exactly as in the API (snake_case) and are sent as given, so `None` is sent as JSON `null` (which clears a value on updates). The API's `from` field is passed as `from_`.
- **Ids.** Ids are UUIDs. Contacts can also be addressed by email, events by name, templates by alias and suppressions by email. Every path value is percent-encoded (a space becomes `%20`); an empty value, `.` or `..` raises `ValueError` before any network call.
- **Creates and updates** mostly return `{"object": "<type>", "id": "<id>"}`. Templates, template folders, suppressions, exports and contact imports return the full object instead: `create_template`, `update_template`, `publish_template`, `duplicate_template` and `revert_template` return the template, `create_template_folder` and `update_template_folder` the folder, `create_suppression` the suppression, `create_export` (`202`) the export, and `create_contact_import` and `start_contact_import` the import. `get_settings` and `update_settings` return the settings object. **Deletes** return `{"object": "<type>", "id": "<id>", "deleted": true}`. Status changes (send, cancel, stop) return the new status.
- **Lists** return `{"object": "list", "has_more": <bool>, "data": [...]}`, newest first. Every list method takes `limit` (1–100, default 20), `after` (the id of the last item you have, for the next page) and `before` (the id of the first item you have, for the previous page). Don't pass `after` and `before` together.
- **Query values.** `None` filters are left out, booleans are sent as `true`/`false`, and lists (for example `metrics=["sent", "opened"]`) are sent comma-separated.
- **Errors** raise `requests.exceptions.HTTPError`, like every other `PauboxApiClient` method. The API answers in one of two formats, and the error carries `name`, `message`, `title`, `details` and `code` attributes that read either one safely (an attribute the body doesn't have is `None`; the raw body stays on `e.response`):
  - `{"statusCode", "name", "message"}`, from every Marketing resource and for non-auth errors on templates, template folders and suppressions. `e.name` is the `name` (`missing_api_key`, `invalid_api_key`, `forbidden`, `not_found`, `conflict`, `validation_error`, `rate_limit_exceeded`, `internal_server_error`, `service_unavailable`), `e.message` the `message` and `e.code` the `statusCode`. A bad key here is `403` with `name` `invalid_api_key`.
  - `{"errors": [{"code", "title", "details"}]}`, from templates, template folders and suppressions on an auth failure (a bad key or an inactive account), as `401`. `e.name` and `e.title` are the first entry's `title` (`Invalid Access Token`), `e.message` and `e.details` its `details`, and `e.code` its `code`.

  Switch on `e.name` (or `e.response.status_code`). Don't index `e.response.json()["name"]` directly: the second format has no `name`.

```python
import requests

try:
    client.create_contact("jane@example.com")
except requests.exceptions.HTTPError as e:
    if e.name == "conflict":
        ...
```

```python
import paubox

client = paubox.PauboxApiClient("YOUR_API_KEY")

page = client.list_contacts(limit=100).to_dict
while page["has_more"]:
    page = client.list_contacts(limit=100, after=page["data"][-1]["id"]).to_dict
```

### Contacts

| Method | Request |
|---|---|
| `list_contacts(segment_id=None, search=None, deleted=None, status=None, limit=None, after=None, before=None)` | `GET /contacts` |
| `create_contact(email, **fields)` | `POST /contacts` |
| `get_contact(contact)` | `GET /contacts/{contact}` |
| `update_contact(contact, **fields)` | `PATCH /contacts/{contact}` |
| `delete_contact(contact)` | `DELETE /contacts/{contact}` (soft delete, restorable for 30 days) |
| `restore_contact(contact)` | `POST /contacts/{contact}/restore` |
| `list_contact_segments(contact, limit=None, after=None, before=None)` | `GET /contacts/{contact}/segments` |
| `add_contact_to_segment(contact, segment_id)` | `POST /contacts/{contact}/segments/{segment_id}` |
| `remove_contact_from_segment(contact, segment_id)` | `DELETE /contacts/{contact}/segments/{segment_id}` |
| `list_contact_topics(contact, limit=None, after=None, before=None)` | `GET /contacts/{contact}/topics` |
| `update_contact_topics(contact, topics)` | `PATCH /contacts/{contact}/topics` |
| `list_contact_activity(contact, type=None, limit=None, after=None, before=None)` | `GET /contacts/{contact}/activity` |
| `get_contact_engagement(contact)` | `GET /contacts/{contact}/engagement` |
| `list_contact_consent_history(contact, limit=None, after=None, before=None)` | `GET /contacts/{contact}/consent-history` |

`contact` is the contact's id or email. `create_contact` takes `first_name`, `last_name`, `unsubscribed`, `properties`, `segments` and `topics`; `update_contact` takes `first_name`, `last_name`, `unsubscribed` and `properties` (which merges: a key set to `None` is cleared). `status` is a list of `subscribed`, `unsubscribed`, `deleted`.

```python
client.create_contact("jane@example.com", first_name="Jane", last_name="Doe")
client.update_contact("jane@example.com", properties={"plan": "pro"})
client.update_contact_topics("jane@example.com", [{"id": topic_id, "subscription": "opt_out"}])
client.add_contact_to_segment("jane@example.com", segment_id)
```

### Contact properties

| Method | Request |
|---|---|
| `list_contact_properties(limit=None, after=None, before=None)` | `GET /contact-properties` |
| `create_contact_property(key, type, **fields)` | `POST /contact-properties` |
| `get_contact_property(property_id)` | `GET /contact-properties/{id}` |
| `update_contact_property(property_id, **fields)` | `PATCH /contact-properties/{id}` |
| `delete_contact_property(property_id)` | `DELETE /contact-properties/{id}` |

`type` is `string`, `number`, `boolean` or `date`. Optional fields are `label` and `fallback_value`.

```python
client.create_contact_property("plan", "string", label="Plan", fallback_value="free")
```

### Contact imports

| Method | Request |
|---|---|
| `list_contact_imports(status=None, limit=None, after=None, before=None)` | `GET /contacts/imports` |
| `create_contact_import(file_name, content_type, size_bytes)` | `POST /contacts/imports` (JSON: returns a presigned `upload` URL) |
| `upload_contact_import(file, **fields)` | `POST /contacts/imports` (`multipart/form-data`, files up to 200 MB, starts at once) |
| `get_contact_import(import_id)` | `GET /contacts/imports/{id}` |
| `preview_contact_import(import_id)` | `GET /contacts/imports/{id}/preview` |
| `start_contact_import(import_id, column_map, **fields)` | `POST /contacts/imports/{id}/start` |

`start_contact_import` and `upload_contact_import` take `on_conflict` (`upsert` or `skip`), `segments`, `topics` and `trigger_automations`; `upload_contact_import` also takes `column_map`. For the multipart upload, dict and list values are JSON-encoded and booleans sent as `true`/`false` for you. `file` is anything `requests` accepts as a file: an open file, bytes, or a `(filename, fileobj, content_type)` tuple.

```python
import requests

created = client.create_contact_import("contacts.csv", "text/csv", 48213).to_dict
upload = created["upload"]
with open("contacts.csv", "rb") as f:
    requests.request(upload["method"], upload["url"], headers=upload["headers"], data=f)
client.preview_contact_import(created["id"])
client.start_contact_import(
    created["id"],
    {"email": "Email", "first_name": "First name", "properties": {"plan": {"column": "Plan"}}},
    on_conflict="upsert",
)

with open("contacts.csv", "rb") as f:
    client.upload_contact_import(("contacts.csv", f, "text/csv"), column_map={"email": "Email"})
```

### Segments

| Method | Request |
|---|---|
| `list_segments(type=None, limit=None, after=None, before=None)` | `GET /segments` |
| `create_segment(name, **fields)` | `POST /segments` |
| `preview_segment(filter)` | `POST /segments/preview` |
| `get_segment_metrics(metrics=None, dimensions=None, segment_id=None)` | `GET /segments/metrics` |
| `get_segment(segment_id)` | `GET /segments/{id}` |
| `update_segment(segment_id, **fields)` | `PATCH /segments/{id}` |
| `delete_segment(segment_id)` | `DELETE /segments/{id}` |
| `list_segment_contacts(segment_id, limit=None, after=None, before=None)` | `GET /segments/{id}/contacts` |
| `add_segment_form(segment_id, form_id)` | `POST /segments/{id}/forms` (links a Paubox Forms form to a static segment) |
| `remove_segment_form(segment_id, form_id)` | `DELETE /segments/{id}/forms/{form_id}` |

`create_segment` and `update_segment` take `name` and `filter`; omit `filter` for a static segment.

```python
pro = {"type": "rule", "field": "contact.properties.plan", "operator": "eq", "value": "pro"}
client.preview_segment(pro)
segment_id = client.create_segment("Pro plan", filter=pro).to_dict["id"]
client.get_segment_metrics(metrics=["subscribers"], segment_id=[segment_id])
```

### Topics

| Method | Request |
|---|---|
| `list_topics(limit=None, after=None, before=None)` | `GET /topics` |
| `create_topic(name, default_subscription, **fields)` | `POST /topics` |
| `get_topic(topic_id)` | `GET /topics/{id}` |
| `update_topic(topic_id, **fields)` | `PATCH /topics/{id}` |
| `delete_topic(topic_id)` | `DELETE /topics/{id}` |

Optional fields are `description` and `visibility` (`public` or `private`).

```python
client.create_topic("Product news", "opt_in", visibility="public")
```

### Events

| Method | Request |
|---|---|
| `list_events(system=None, search=None, limit=None, after=None, before=None)` | `GET /events` |
| `create_event(name, **fields)` | `POST /events` |
| `send_event(event, **fields)` | `POST /events/send` |
| `get_event(event)` | `GET /events/{id}` |
| `update_event(event, schema)` | `PATCH /events/{id}` |
| `delete_event(event)` | `DELETE /events/{id}` |

`event` is the event's id or name. `send_event` takes exactly one of `contact_id`, `email` or `segment_id`, plus `payload`, `create_contact`, `first_name` and `last_name`.

```python
client.create_event("plan_upgraded", schema={"plan": "string", "seats": "number"})
client.send_event("plan_upgraded", email="jane@example.com", payload={"plan": "pro", "seats": 5})
```

### Broadcasts

| Method | Request |
|---|---|
| `list_broadcasts(status=None, limit=None, after=None, before=None)` | `GET /broadcasts` |
| `create_broadcast(segment_id, from_, subject, **fields)` | `POST /broadcasts` (always a draft) |
| `get_broadcast_metrics(start_date=None, end_date=None, timezone=None, granularity=None, metrics=None, dimensions=None, broadcast_id=None, domain=None)` | `GET /broadcasts/metrics` |
| `get_broadcast(broadcast_id)` | `GET /broadcasts/{id}` |
| `update_broadcast(broadcast_id, **fields)` | `PATCH /broadcasts/{id}` |
| `delete_broadcast(broadcast_id)` | `DELETE /broadcasts/{id}` |
| `duplicate_broadcast(broadcast_id)` | `POST /broadcasts/{id}/duplicate` |
| `get_broadcast_audience(broadcast_id)` | `GET /broadcasts/{id}/audience` |
| `preview_broadcast(broadcast_id, **fields)` | `POST /broadcasts/{id}/preview` |
| `send_broadcast_test(broadcast_id, to, **fields)` | `POST /broadcasts/{id}/test` |
| `send_broadcast(broadcast_id, **fields)` | `POST /broadcasts/{id}/send` |
| `cancel_broadcast(broadcast_id)` | `POST /broadcasts/{id}/cancel` |
| `list_broadcast_recipients(broadcast_id, type, email=None, bounce_type=None, url=None, limit=None, after=None, before=None)` | `GET /broadcasts/{id}/recipients`. `type` is required (`sent`, `delivered`, `opened`, `clicked`, `bounced`, ...); a missing or empty one raises before any network call |
| `list_broadcast_clicked_links(broadcast_id, limit=None, after=None, before=None)` | `GET /broadcasts/{id}/clicked-links` |

Broadcast fields are `name`, `segment_id`, `topic_id`, `from_`, `reply_to`, `subject`, `preview_text`, `html`, `text` and `template_id`. `preview_broadcast` takes `contact_id` and `test_values`; `send_broadcast_test` takes `test_values`; `send_broadcast` takes `scheduled_at` (RFC 3339 or `in <n> minutes|hours|days`; omit to send now) and `expected_recipients_count`.

```python
broadcast_id = client.create_broadcast(
    segment_id, "news@example.com", "What is new in October",
    name="October update", topic_id=topic_id,
    html='<p>Hi {{contact.first_name}}</p><p><a href="{{{unsubscribe_url}}}">Unsubscribe</a></p>',
).to_dict["id"]
count = client.get_broadcast_audience(broadcast_id).to_dict["recipients_count"]
client.send_broadcast_test(broadcast_id, ["qa@example.com"])
client.send_broadcast(broadcast_id, scheduled_at="in 2 hours", expected_recipients_count=count)
client.cancel_broadcast(broadcast_id)
client.get_broadcast_metrics(broadcast_id=[broadcast_id], metrics=["delivered", "opened"])
```

### Automations

| Method | Request |
|---|---|
| `list_automations(status=None, limit=None, after=None, before=None)` | `GET /automations` |
| `create_automation(name, **fields)` | `POST /automations` (always disabled) |
| `get_automation_metrics(start_date=None, end_date=None, timezone=None, granularity=None, metrics=None, dimensions=None, automation_id=None)` | `GET /automations/metrics` |
| `get_automation(automation_id)` | `GET /automations/{id}` |
| `update_automation(automation_id, **fields)` | `PATCH /automations/{id}` |
| `delete_automation(automation_id)` | `DELETE /automations/{id}` |
| `duplicate_automation(automation_id)` | `POST /automations/{id}/duplicate` |
| `stop_automation(automation_id, cancel_runs=None)` | `POST /automations/{id}/stop` |
| `list_automation_runs(automation_id, status=None, contact_id=None, limit=None, after=None, before=None)` | `GET /automations/{id}/runs` |
| `get_automation_run(automation_id, run_id)` | `GET /automations/{id}/runs/{run_id}` |

Automation fields are `name`, `status`, `steps` and `connections`.

```python
automation_id = client.create_automation(
    "Upgrade follow-up",
    steps=[
        {"key": "start", "type": "trigger", "config": {"event_name": "plan_upgraded"}},
        {"key": "follow_up", "type": "send_email",
         "config": {"template": {"id": template_id}, "from": "news@example.com"}},
    ],
    connections=[{"from": "start", "to": "follow_up", "type": "default"}],
).to_dict["id"]
client.update_automation(automation_id, status="enabled")
client.list_automation_runs(automation_id, status="running")
```

### Exports

| Method | Request |
|---|---|
| `list_exports(limit=None, after=None, before=None)` | `GET /exports` |
| `create_export(type, **fields)` | `POST /exports` (`202`, returns the full export) |
| `get_export(export_id)` | `GET /exports/{id}` (`download_url` once `completed`) |

`type` is `contacts`, `broadcast_recipients`, `broadcast_analytics` or `broadcast_report`. Optional fields are `layout`, `segment_id`, `contact_status`, `contact_ids`, `broadcast_id`, `broadcast_ids`, `start_date`, `end_date` and `search`.

```python
export_id = client.create_export("contacts", segment_id=segment_id).to_dict["id"]
client.get_export(export_id).to_dict["status"]
```

### Audit log

| Method | Request |
|---|---|
| `list_audit_log(actor_type=None, actor_id=None, action=None, resource_type=None, resource_id=None, resource_name=None, start_date=None, end_date=None, limit=None, after=None, before=None)` | `GET /audit-log` |

```python
client.list_audit_log(action="broadcast.scheduled", start_date="2026-10-01", limit=50)
```

### Settings

| Method | Request |
|---|---|
| `get_settings()` | `GET /settings` |
| `update_settings(**fields)` | `PATCH /settings` |

Sections are `business`, `sending`, `unsubscribe_page` and `auto_pause`. Sending a broadcast or enabling an automation needs `business.physical_address`.

```python
client.update_settings(business={"company_name": "Acme", "physical_address": "1 Main St, Springfield, IL 62701"})
```

### Templates

| Method | Request |
|---|---|
| `list_templates(folder_id=None, limit=None, after=None, before=None)` | `GET /templates` |
| `create_template(name, html, **fields)` | `POST /templates` (returns the full template) |
| `get_template(template)` | `GET /templates/{template}` |
| `update_template(template, **fields)` | `PATCH /templates/{template}` |
| `delete_template(template)` | `DELETE /templates/{template}` |
| `publish_template(template)` | `POST /templates/{template}/publish` |
| `duplicate_template(template)` | `POST /templates/{template}/duplicate` |
| `render_template(template, **fields)` | `POST /templates/{template}/render` |
| `revert_template(template, version_id)` | `POST /templates/{template}/revert` |
| `list_template_versions(template, limit=None, after=None, before=None)` | `GET /templates/{template}/versions` |
| `get_template_version(template, version_id)` | `GET /templates/{template}/versions/{version_id}` |

`template` is the template's id or alias. Template fields are `name`, `alias`, `subject`, `from_`, `reply_to`, `html`, `text`, `preview_text`, `editor_json`, `variables` and `folder_id`. `render_template` takes `variables` and `version`.

```python
client.create_template("Welcome", "<p>Hi {{first_name}}</p>", alias="welcome", subject="Welcome")
client.publish_template("welcome")
client.render_template("welcome", variables={"first_name": "Jane"})
```

### Template folders

| Method | Request |
|---|---|
| `list_template_folders(limit=None, after=None, before=None)` | `GET /template-folders` |
| `create_template_folder(name)` | `POST /template-folders` (returns the full folder) |
| `get_template_folder(folder_id)` | `GET /template-folders/{id}` |
| `update_template_folder(folder_id, name)` | `PATCH /template-folders/{id}` |
| `delete_template_folder(folder_id)` | `DELETE /template-folders/{id}` |

### Suppressions

| Method | Request |
|---|---|
| `list_suppressions(origin=None, reason=None, limit=None, after=None, before=None)` | `GET /suppressions` |
| `create_suppression(email, **fields)` | `POST /suppressions` (returns the full suppression) |
| `get_suppression(suppression)` | `GET /suppressions/{suppression}` |
| `delete_suppression(suppression)` | `DELETE /suppressions/{suppression}` |
| `add_suppressions(emails)` | `POST /suppressions/batch/add` (up to 100; returns `{"data": [...]}`, one entry per address) |
| `remove_suppressions(emails=None, ids=None)` | `POST /suppressions/batch/remove` (up to 100; pass exactly one, otherwise `ValueError`; returns `{"data": [...]}`, the removed rows) |

`suppression` is the suppression's id or email. `create_suppression` takes `reason` and `source`.

```python
client.create_suppression("jane@example.com", reason="manual")
client.add_suppressions(["a@example.com", "b@example.com"])
client.remove_suppressions(emails=["a@example.com"])
```

Brands and the unsubscribe page logo upload (`PUT`/`DELETE /settings/unsubscribe_page/logo`) are in the contract but are not available at the public base URL yet, so the SDK has no methods for them.

---

## Forms API — `PauboxFormsClient`

The Forms API has two kinds of endpoints:

- **Public endpoints** (`get_form`, `submit_form`) — no API key is required. They are intended to be called by form respondents (or on their behalf), and send no auth headers even when the client has an `api_key`, except `submit_form` on a form that requires hCaptcha (below).
- **Authenticated endpoints** (everything else) — require a **Paubox scoped API key** with the **`forms` scope**, sent as `Authorization: Bearer <api_key>`. JWTs are also accepted. Calling an authenticated method without an `api_key` raises `ValueError` before any network call.

### Constructor

```python
PauboxFormsClient(base_url="https://api.paubox.com/v1/forms", api_key=None)
```

| Parameter | Type | Default | Description |
|---|---|---|---|
| `base_url` | `str` | `"https://api.paubox.com/v1/forms"` | Forms API base URL. Override for testing. |
| `api_key` | `str` or `None` | `None` | Paubox scoped API key with the `forms` scope (or a JWT). Required only for authenticated endpoints. |

### `get_form(form_id)`

Retrieve a form's full definition (metadata, HTML, JSON schema, CSS).

```
GET {base_url}/public/form_data/{form_id}
```

**Parameters**

| Parameter | Type | Description |
|---|---|---|
| `form_id` | `str` | UUID of the form to retrieve |

**Returns** `Response` — `status_code` 200. `response.to_dict` contains the form object:

| Field | Type | Description |
|---|---|---|
| `id` | `str` (UUID) | Form UUID |
| `title` | `str` | Form title |
| `description` | `str` or `null` | Optional description |
| `form_html` | `str` or `null` | Rendered HTML for embedding |
| `form_json` | `object` or `null` | JSON schema of form fields |
| `form_css` | `str` or `null` | CSS for the form |
| `active` | `bool` | Whether the form accepts submissions |
| `signable` | `bool` | Whether the form supports signatures |
| `submission_count` | `int` | Total submissions received |
| `customer_id` | `int` | Owning customer ID |
| `created_at` | `str` (ISO 8601) | Creation timestamp |
| `updated_at` | `str` (ISO 8601) | Last updated timestamp |

**Raises** `requests.exceptions.HTTPError` on 404 (form not found) or other HTTP errors.

**Example**

```python
import paubox

client = paubox.PauboxFormsClient()
response = client.get_form("550e8400-e29b-41d4-a716-446655440000")
form = response.to_dict
print(form["title"])     # "Patient Intake Form"
print(form["active"])    # True
```

### `submit_form(form_id, form_data, attachments=None)`

Submit a respondent's answers for a form. Maximum request size is **250 MB**.

```
POST {base_url}/api/forms/{form_id}/submissions
```

**Parameters**

| Parameter | Type | Required | Description |
|---|---|---|---|
| `form_id` | `str` | Yes | UUID of the form being submitted |
| `form_data` | `dict` | Yes | Key-value pairs matching the form's field schema (`form_json`). Structure varies per form. |
| `attachments` | `list` or `None` | No | List of attachment dicts. Each must have `name` (filename) and `content` (base64-encoded bytes). |

**Returns** `Response` — `status_code` 201, empty body (`response.to_dict` is `None`).

**Raises**
- `ValueError` — if `form_data` is `None` or empty.
- `requests.exceptions.HTTPError` — on 400 (missing `form_data`) or 404 (form not found).

**Forms that require hCaptcha:** only a person on the form page can pass that check. For such a form, `submit_form` sends the response with the client's API key instead (`api_key`). The key needs the `forms` scope and access to the form, and is sent only when the form asks for it. Without such a key nothing is submitted, and the method raises `HTTPError` for the 422.

**Examples**

Text fields only:

```python
import paubox

client = paubox.PauboxFormsClient()
response = client.submit_form(
    "550e8400-e29b-41d4-a716-446655440000",
    form_data={"first_name": "Jane", "last_name": "Doe", "email": "jane@example.com"}
)
print(response.status_code)  # 201
```

With file attachments:

```python
import paubox
import base64

client = paubox.PauboxFormsClient()

with open("consent.pdf", "rb") as f:
    encoded = base64.b64encode(f.read()).decode("utf-8")

response = client.submit_form(
    "550e8400-e29b-41d4-a716-446655440000",
    form_data={"first_name": "Jane", "signature": "{signature_field}"},
    attachments=[{"name": "consent.pdf", "content": encoded}]
)
print(response.status_code)  # 201
```

### `list_forms(customer_id=None, form_id=None, search=None, order=None, order_by=None, archived=None, active=None, page=None, items=None)`

**Authenticated.** List forms visible to the API key, with filtering, ordering, and pagination.

```
GET {base_url}/api/forms
Authorization: Bearer {api_key}
```

**Parameters** (all optional; `None` values are omitted from the query string; booleans are serialized as lowercase `"true"`/`"false"`)

| Parameter | Type | Description |
|---|---|---|
| `customer_id` | `int` or `None` | Customer whose forms to list. Effectively required for API-key callers — the server returns 403 Forbidden when omitted. Pass the customer ID your key is scoped to (or a related customer's) |
| `form_id` | `str` or `None` | Filter to a single form UUID |
| `search` | `str` or `None` | Matches against form title and description |
| `order` | `str` or `None` | `"asc"` or `"desc"` (default `"desc"`) |
| `order_by` | `str` or `None` | One of `title`, `updated_at`, `submission_count`; anything else falls back to `created_at` |
| `archived` | `bool` or `None` | Filter by archived state |
| `active` | `bool` or `None` | Filter by active state |
| `page` | `int` or `None` | Page number (default 1) |
| `items` | `int` or `None` | Items per page (default 50, server caps at 100) |

**Returns** `Response` — `response.to_dict`:

| Field | Type | Description |
|---|---|---|
| `results` | `list` | List of form objects |
| `page_info` | `object` | `{"count", "pages", "page", "items"}` |

**Raises**
- `ValueError` — if the client has no `api_key`.
- `requests.exceptions.HTTPError` — on auth failure or other HTTP errors.

**Example**

```python
import paubox

client = paubox.PauboxFormsClient(api_key="YOUR_SCOPED_API_KEY")
response = client.list_forms(customer_id=12345, search="intake", order="asc", order_by="title", items=25)
for form in response.to_dict["results"]:
    print(form["title"])
```

### `get_form_by_id(form_id)`

**Authenticated.** Retrieve a single form — the authenticated variant of the public `get_form`.

```
GET {base_url}/api/forms/{form_id}
Authorization: Bearer {api_key}
```

**Parameters**

| Parameter | Type | Description |
|---|---|---|
| `form_id` | `str` | UUID of the form to retrieve |

**Returns** `Response` — `response.to_dict` is `{"data": {...form...}}`.

**Raises**
- `ValueError` — if the client has no `api_key`.
- `requests.exceptions.HTTPError` — on 404 (form not found) or other HTTP errors.

### `create_form(title, form_json, customer_id, description=None, form_html=None, form_css=None, recipient=None, signable=False, signature_confirmation_label=None, subscription_list_id=None, form_type=None, active=False, version=1, submission_count=0)`

**Authenticated.** Create a new form.

```
POST {base_url}/api/forms
Authorization: Bearer {api_key}
```

**Parameters** (optional parameters that are `None` are omitted from the JSON body)

| Parameter | Type | Required | Description |
|---|---|---|---|
| `title` | `str` | Yes | Form title |
| `form_json` | `dict` | Yes | Form definition (JSON schema of form fields) |
| `customer_id` | `int` | Yes | Owning customer ID |
| `description` | `str` or `None` | No | Form description |
| `form_html` | `str` or `None` | No | Rendered HTML for embedding |
| `form_css` | `str` or `None` | No | CSS for the form |
| `recipient` | `str` or `None` | No | Comma-separated string of notification email addresses |
| `signable` | `bool` | No | Whether the form supports signatures (default `False`) |
| `signature_confirmation_label` | `str` or `None` | No | Label for the signature confirmation checkbox |
| `subscription_list_id` | `str` or `None` | No | Legacy Paubox Marketing subscription list ID. Still honoured for forms already linked this way; link new forms to a Marketing segment with `POST https://api.paubox.com/v1/email/segments/{id}/forms` instead |
| `form_type` | `str` or `None` | No | Form type — sent as the JSON key `"type"` |
| `active` | `bool` | No | Whether the form accepts submissions (default `False`) |
| `version` | `int` | No | Form version (default `1`) |
| `submission_count` | `int` | No | Initial submission count (default `0`) |

**Returns** `Response` — `response.to_dict` is `{"id": "<new-uuid>"}`.

**Raises**
- `ValueError` — if the client has no `api_key`.
- `requests.exceptions.HTTPError` — on validation or other HTTP errors.

**Example**

```python
import paubox

client = paubox.PauboxFormsClient(api_key="YOUR_SCOPED_API_KEY")
response = client.create_form(
    title="Patient Intake Form",
    form_json={"fields": [{"name": "first_name", "type": "text"}]},
    customer_id=12345,
    recipient="intake@yourdomain.com",
    active=True
)
new_form_id = response.to_dict["id"]
```

### `update_form(form_id, title=None, description=None, form_json=None, vanity_url=None, recipient=None, active=None, subscription_list_id=None)`

**Authenticated.** Update a form. PATCH-style merge on the server: only keys present in the body are changed, so the SDK includes only the arguments that are not `None`.

```
PUT {base_url}/api/forms/{form_id}
Authorization: Bearer {api_key}
```

**Parameters**

| Parameter | Type | Required | Description |
|---|---|---|---|
| `form_id` | `str` | Yes | UUID of the form to update |
| `title` | `str` or `None` | No | New title |
| `description` | `str` or `None` | No | New description |
| `form_json` | `dict` or `None` | No | New form definition |
| `vanity_url` | `str` or `None` | No | New vanity URL. Note: the server currently accepts this field but does not persist it — the value is silently ignored even though the call returns 200 |
| `recipient` | `str` or `None` | No | Comma-separated notification email addresses |
| `active` | `bool` or `None` | No | Activate/deactivate the form |
| `subscription_list_id` | `str` or `None` | No | Legacy Paubox Marketing subscription list ID. Still honoured for forms already linked this way; link new forms to a Marketing segment with `POST https://api.paubox.com/v1/email/segments/{id}/forms` instead |

**Returns** `Response` — `response.to_dict` is `{"detail": "Form updated successfully", "form_id": "<id>"}`.

**Raises**
- `ValueError` — if the client has no `api_key`.
- `requests.exceptions.HTTPError` — on 404 (form not found) or other HTTP errors.

### `archive_form(form_id)`

**Authenticated.** Archive a form (archiving also deactivates the form server-side).

```
POST {base_url}/api/forms/{form_id}/archive
Authorization: Bearer {api_key}
```

**Parameters**

| Parameter | Type | Description |
|---|---|---|
| `form_id` | `str` | UUID of the form to archive |

**Returns** `Response` — `response.to_dict` is `{"detail": "Form archived."}`.

**Raises**
- `ValueError` — if the client has no `api_key`.
- `requests.exceptions.HTTPError` — on 404 (form not found) or other HTTP errors.

### `unarchive_form(form_id)`

**Authenticated.** Unarchive a form.

```
POST {base_url}/api/forms/{form_id}/unarchive
Authorization: Bearer {api_key}
```

**Parameters**

| Parameter | Type | Description |
|---|---|---|
| `form_id` | `str` | UUID of the form to unarchive |

**Returns** `Response` — `response.to_dict` is `{"detail": "Form unarchived."}`.

**Raises**
- `ValueError` — if the client has no `api_key`.
- `requests.exceptions.HTTPError` — on 404 (form not found) or other HTTP errors.

### `copy_form(form_id, title)`

**Authenticated.** Copy an existing form under a new title.

```
POST {base_url}/api/forms/copy
Authorization: Bearer {api_key}
```

**Body** `{"form_id": "<source-uuid>", "title": "<new title>"}`

**Parameters**

| Parameter | Type | Description |
|---|---|---|
| `form_id` | `str` | UUID of the source form |
| `title` | `str` | Title for the copy |

**Returns** `Response` — `response.to_dict` is the full new form object (fresh UUID, `vanity_url` cleared, `submission_count` 0).

**Raises**
- `ValueError` — if the client has no `api_key`.
- `requests.exceptions.HTTPError` — on 404 (source form not found) or other HTTP errors.

### `get_form_stats(customer_id=None)`

**Authenticated.** Retrieve aggregate form statistics.

```
GET {base_url}/api/forms/stats
Authorization: Bearer {api_key}
```

**Parameters**

| Parameter | Type | Required | Description |
|---|---|---|---|
| `customer_id` | `int` or `None` | No | Customer to report on (defaults server-side to the key's customer) |

**Returns** `Response` — `response.to_dict`:

| Field | Type | Description |
|---|---|---|
| `active_form_count` | `int` | Number of active forms |
| `total_submission_count` | `int` | Total submissions across all forms |
| `submissions_last_7_days` | `int` | Submissions received in the last 7 days |

**Raises**
- `ValueError` — if the client has no `api_key`.
- `requests.exceptions.HTTPError` — on auth failure or other HTTP errors.

### `list_submissions(form_id, submission_id=None, order_by=None, order=None, page=None, items=None)`

**Authenticated.** List a form's submissions, with ordering and pagination.

```
GET {base_url}/api/forms/{form_id}/submissions
Authorization: Bearer {api_key}
```

**Parameters** (`None` values are omitted from the query string)

| Parameter | Type | Required | Description |
|---|---|---|---|
| `form_id` | `str` | Yes | UUID of the form |
| `submission_id` | `str` or `None` | No | Filter to a single submission UUID |
| `order_by` | `str` or `None` | No | `submitter_email`; anything else falls back to `created_at` |
| `order` | `str` or `None` | No | `"asc"` or `"desc"` |
| `page` | `int` or `None` | No | Page number |
| `items` | `int` or `None` | No | Items per page (server caps at 100) |

**Returns** `Response` — `response.to_dict` is `{"data": [submission...], "total", "page", "items"}`. Each submission object:

| Field | Type | Description |
|---|---|---|
| `id` | `str` (UUID) | Submission UUID |
| `form_id` | `str` (UUID) | Parent form UUID |
| `form_data` | `str` | Submitted data as a JSON **string** — parse with `json.loads` |
| `storage_type` | `str` or `null` | Storage backend for the submission |
| `storage_url` | `str` or `null` | Storage location URL |
| `submitter_email` | `str` or `null` | Respondent's email address |
| `recipients` | `str` or `null` | Notification recipients |
| `attachment_name` | `str` or `null` | Attachment filename |
| `attachment_url` | `str` or `null` | Attachment URL |
| `attachment_type` | `str` or `null` | Attachment content type |
| `created_at` | `str` (ISO 8601) | Submission timestamp |

**Raises**
- `ValueError` — if the client has no `api_key`.
- `requests.exceptions.HTTPError` — on 404 (form not found) or other HTTP errors.

### `export_submissions_csv(form_id, submission_id=None)`

**Authenticated.** Export a form's submissions as CSV — all submissions, or a single one.

```
GET {base_url}/api/forms/{form_id}/submissions/submission-csv                    # all submissions
GET {base_url}/api/forms/{form_id}/submissions/submission-csv/{submission_id}    # single submission
Authorization: Bearer {api_key}
```

**Parameters**

| Parameter | Type | Required | Description |
|---|---|---|---|
| `form_id` | `str` | Yes | UUID of the form |
| `submission_id` | `str` or `None` | No | Export a single submission instead of all |

**Returns** `Response` — CSV bytes (`text/csv`, attachment). Use `response.content` for the bytes.

**Raises**
- `ValueError` — if the client has no `api_key`.
- `requests.exceptions.HTTPError` — on 404 (form or submission not found) or other HTTP errors.

**Example**

```python
import paubox

client = paubox.PauboxFormsClient(api_key="YOUR_SCOPED_API_KEY")
response = client.export_submissions_csv("550e8400-e29b-41d4-a716-446655440000")
with open("submissions.csv", "wb") as f:
    f.write(response.content)
```

### `export_submission_pdf(form_id, submission_id)`

**Authenticated.** Export a single submission as a PDF.

```
GET {base_url}/api/forms/{form_id}/submissions/{submission_id}/submission-pdf
Authorization: Bearer {api_key}
```

**Parameters**

| Parameter | Type | Description |
|---|---|---|
| `form_id` | `str` | UUID of the form |
| `submission_id` | `str` | UUID of the submission |

**Returns** `Response` — PDF bytes (`application/pdf`). Use `response.content` for the bytes.

**Raises**
- `ValueError` — if the client has no `api_key`.
- `requests.exceptions.HTTPError` — on 404 (form or submission not found) or other HTTP errors.

**Example**

```python
import paubox

client = paubox.PauboxFormsClient(api_key="YOUR_SCOPED_API_KEY")
response = client.export_submission_pdf(
    "550e8400-e29b-41d4-a716-446655440000",
    "9b2d1c3e-4f5a-6789-abcd-ef0123456789"
)
with open("submission.pdf", "wb") as f:
    f.write(response.content)
```

---

## Webhooks API — `PauboxWebhooksClient`

Manages webhook subscriptions: which URL Paubox notifies, for which events.

Every endpoint requires a **Paubox scoped API key**, sent as `Authorization: Bearer <api_key>` — the same scheme as Forms, and a different one from the Email API's `Token token=`. Unlike `PauboxFormsClient` there are no public routes, so calling any method without an `api_key` raises `ValueError` before a network call.

Which events a key may subscribe to is decided by its scopes. Subscribing to an event the key is not scoped for returns `403`; an unrecognised event returns `422`.

**Available events**

| Event | Fires when |
| --- | --- |
| `forms.submission.created` | A form submission is received |
| `api_mail_log_delivered` | An Email API message is delivered |
| `api_mail_log_opened` | A delivered message is opened |
| `api_mail_log_temporary_failure` | Delivery fails temporarily |
| `api_mail_log_permanent_failure` | Delivery fails permanently |
| `email.inbound.received` | Inbound mail is received |

The four Email API events keep their legacy `api_mail_log_` names, so a receiver written
against the old Email API webhooks keeps working unchanged. Note these are the names on
the wire: `delivered` or `failed` on their own are rejected as unknown.

The SDK does not check these names. The catalog lives in the service, so an event added
later works here without upgrading the SDK.

> **Breaking change.** These five methods previously lived on `PauboxApiClient` and targeted the legacy Email API at `/v1/email/webhook_endpoints` with **integer** ids and `Token token=` auth. They now live on `PauboxWebhooksClient`, target the webhooks service, and take **UUID** ids. The method names are unchanged.

### Constructor

```python
PauboxWebhooksClient(base_url="https://api.paubox.com/v1/webhooks", api_key=None)
```

| Parameter | Type | Default | Description |
|---|---|---|---|
| `base_url` | `str` | `"https://api.paubox.com/v1/webhooks"` | Webhooks API base URL. Override for testing. |
| `api_key` | `str` or `None` | `None` | Paubox scoped API key. Required for every endpoint. |

### `list_webhook_endpoints(page=None, items=None)`

List the endpoints this key can act on. Endpoints carrying an event the key is not scoped for are filtered out by the service.

Returns a `Response` whose `to_dict` is `{"data": [...], "page_info": {...}}`.

**`page_info["count"]` is the total number of matching endpoints, not the length of the returned page.**

### `create_webhook_endpoint(target_url, events)`

Subscribe a URL to one or more events. `target_url` must be an `https` URL resolving to a publicly routable address.

```python
body = client.create_webhook_endpoint(
    "https://hooks.example.com/paubox", ["forms.submission.created"]
).to_dict
body["data"]["signing_secret"]  # persist this now
```

`signing_secret` is returned **only here** — it is absent from `get_webhook_endpoint` and `list_webhook_endpoints`. A lost secret means replacing the endpoint.

Event names are **not** validated client-side: the catalog belongs to the service and grows without an SDK release.

### `get_webhook_endpoint(endpoint_id)`

Returns a `Response` whose `to_dict` is `{"data": {...}}`, without the signing secret.

A malformed UUID and another tenant's id both return `404` with the same message — the service gives no existence oracle. A non-UUID `endpoint_id` raises `ValueError` before any request.

### `update_webhook_endpoint(endpoint_id, target_url=None, status=None, events=None)`

Partial update — only the arguments given are sent, so changing `target_url` leaves `events` and `status` untouched. `status` accepts `"active"` or `"disabled"`. Passing nothing to change raises `ValueError`.

### `delete_webhook_endpoint(endpoint_id)`

Deletes the endpoint, stopping every event on it. The service answers `204` with no body, so `to_dict` is `None`.

### Webhook errors

Failures raise `requests.exceptions.HTTPError` with the **service's own message** promoted onto it, so a caller sees `target_url: must be an https URL` rather than `422 Client Error: Unprocessable Entity for url: ...`. The original response stays on `error.response`.

Note a duplicate `target_url` is **`422`, not `409`**.

---

## Error Handling

All client methods raise `requests.exceptions.HTTPError` on non-2xx responses. The `handle_error` helper (`paubox.helpers.errors`) prints the error response body to stdout before re-raising, which aids debugging, and sets `name`, `message`, `title`, `details` and `code` on the error from whichever error format the body uses (`None` when absent).

```python
import requests
import paubox

client = paubox.PauboxFormsClient()
try:
    response = client.get_form("nonexistent-uuid")
except requests.exceptions.HTTPError as e:
    print(e.response.status_code)  # 404
```

`submit_form` additionally raises `ValueError` before any network call if `form_data` is falsy:

```python
try:
    client.submit_form("form-uuid", form_data=None)
except ValueError as e:
    print(e)  # "form_data is required and must not be empty"
```

Authenticated Forms methods likewise raise `ValueError` before any network call if the client was constructed without an `api_key`.

---

## Mail Helper — `Mail`

Convenience class for building Email API message dicts. Located in `paubox.helpers.mail`.

### Constructor

```python
Mail(from_, subject, recipients, content, optional_headers=None)
```

| Parameter | Type | Description |
|---|---|---|
| `from_` | `str` | Sender email address |
| `subject` | `str` | Email subject |
| `recipients` | `list[str]` | List of recipient email addresses |
| `content` | `dict` | `{"text/plain": "...", "text/html": "..."}`. HTML is auto-encoded to base64. |
| `optional_headers` | `dict` or `None` | See table below |

**Optional headers**

| Key | Type | Description |
|---|---|---|
| `reply_to` | `str` | Reply-to address |
| `bcc` | `str` or `list` | BCC recipient(s) |
| `cc` | `list[str]` | CC recipients |
| `attachments` | `list[dict]` | Each dict: `{"fileName": "...", "contentType": "...", "content": "<base64>"}` |
| `forceSecureNotification` | `bool` or `str` | Send as secure portal notification |
| `allowNonTLS` | `bool` | Allow delivery without TLS (non-PHI only) |

### `get()`

Returns the formatted message dict ready to pass to `PauboxApiClient.send()`.
