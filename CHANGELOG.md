# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

## [Unreleased]

### Fixed

- `LinkBlock.clean()` now reports a missing link value with Django's translated `This field is required.` message, instead of an untranslatable sentence built from the Python field name.

## [2.0] - 2026-12-07

### Added

- Support for Django 6.0 and Wagtail 7.3/7.4.
- Optional anchor for Page links, so a link can point to a section of another page (e.g.
  `/about-us/#team`) and still follow the page if it is moved or renamed (Thibaud Demay).
- Optional querystring for Page links (e.g. `/events/?tab=past`).
- `LinkBlock` can be extended with `get_<type>_url()` and `clean_<type>()` methods, and
  `get_url_field_default_values()`, so subclasses can add or change link types without copying
  `get_url()` and `clean()`. See "Extending" in the README (D Chukhin).
- A `blocks/link_block.html` template again, so `{% include_block %}` on a `LinkBlock` works. It
  renders nothing for an empty link, rather than `href="None"`.

### Changed

- `get_url()` returns `None` for an empty Custom URL, Email, Phone or Anchor link. Previously
  these returned `""`, `"mailto:"`, `"tel:"` or `"#"`.
- `LinkBlock` has new `page_querystring` and `page_anchor` child blocks. This doesn't change the
  database, but `makemigrations` will create new migrations for every `StreamField` that uses
  `LinkBlock`, and `makemigrations --check` will fail until they are created.
- A leading `#` is now stripped from anchors when saving, so a bare `#` no longer passes
  validation.
- `get_url()` caches its result, so calling it several times (e.g. in a template) only looks up a
  page's URL once.
- The block icon is Wagtail's built-in `link` icon instead of `fa-share-square`, which needed a
  FontAwesome icon set to show. Use `LinkBlock(icon="fa-share-square")` to keep the old one.
- The admin JS and CSS now load only on pages with a `LinkBlock`, via a telepath block
  definition, instead of on every admin page. Projects that reused the `link_block` classes on
  their own blocks no longer get the field toggling there. Projects that register their own
  telepath adapter for a `LinkBlock` subclass should extend `LinkBlockAdapter` and the
  `wagtail_link_block.blocks.LinkBlock` JS definition to keep it.

### Fixed

- Anchor links saved with a leading `#` (e.g. `#foo`) now render as `#foo` instead of `##foo`.
- The help text in the admin form no longer shows an empty icon, matching Wagtail's own blocks.
- A `LinkBlock` in a `StreamField` now shows its name (e.g. "Link") in the "+" block menu instead
  of a blank entry. On Wagtail 7.0 a `LinkBlock` inside a `StructBlock` now shows a label too, like
  other nested `StructBlock`s.
- In the admin form, `LinkBlock` subclass children whose names are part of a link field name
  (e.g. `age`, part of `page`) are no longer hidden or shown as required.
- The admin form's help text uses the same markup and styling as Wagtail's own StructBlock.
- Duplicated or newly added `LinkBlock`s now show the fields for their selected link type, instead
  of hiding them all until the link type is changed.
- A collapsed `LinkBlock` is summarised by its selected link (e.g. the page title or email),
  instead of the first child with a value, such as "No" from the hidden new window toggle.

### Removed

- Support for Wagtail 6.x. Wagtail 7.0 or newer is now required.
- Support for Django 5.1.

### Security

- Pin GitHub Actions to commit hashes and tighten publish workflow permissions.

## [1.2] - 2026-03-26

### Added

- Support for Wagtail 7 and Python 3.13/3.14 (Nick Moreton).
- Supported Django versions are now declared: 4.2, 5.1 and 5.2.
- "Open in new window" option for file links (Kyle Stevenson).
- Test suite (D Chukhin) and a tox/CI matrix covering the supported Python/Django/Wagtail
  versions.

### Changed

- README recommends `rel="noopener noreferrer"` on links that open in a new window.
- Packaging moved from Poetry to setuptools, and releases are published to PyPI with trusted
  publishing.
- Licence metadata uses the SPDX `BSD-3-Clause` identifier.

### Removed

- Support for Wagtail versions older than 6.3. Wagtail 6.3 or newer is now required.
- Support for Python versions older than 3.10.
- Fallback imports for Wagtail 2.x (`wagtail.core`).
- Example `blocks/link_block.html` template. `LinkBlock` still names this template in its
  `Meta`, so rendering a `LinkBlock` directly with `{% include_block %}` now raises
  `TemplateDoesNotExist`. To upgrade, either provide your own `blocks/link_block.html`, or render
  the link in the parent block's template with `{{ value.link.get_url }}`.

## [1.1.7] - 2023-10-04

The version number jumped from 0.1.6 to 1.1.7. There are no 0.2–1.1.6 releases.

### Fixed

- `LinkBlock(required=True)` now makes the "Link to" choice required, and the admin form shows
  it as required.

## [0.1.6] - 2023-03-14

### Added

- Support for Wagtail 3+ import paths (`wagtail.blocks` instead of `wagtail.core.blocks`)
  (Oliver Parker).

### Changed

- Dependencies are now declared: Wagtail 2.7 or newer, Python 3.8.1 or newer.
- Packaging moved to Poetry, with linting in GitHub Actions.

## [0.1.5] - 2022-06-22

### Added

- "Anchor" link type, for links to an anchor on the current page (Thomas Recouvreux).
- "Email" link type (`mailto:` links) (Oliver Parker).
- "Phone" link type (`tel:` links) (Hayley Kinnear).

## [0.1.4] - 2021-11-29

### Fixed

- Validation errors on Wagtail 2.15.

## [0.1.3] - 2021-08-25

### Added

- French translations (Thomas Recouvreux).

## [0.1.2] - 2021-05-21

### Added

- `get_link_to()` method, which returns the selected link type for use in templates (rokondo).

## [0.1.1] - 2021-03-31

### Fixed

- Compatibility with Django 3.0+ (the `staticfiles` template tag import was removed).

### Changed

- README includes instructions for adding the app to `INSTALLED_APPS`.

## [0.1] - 2021-01-25

### Added

- `LinkBlock`, which links to a page, document or custom URL, with an option to open in a new
  window. The admin hides the fields for link types that aren't selected.

[Unreleased]: https://github.com/developersociety/wagtail-link-block/compare/2.0...HEAD
[2.0]: https://github.com/developersociety/wagtail-link-block/compare/1.2...2.0
[1.2]: https://github.com/developersociety/wagtail-link-block/compare/1.1.7...1.2
[1.1.7]: https://github.com/developersociety/wagtail-link-block/compare/0.1.6...1.1.7
[0.1.6]: https://github.com/developersociety/wagtail-link-block/compare/0.1.5...0.1.6
[0.1.5]: https://github.com/developersociety/wagtail-link-block/compare/0.1.4...0.1.5
[0.1.4]: https://github.com/developersociety/wagtail-link-block/compare/0.1.3...0.1.4
[0.1.3]: https://github.com/developersociety/wagtail-link-block/compare/0.1.2...0.1.3
[0.1.2]: https://github.com/developersociety/wagtail-link-block/compare/0.1.1...0.1.2
[0.1.1]: https://github.com/developersociety/wagtail-link-block/compare/0.1...0.1.1
[0.1]: https://github.com/developersociety/wagtail-link-block/releases/tag/0.1
