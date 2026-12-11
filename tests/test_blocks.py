import re
from unittest import mock
from unittest.mock import Mock

from django.test import SimpleTestCase, TestCase, override_settings
from django.utils import translation
from wagtail.blocks import (
    CharBlock,
    ChoiceBlock,
    ListBlock,
    StreamBlock,
    StructBlockValidationError,
)
from wagtail.blocks.base import BlockWidget
from wagtail.documents.models import Document
from wagtail.models import Page

from wagtail_link_block.blocks import LinkBlock, LinkBlockAdapter, URLValue


class URLValueGetURLTestCase(SimpleTestCase):
    """Tests for URLValue.get_url() across all link types."""

    def _make_value(self, data):
        """Helper to create a URLValue with the given data."""
        block = LinkBlock()
        return URLValue(block, data)

    def test_page_with_object(self):
        page = Mock()
        page.url = "/about-us/"
        value = self._make_value({"link_to": "page", "page": page})
        self.assertEqual(value.get_url(), "/about-us/")

    def test_page_with_none(self):
        value = self._make_value({"link_to": "page", "page": None})
        self.assertIsNone(value.get_url())

    def test_page_url_resolved_once(self):
        url_property = mock.PropertyMock(return_value="/about-us/")
        page = Mock()
        type(page).url = url_property
        value = self._make_value({"link_to": "page", "page": page})

        value.get_url()
        value.get_url()

        url_property.assert_called_once()

    def test_page_with_anchor(self):
        page = Mock()
        page.url = "/about-us/"
        value = self._make_value({"link_to": "page", "page": page, "page_anchor": "team"})
        self.assertEqual(value.get_url(), "/about-us/#team")

    def test_page_with_anchor_strips_hash(self):
        page = Mock()
        page.url = "/about-us/"
        value = self._make_value({"link_to": "page", "page": page, "page_anchor": "#team"})
        self.assertEqual(value.get_url(), "/about-us/#team")

    def test_page_with_empty_anchor(self):
        page = Mock()
        page.url = "/about-us/"
        value = self._make_value({"link_to": "page", "page": page, "page_anchor": ""})
        self.assertEqual(value.get_url(), "/about-us/")

    def test_page_with_anchor_and_no_page_url(self):
        page = Mock()
        page.url = None
        value = self._make_value({"link_to": "page", "page": page, "page_anchor": "team"})
        self.assertIsNone(value.get_url())

    def test_page_with_none_and_anchor(self):
        value = self._make_value({"link_to": "page", "page": None, "page_anchor": "team"})
        self.assertIsNone(value.get_url())

    def test_page_with_querystring(self):
        page = Mock()
        page.url = "/events/"
        value = self._make_value({"link_to": "page", "page": page, "page_querystring": "tab=past"})
        self.assertEqual(value.get_url(), "/events/?tab=past")

    def test_page_with_querystring_strips_question_mark(self):
        page = Mock()
        page.url = "/events/"
        value = self._make_value(
            {"link_to": "page", "page": page, "page_querystring": "?tab=past"}
        )
        self.assertEqual(value.get_url(), "/events/?tab=past")

    def test_page_with_querystring_and_anchor(self):
        page = Mock()
        page.url = "/events/"
        value = self._make_value(
            {
                "link_to": "page",
                "page": page,
                "page_querystring": "tab=past",
                "page_anchor": "2024",
            }
        )
        self.assertEqual(value.get_url(), "/events/?tab=past#2024")

    def test_page_with_querystring_and_no_page_url(self):
        page = Mock()
        page.url = None
        value = self._make_value({"link_to": "page", "page": page, "page_querystring": "tab=past"})
        self.assertIsNone(value.get_url())

    def test_file_with_object(self):
        doc = Mock()
        doc.url = "/documents/report.pdf"
        value = self._make_value({"link_to": "file", "file": doc})
        self.assertEqual(value.get_url(), "/documents/report.pdf")

    def test_file_with_none(self):
        value = self._make_value({"link_to": "file", "file": None})
        self.assertIsNone(value.get_url())

    def test_custom_url(self):
        value = self._make_value({"link_to": "custom_url", "custom_url": "https://example.com"})
        self.assertEqual(value.get_url(), "https://example.com")

    def test_custom_url_path(self):
        value = self._make_value({"link_to": "custom_url", "custom_url": "/some/path"})
        self.assertEqual(value.get_url(), "/some/path")

    def test_custom_url_empty(self):
        value = self._make_value({"link_to": "custom_url", "custom_url": ""})
        self.assertIsNone(value.get_url())

    def test_anchor(self):
        value = self._make_value({"link_to": "anchor", "anchor": "section-1"})
        self.assertEqual(value.get_url(), "#section-1")

    def test_anchor_strips_hash(self):
        value = self._make_value({"link_to": "anchor", "anchor": "#section-1"})
        self.assertEqual(value.get_url(), "#section-1")

    def test_email(self):
        value = self._make_value({"link_to": "email", "email": "hello@example.com"})
        self.assertEqual(value.get_url(), "mailto:hello@example.com")

    def test_phone(self):
        value = self._make_value({"link_to": "phone", "phone": "+44123456789"})
        self.assertEqual(value.get_url(), "tel:+44123456789")

    def test_no_link_to(self):
        value = self._make_value({"link_to": None})
        self.assertIsNone(value.get_url())

    def test_empty_link_to(self):
        value = self._make_value({"link_to": ""})
        self.assertIsNone(value.get_url())

    def test_missing_link_to_key(self):
        value = self._make_value({})
        self.assertIsNone(value.get_url())

    def test_get_url_dispatches_to_helper(self):
        """get_url() calls the per-type helper method."""
        value = self._make_value({"link_to": "page", "page": Mock(url="/test/")})
        with mock.patch.object(URLValue, "get_page_url", return_value="/mocked/") as m:
            result = value.get_url()
        m.assert_called_once()
        self.assertEqual(result, "/mocked/")

    def test_get_url_unknown_type_returns_none(self):
        """get_url() returns None for an unrecognized link_to value."""
        value = self._make_value({"link_to": "unknown_type"})
        self.assertIsNone(value.get_url())


