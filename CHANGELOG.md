# Changelog

All notable changes to this project will be documented in this file.

## [2.2.0](https://github.com/Paubox/paubox-python3/compare/v2.1.1...v2.2.0) (2027-01-01)


### Features

* **forms:** submit to forms that require hCaptcha with the API key ([#38](https://github.com/Paubox/paubox-python3/issues/38)) ([ccf0a19](https://github.com/Paubox/paubox-python3/commit/ccf0a1937ab0a875045ad042b6e4b85999faeddc))

## [2.1.1](https://github.com/Paubox/paubox-python3/compare/v2.1.0...v2.1.1) (2026-12-16)


### Documentation

* install from a GitHub release tag, not PyPI ([#36](https://github.com/Paubox/paubox-python3/issues/36)) ([0c6283b](https://github.com/Paubox/paubox-python3/commit/0c6283b6b5565881be991c6dfdd924cc4acd4766))

## [2.1.0](https://github.com/Paubox/paubox-python3/compare/v2.0.0...v2.1.0) (2026-12-15)


### Features

* add the Email API's marketing resources (contacts, segments, broadcasts, automations and more) ([#34](https://github.com/Paubox/paubox-python3/issues/34)) ([82e24e0](https://github.com/Paubox/paubox-python3/commit/82e24e021bc0e5128f66aa15aab102595053e04b))

## [2.0.0](https://github.com/Paubox/paubox-python3/compare/v1.4.1...v2.0.0) (2026-10-14)


### ⚠ BREAKING CHANGES

* move webhook CRUD to the pb_webhooks service ([#31](https://github.com/Paubox/paubox-python3/issues/31))

### Features

* move webhook CRUD to the pb_webhooks service ([#31](https://github.com/Paubox/paubox-python3/issues/31)) ([c0613ec](https://github.com/Paubox/paubox-python3/commit/c0613ec483b4a6eaac91d4a34ea9a5b4421caedb))

## [1.4.1](https://github.com/Paubox/paubox-python3/compare/v1.4.0...v1.4.1) (2026-10-02)


### Bug Fixes

* **receiving:** key attachments by attachment_id and match the receiving API ([#28](https://github.com/Paubox/paubox-python3/issues/28)) ([5489939](https://github.com/Paubox/paubox-python3/commit/54899398c8257b836ea4dfea36853473878a7297))

## [1.4.0](https://github.com/Paubox/paubox-python3/compare/v1.3.0...v1.4.0) (2026-09-17)


### Features

* webhook endpoint CRUD support ([#26](https://github.com/Paubox/paubox-python3/issues/26)) ([4e56cd5](https://github.com/Paubox/paubox-python3/commit/4e56cd521a552e42e40b8746aa7b7d0dc8d21515))

## [1.3.0](https://github.com/Paubox/paubox-python3/compare/v1.2.0...v1.3.0) (2026-09-16)


### Features

* add receiving (inbound email) endpoints ([#24](https://github.com/Paubox/paubox-python3/issues/24)) ([11442b0](https://github.com/Paubox/paubox-python3/commit/11442b063754eef47842419fa1574a53b43e3569))

## [1.2.0](https://github.com/Paubox/paubox-python3/compare/v1.1.0...v1.2.0) (2026-09-09)


### Features

* add scheduled send support ([#21](https://github.com/Paubox/paubox-python3/issues/21)) ([09438b3](https://github.com/Paubox/paubox-python3/commit/09438b33ce21fd9fe4fc67b1d64f9800f930770d))


### Bug Fixes

* target the documented /v1/email and /v1/forms base URLs ([#19](https://github.com/Paubox/paubox-python3/issues/19)) ([484728e](https://github.com/Paubox/paubox-python3/commit/484728ec464f372c74304558f159d401d46fef6d))

## [1.1.0](https://github.com/Paubox/paubox-python3/compare/v1.0.1...v1.1.0) (2026-08-21)

First release since `1.0.1` in June 2021. It carries everything that accumulated
in the repo under the `1.1.0`, `1.2.0`, and `1.3.0` version bumps, none of which
were ever uploaded to PyPI or tagged.

### 🚀 New Features

- Add `PauboxFormsClient` with support for the Paubox Forms API (public endpoints, no API key required)
  - `get_form(form_id)` — retrieve form metadata, HTML, JSON schema, and CSS by UUID
  - `submit_form(form_id, form_data, attachments=None)` — submit form data with optional file attachments (up to 250 MB)
- Export `PauboxFormsClient` from the top-level `paubox` package
- Add authenticated Paubox Forms endpoints to `PauboxFormsClient` (scoped API keys with the `forms` scope, sent as `Authorization: Bearer <key>`; JWTs also accepted)
  - `PauboxFormsClient(base_url, api_key=None)` — new optional `api_key` constructor argument (backward compatible)
  - Form management: `list_forms(...)`, `get_form_by_id(form_id)`, `create_form(...)`, `update_form(...)`, `archive_form(form_id)`, `unarchive_form(form_id)`, `copy_form(form_id, title)`, `get_form_stats(customer_id=None)`
  - Submissions: `list_submissions(...)`, `export_submissions_csv(form_id, submission_id=None)`, `export_submission_pdf(form_id, submission_id)`
  - Existing public endpoints (`get_form`, `submit_form`) still send no auth headers
- Add `Response.content` property exposing the raw response bytes (for CSV/PDF exports)
- A username (per-customer endpoint name) is no longer required to authenticate the Paubox APIs — an API key alone is enough
- `PauboxApiClient` `host` is now optional and defaults to `https://api.paubox.com/v1`, so `PauboxApiClient("YOUR_API_KEY")` works with no host configured. The `PAUBOX_HOST` environment variable and the `host` constructor argument are still honored as overrides (backward compatible)
- Forms base URL moved from `https://apx.paubox.com/forms` to `https://api.paubox.com/forms`

### 🎉 Enhancements

- Remove the `http://localhost` fallback in `PauboxApiClient.send()` — the client now always uses the configured host (or the new default)
- Add unit tests for `PauboxFormsClient` and all authenticated methods (no live credentials required)
- Add `CLAUDE.md` project guide and `api.md` full API reference

### 🔒 Hardening

- Validate every caller-supplied value interpolated into a request URL path. A `form_id` or `submission_id` containing `..`, `/`, `?` or `#` would otherwise change which endpoint is called: `requests` resolves dot-segments while preparing a URL, so the retargeting happens client-side, and a rewritten path can leave the `/forms` base path on the same host and carry the `Authorization` header with it.
  - Authenticated endpoints raise `ValueError` unless the id is a UUID.
  - `get_form` and `submit_form` percent-encode the id rather than rejecting it, so any id they accepted before still works. The bare dot-segments `.` and `..` are rejected, because encoding cannot neutralize them — `quote()` leaves `.` alone and `requests` un-escapes `%2E` during preparation.
- No published release was affected: the newest version on PyPI predates `PauboxFormsClient` entirely.

### 📚 Documentation

- Link Paubox Community discussions
- Update `paubox.com` / `paubox.net` links to current URLs

## v1.0.1 / 2021-06-09

### 🎉 Enhancements

- [#3](https://github.com/Paubox/paubox-python3/pull/3) Add `requests` dependency to `setup.py`. ([@niwong](https://github.com/niwong))

## v1.0.0 / 2021-05-12

### 🚀 Major Release

This is the first release of the official Paubox-python3 package. This package is not intended to be backwards compatible with Python2, and users who are using Python2 should navigate to our Python2 [paubox-python](https://github.com/Paubox/paubox-python) package.

- [#1](https://github.com/Paubox/paubox-python3/pull/1) Build a working version of the Paubox-python3 SDK. ([@niwong](https://github.com/niwong))
