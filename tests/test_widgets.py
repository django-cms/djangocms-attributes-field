from django.test import override_settings
from django.test.testcases import TestCase
from django.utils.datastructures import MultiValueDict

from djangocms_attributes_field.widgets import AttributesWidget


class AttributesWidgetsTestCase(TestCase):

    def test_widget(self):
        widget = AttributesWidget()
        row = widget._render_row("test", "test", "test", "test", "test")
        # _render_row
        self.assertIn("attributes_key[test]", row)
        self.assertIn("attributes_value[test]", row)
        # render
        widget.render("name", None)
        widget.render("name", None, attrs="test")
        widget.render("name", {"test": "test"})
        # value_from_datadict
        widget.value_from_datadict("", "", None)
        widget.value_omitted_from_data(None, None, None)

    def test_value_to_datadict_is_the_inverse_of_value_from_datadict(self):
        widget = AttributesWidget()
        attributes = {"data-tracking": "google", "class": "some new classes"}

        encoded = widget.value_to_datadict("attributes", attributes)

        self.assertEqual(encoded, {
            "attributes_key[attributes]": ["data-tracking", "class"],
            "attributes_value[attributes]": ["google", "some new classes"],
        })
        self.assertEqual(
            widget.value_from_datadict(MultiValueDict(encoded), {}, "attributes"),
            attributes,
        )

    def test_value_to_datadict_without_attributes(self):
        widget = AttributesWidget()
        for empty in (None, "", {}):
            with self.subTest(value=empty):
                encoded = widget.value_to_datadict("attributes", empty)
                self.assertEqual(
                    widget.value_from_datadict(MultiValueDict(encoded), {}, "attributes"),
                    {},
                )

    def test_value_to_datadict_encodes_nothing_for_a_value_it_cannot_read(self):
        widget = AttributesWidget()
        self.assertEqual(widget.value_to_datadict("attributes", ["class"]), {})

    def test_media_property(self):
        from djangocms_attributes_field.widgets import _inline_code

        widget = AttributesWidget()
        media = widget.media
        self.assertIn('djangocms_attributes_field/widget.css', media._css['all'])
        self.assertIn('djangocms_attributes_field/widget.js', media._js)
        # Test inline code
        self.assertEqual(_inline_code, "")

    @override_settings(
        INSTALLED_APPS=[]
    )
    def test_media_property_with_inline_code(self):
        from djangocms_attributes_field import widgets

        # Set inline code to a non-empty value
        widgets._inline_code = None  # Reset cache

        widget = AttributesWidget()
        media = widget.media
        self.assertEqual(media._css, {})
        self.assertEqual(media._js, [])
        # Reset inline code for other tests
        self.assertIn("<script>", widgets._inline_code)
        self.assertIn("<style>", widgets._inline_code)