class URLValueGetLinkToTestCase(SimpleTestCase):
    """Tests for URLValue.get_link_to()."""

    def _make_value(self, data):
        block = LinkBlock()
        return URLValue(block, data)

    def test_returns_link_to_value(self):
        value = self._make_value({"link_to": "page"})
        self.assertEqual(value.get_link_to(), "page")

    def test_returns_none_when_missing(self):
        value = self._make_value({})
        self.assertIsNone(value.get_link_to())


class LinkBlockCleanTestCase(TestCase):
    """Tests for LinkBlock.clean() validation and field clearing."""

    def _make_block_value(self, link_to="", **kwargs):
        """Helper to build the raw value dict that clean() expects."""
        defaults = {
            "link_to": link_to,
            "page": None,
            "page_querystring": "",
            "page_anchor": "",
            "file": None,
            "custom_url": "",
            "anchor": "",
            "email": "",
            "phone": "",
            "new_window": False,
        }
        defaults.update(kwargs)
        return defaults

    def test_clean_custom_url_valid(self):
        block = LinkBlock()
        value = self._make_block_value(link_to="custom_url", custom_url="https://example.com")
        result = block.clean(value)
        self.assertEqual(result["custom_url"], "https://example.com")
        self.assertEqual(result["link_to"], "custom_url")
        # Other link fields should be cleared
        self.assertIsNone(result["page"])
        self.assertIsNone(result["file"])
        self.assertEqual(result["anchor"], "")
        self.assertEqual(result["email"], "")
        self.assertEqual(result["phone"], "")

    def test_clean_custom_url_missing_raises(self):
        block = LinkBlock()

        value_empty_string = self._make_block_value(link_to="custom_url", custom_url="")
        with self.assertRaises(StructBlockValidationError) as ctx:
            block.clean(value_empty_string)
        self.assertIn("custom_url", ctx.exception.block_errors)

        value_none = self._make_block_value(link_to="custom_url", custom_url=None)
        with self.assertRaises(StructBlockValidationError) as ctx:
            block.clean(value_none)
        self.assertIn("custom_url", ctx.exception.block_errors)

    def test_clean_email_valid(self):
        block = LinkBlock()
        value = self._make_block_value(link_to="email", email="hello@example.com")
        result = block.clean(value)
        self.assertEqual(result["email"], "hello@example.com")
        # Other link fields should be cleared
        self.assertIsNone(result["page"])
        self.assertIsNone(result["file"])
        self.assertEqual(result["custom_url"], "")
        self.assertEqual(result["anchor"], "")
        self.assertEqual(result["phone"], "")

    def test_clean_email_missing_raises(self):
        block = LinkBlock()
        value = self._make_block_value(link_to="email", email="")
        with self.assertRaises(StructBlockValidationError) as ctx:
            block.clean(value)
        self.assertIn("email", ctx.exception.block_errors)

    def test_clean_anchor_valid(self):
        block = LinkBlock()
        value = self._make_block_value(link_to="anchor", anchor="my-section")
        result = block.clean(value)
        self.assertEqual(result["anchor"], "my-section")
        self.assertIsNone(result["page"])
        self.assertIsNone(result["file"])
        self.assertEqual(result["custom_url"], "")
        self.assertEqual(result["email"], "")
        self.assertEqual(result["phone"], "")

    def test_clean_anchor_missing_raises(self):
        block = LinkBlock()
        value = self._make_block_value(link_to="anchor", anchor="")
        with self.assertRaises(StructBlockValidationError) as ctx:
            block.clean(value)
        self.assertIn("anchor", ctx.exception.block_errors)

    def test_clean_anchor_strips_hash(self):
        block = LinkBlock()
        value = self._make_block_value(link_to="anchor", anchor="#my-section")
        result = block.clean(value)
        self.assertEqual(result["anchor"], "my-section")

    def test_clean_anchor_strips_repeated_hashes(self):
        """`clean()` strips every leading `#`, not just the first one."""
        block = LinkBlock()
        value = self._make_block_value(link_to="anchor", anchor="##my-section")
        result = block.clean(value)
        self.assertEqual(result["anchor"], "my-section")

    def test_clean_anchor_bare_hash_raises(self):
        block = LinkBlock()
        value = self._make_block_value(link_to="anchor", anchor="#")
        with self.assertRaises(StructBlockValidationError) as ctx:
            block.clean(value)
        self.assertIn("anchor", ctx.exception.block_errors)

    def test_clean_phone_valid(self):
        block = LinkBlock()
        value = self._make_block_value(link_to="phone", phone="+44123456789")
        result = block.clean(value)
        self.assertEqual(result["phone"], "+44123456789")
        self.assertIsNone(result["page"])
        self.assertIsNone(result["file"])
        self.assertEqual(result["custom_url"], "")
        self.assertEqual(result["anchor"], "")
        self.assertEqual(result["email"], "")

    def test_clean_phone_missing_raises(self):
        block = LinkBlock()
        value = self._make_block_value(link_to="phone", phone="")
        with self.assertRaises(StructBlockValidationError) as ctx:
            block.clean(value)
        self.assertIn("phone", ctx.exception.block_errors)

    def test_clean_page_valid(self):
        block = LinkBlock()
        page = Page.objects.first()
        value = self._make_block_value(link_to="page", page=page.pk)
        result = block.clean(value)
        self.assertEqual(result["page"], page)
        self.assertIsNone(result["file"])
        self.assertEqual(result["custom_url"], "")
        self.assertEqual(result["anchor"], "")
        self.assertEqual(result["email"], "")
        self.assertEqual(result["phone"], "")

    def test_clean_page_with_anchor_valid(self):
        block = LinkBlock()
        page = Page.objects.first()
        value = self._make_block_value(link_to="page", page=page.pk, page_anchor="team")
        result = block.clean(value)
        self.assertEqual(result["page"], page)
        self.assertEqual(result["page_anchor"], "team")
        self.assertEqual(result["anchor"], "")

    def test_clean_page_anchor_strips_hash(self):
        block = LinkBlock()
        page = Page.objects.first()
        value = self._make_block_value(link_to="page", page=page.pk, page_anchor="#team")
        result = block.clean(value)
        self.assertEqual(result["page_anchor"], "team")

    def test_clean_page_anchor_strips_repeated_hashes(self):
        block = LinkBlock()
        page = Page.objects.first()
        value = self._make_block_value(link_to="page", page=page.pk, page_anchor="##team")
        result = block.clean(value)
        self.assertEqual(result["page_anchor"], "team")

    def test_clean_page_anchor_missing_page_raises(self):
        block = LinkBlock()
        value = self._make_block_value(link_to="page", page=None, page_anchor="team")
        with self.assertRaises(StructBlockValidationError) as ctx:
            block.clean(value)
        self.assertIn("page", ctx.exception.block_errors)

    def test_clean_page_anchor_cleared_for_other_types(self):
        block = LinkBlock()
        value = self._make_block_value(link_to="anchor", anchor="top", page_anchor="stale")
        result = block.clean(value)
        self.assertEqual(result["anchor"], "top")
        self.assertEqual(result["page_anchor"], "")

    def test_clean_new_window_cleared_for_email_and_phone(self):
        block = LinkBlock()
        for link_to, field, link_value in [
            ("email", "email", "a@example.com"),
            ("phone", "phone", "+44"),
        ]:
            with self.subTest(link_to=link_to):
                value = self._make_block_value(
                    link_to=link_to, new_window=True, **{field: link_value}
                )
                result = block.clean(value)
                self.assertFalse(result["new_window"])

    def test_clean_new_window_kept_for_toggle_types(self):
        block = LinkBlock()
        doc = Document.objects.create(title="Test Document")
        page = Page.objects.first()
        link_values = {
            "page": page.pk,
            "file": doc.pk,
            "custom_url": "https://example.com",
            "anchor": "top",
        }
        for link_to, link_value in link_values.items():
            with self.subTest(link_to=link_to):
                value = self._make_block_value(
                    link_to=link_to, new_window=True, **{link_to: link_value}
                )
                result = block.clean(value)
                self.assertTrue(result["new_window"])

    def test_clean_new_window_cleared_for_subclass_link_type(self):
        class RelativeURLLinkBlock(LinkBlock):
            link_to = ChoiceBlock(choices=[("relative_url", "Relative URL")], required=False)
            relative_url = CharBlock(required=False)

        block = RelativeURLLinkBlock()
        value = self._make_block_value(
            link_to="relative_url", relative_url="/about/", new_window=True
        )

        result = block.clean(value)

        self.assertFalse(result["new_window"])

    def test_clean_page_with_querystring_valid(self):
        block = LinkBlock()
        page = Page.objects.first()
        value = self._make_block_value(link_to="page", page=page.pk, page_querystring="tab=past")
        result = block.clean(value)
        self.assertEqual(result["page"], page)
        self.assertEqual(result["page_querystring"], "tab=past")

    def test_clean_page_querystring_strips_question_mark(self):
        block = LinkBlock()
        page = Page.objects.first()
        value = self._make_block_value(link_to="page", page=page.pk, page_querystring="?tab=past")
        result = block.clean(value)
        self.assertEqual(result["page_querystring"], "tab=past")

    def test_clean_page_querystring_cleared_for_other_types(self):
        block = LinkBlock()
        value = self._make_block_value(link_to="anchor", anchor="top", page_querystring="stale")
        result = block.clean(value)
        self.assertEqual(result["page_querystring"], "")

    def test_clean_page_missing_raises(self):
        block = LinkBlock()
        value = self._make_block_value(link_to="page", page=None)
        with self.assertRaises(StructBlockValidationError) as ctx:
            block.clean(value)
        self.assertIn("page", ctx.exception.block_errors)

    def test_clean_file_valid(self):
        block = LinkBlock()
        doc = Document.objects.create(title="Test Document")
        value = self._make_block_value(link_to="file", file=doc.pk)
        result = block.clean(value)
        self.assertEqual(result["file"], doc)
        self.assertIsNone(result["page"])
        self.assertEqual(result["custom_url"], "")
        self.assertEqual(result["anchor"], "")
        self.assertEqual(result["email"], "")
        self.assertEqual(result["phone"], "")

    def test_clean_file_missing_raises(self):
        block = LinkBlock()
        value = self._make_block_value(link_to="file", file=None)
        with self.assertRaises(StructBlockValidationError) as ctx:
            block.clean(value)
        self.assertIn("file", ctx.exception.block_errors)

    def test_clean_invalid_link_to_raises(self):
        """A link type outside the choices is a validation error, not a silent no-link."""
        block = LinkBlock()
        value = self._make_block_value(link_to="bogus")
        with self.assertRaises(StructBlockValidationError) as ctx:
            block.clean(value)
        self.assertIn("link_to", ctx.exception.block_errors)
        messages = [str(error) for error in ctx.exception.block_errors["link_to"]]
        self.assertTrue(any("bogus" in message for message in messages), messages)

    def test_clean_empty_link_to_passes(self):
        block = LinkBlock()
        value = self._make_block_value(link_to="")
        result = block.clean(value)
        # All link fields should be reset to defaults
        self.assertIsNone(result["page"])
        self.assertIsNone(result["file"])
        self.assertEqual(result["custom_url"], "")
        self.assertEqual(result["anchor"], "")
        self.assertEqual(result["email"], "")
        self.assertEqual(result["phone"], "")

    def test_clean_clears_unselected_fields(self):
        """When selecting one link type, other fields with stale data get cleared."""
        block = LinkBlock()
        value = self._make_block_value(
            link_to="anchor",
            anchor="top",
            custom_url="https://stale.com",
            email="stale@example.com",
            phone="+000",
        )
        result = block.clean(value)
        self.assertEqual(result["anchor"], "top")
        self.assertEqual(result["custom_url"], "")
        self.assertEqual(result["email"], "")
        self.assertEqual(result["phone"], "")
        self.assertIsNone(result["page"])
        self.assertIsNone(result["file"])

    def test_clean_error_message_format(self):
        block = LinkBlock()
        value = self._make_block_value(link_to="custom_url", custom_url="")
        with self.assertRaises(StructBlockValidationError) as ctx:
            block.clean(value)
        error_list = ctx.exception.block_errors["custom_url"]
        self.assertEqual([str(e) for e in error_list], ["This field is required."])

    def test_clean_error_message_is_translated(self):
        block = LinkBlock()
        value = self._make_block_value(link_to="custom_url", custom_url="")
        with translation.override("fr"):
            with self.assertRaises(StructBlockValidationError) as ctx:
                block.clean(value)
            error_list = ctx.exception.block_errors["custom_url"]
        self.assertEqual([str(e) for e in error_list], ["Champ requis."])

    def test_clean_error_message_is_neutral_for_every_link_type(self):
        """A type whose label is "#" or missing must not change the message."""
        block = LinkBlock()
        for link_to in ("anchor", "email", "page", "file", "phone"):
            value = self._make_block_value(link_to=link_to)
            with self.assertRaises(StructBlockValidationError) as ctx:
                block.clean(value)
            error_list = ctx.exception.block_errors[link_to]
            self.assertEqual([str(e) for e in error_list], ["This field is required."])

    def test_get_url_field_default_values_contains_all_types(self):
        block = LinkBlock()
        defaults = block.get_url_field_default_values()
        self.assertEqual(
            set(defaults.keys()),
            {"page", "file", "custom_url", "anchor", "email", "phone"},
        )

    def test_clean_link_type_returns_empty_dict_for_valid_value(self):
        block = LinkBlock()
        result = block.clean_link_type("custom_url", {"custom_url": "https://example.com"})
        self.assertEqual(result, {})

    def test_clean_link_type_returns_error_for_empty_value(self):
        block = LinkBlock()
        result = block.clean_link_type("custom_url", {"custom_url": ""})
        self.assertIn("custom_url", result)

    def test_clean_link_type_dispatches_to_per_type_method(self):
        """clean_link_type() calls clean_<url_type>() when defined."""
        block = LinkBlock()
        with mock.patch.object(LinkBlock, "clean_page", create=True, return_value={}) as m:
            block.clean_link_type("page", {"page": Mock()})
        m.assert_called_once()


class LinkBlockInitTestCase(SimpleTestCase):
    """Tests for LinkBlock.__init__() required propagation."""

    def test_default_not_required(self):
        block = LinkBlock()
        self.assertFalse(block.child_blocks["link_to"].field.required)

    def test_required_true_propagates(self):
        block = LinkBlock(required=True)
        self.assertTrue(block.child_blocks["link_to"].field.required)

    def test_required_does_not_leak_between_instances(self):
        block_required = LinkBlock(required=True)
        block_optional = LinkBlock(required=False)
        self.assertTrue(block_required.child_blocks["link_to"].field.required)
        self.assertFalse(block_optional.child_blocks["link_to"].field.required)


class LinkBlockLabelTestCase(SimpleTestCase):
    """Tests for the LinkBlock label shown in the admin."""

    def test_stream_block_menu_label_from_name(self):
        block = StreamBlock([("link", LinkBlock())])

        self.assertEqual(block.child_blocks["link"].label, "Link")

    def test_list_block_child_has_no_label(self):
        block = ListBlock(LinkBlock())

        self.assertEqual(block.child_block.label, "")


class LinkBlockRenderTestCase(SimpleTestCase):
    """Tests for the default LinkBlock template."""

    def test_render_custom_url(self):
        block = LinkBlock()
        value = block.to_python({"link_to": "custom_url", "custom_url": "https://example.com"})

        html = block.render(value)

        self.assertHTMLEqual(html, '<a href="https://example.com">https://example.com</a>')

    def test_render_new_window(self):
        block = LinkBlock()
        value = block.to_python(
            {"link_to": "custom_url", "custom_url": "https://example.com", "new_window": True}
        )

        html = block.render(value)

        self.assertIn('target="_blank" rel="noopener noreferrer"', html)

    def test_render_empty_link_outputs_nothing(self):
        block = LinkBlock()
        value = block.to_python({"link_to": ""})

        html = block.render(value)

        self.assertEqual(html.strip(), "")


class LinkBlockFormTemplateTestCase(SimpleTestCase):
    """Tests for the LinkBlock admin form template."""

    def test_subclass_child_not_treated_as_link_field(self):
        class AgeLinkBlock(LinkBlock):
            age = CharBlock(required=False)

        html = AgeLinkBlock().render_form_template()

        self.assertIn("page_link_field", html)
        self.assertNotIn(" age_link_field", html)

    def test_required_mark_only_on_link_type_and_required_fields(self):
        class AgeLinkBlock(LinkBlock):
            age = CharBlock(required=False)
            name = CharBlock()

        html = AgeLinkBlock().render_form_template()

        marked_fields = re.findall(
            r'for="__PREFIX__-(\w+)">[^<]*<span class="w-required-mark">', html
        )
        self.assertEqual(
            marked_fields, ["page", "file", "custom_url", "anchor", "email", "phone", "name"]
        )

    def test_every_link_field_gets_the_hidden_classes(self):
        """
        The admin JS shows fields by these classes, so a field the template
        forgets stays hidden even when its link type is selected.
        """
        block = LinkBlock()
        html = block.render_form_template()
        # Every child except the link-type chooser itself is shown and hidden by
        # these classes, so take the names from the block's own definition
        # rather than from get_form_context(), which is the code under test.
        expected = [name for name in block.child_blocks if name != "link_to"]

        # The rendered class list also carries `field`/`required`, so match the
        # two tokens this test is about rather than the whole attribute.
        classes = " ".join(html.split())
        for name in expected:
            self.assertIn(f"{name}_link_field link-block__hidden", classes)
        self.assertNotIn("link_to_link_field", html)

    def test_help_text_uses_wagtail_markup(self):
        html = LinkBlock(help_text="Pick a link").render_form_template()

        self.assertInHTML('<div class="c-sf-help"><div class="help">Pick a link</div></div>', html)


class LinkBlockAdapterTestCase(SimpleTestCase):
    def test_media_includes_link_block_assets(self):
        media = str(LinkBlockAdapter().media)

        self.assertIn("wagtailadmin/js/telepath/blocks.js", media)
        self.assertIn("link_block/link_block.js", media)
        self.assertIn("link_block/link_block.css", media)

    @override_settings(ROOT_URLCONF="wagtail.admin.urls")
    def test_streamfield_loads_link_block_js_after_wagtail_blocks_js(self):
        stream_block = StreamBlock([("links", ListBlock(LinkBlock()))])

        scripts = " ".join(str(script) for script in BlockWidget(stream_block).media._js)

        self.assertGreater(scripts.index("link_block/link_block.js"), scripts.index("blocks.js"))
