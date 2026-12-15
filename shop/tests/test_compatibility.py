"""Regression coverage for older ERPNext metadata and upgraded Builder components."""

from unittest.mock import patch

import frappe
from frappe.tests import IntegrationTestCase, UnitTestCase

from shop.template_components import rewrite_references


class TestComponentReferences(UnitTestCase):
	def test_rewrites_component_links_without_changing_text_or_block_ids(self):
		original = [
			{
				"extendedFromComponent": "nav",
				"innerHTML": "nav",
				"blockId": "nav",
				"children": [{"isChildOfComponent": "nav", "referenceBlockId": "child"}],
			}
		]
		result = rewrite_references(original, {"nav": "nav-v2"})
		self.assertEqual(result[0]["extendedFromComponent"], "nav-v2")
		self.assertEqual(result[0]["children"][0]["isChildOfComponent"], "nav-v2")
		self.assertEqual(result[0]["innerHTML"], "nav")
		self.assertEqual(result[0]["blockId"], "nav")
		self.assertEqual(original[0]["extendedFromComponent"], "nav")


class TestShopCompatibility(IntegrationTestCase):
	def test_location_falls_back_without_stock_settings_default_warehouse(self):
		from shop.api.onboarding import add_first_location

		settings = frappe.get_doc("Shop Settings")
		settings.set("fulfillment_locations", [])
		get_meta = frappe.get_meta

		def metadata(doctype, *args, **kwargs):
			if doctype == "Stock Settings":
				return frappe._dict(has_field=lambda name: False)
			return get_meta(doctype, *args, **kwargs)

		with patch("frappe.get_meta", side_effect=metadata):
			add_first_location(settings)
		self.assertTrue(settings.fulfillment_locations)
		warehouse = frappe.get_doc("Warehouse", settings.fulfillment_locations[0].warehouse)
		self.assertEqual(warehouse.company, settings.company)
		self.assertFalse(warehouse.disabled)

	def test_absent_flow_reports_unavailable_without_importing_tools(self):
		from shop.agent.setup import get_agent_status

		with patch("frappe.get_installed_apps", return_value=["frappe", "erpnext", "shop"]):
			self.assertEqual(get_agent_status(), {"ready": False, "reason": "not_installed"})

	def test_template_upgrade_preserves_old_component_and_is_idempotent(self):
		from shop.template_components import sync_template_components
		from shop.themes import page_blocks, stale_components, template_pages

		name = "shop-navbar"
		before = frappe.db.get_value("Builder Component", name, "block")
		block = frappe.parse_json(before)
		block["children"].append(
			{"blockId": "merchant-added-part", "element": "span", "innerHTML": "Keep me"}
		)
		customized = frappe.as_json(block)
		frappe.db.set_value("Builder Component", name, "block", customized)
		self.addCleanup(frappe.db.set_value, "Builder Component", name, "block", before)
		sync_template_components()
		self.assertEqual(frappe.db.get_value("Builder Component", name, "block"), customized)
		for page in template_pages("frappe"):
			self.assertFalse(stale_components(page_blocks(page)), page)
		count = frappe.db.count("Builder Component")
		sync_template_components()
		self.assertEqual(frappe.db.count("Builder Component"), count)


class TestWebshopPaymentDelegation(UnitTestCase):
	def test_webshop_callback_uses_its_original_controller(self):
		from shop.overrides.payment_request import ShopPaymentRequest

		doc = ShopPaymentRequest({"doctype": "Payment Request"})
		with (
			patch.object(doc, "for_store_order", return_value=False),
			patch.object(doc, "for_webshop_order", return_value=True),
			patch("frappe.get_attr") as get_controller,
		):
			get_controller.return_value.on_payment_authorized.return_value = "/orders"
			self.assertEqual(doc.on_payment_authorized("Completed"), "/orders")
			get_controller.return_value.on_payment_authorized.assert_called_once_with(doc, "Completed")

	def test_gateway_selection_is_not_shadowed_by_a_class_override(self):
		from shop.overrides.payment_request import ShopPaymentRequest

		# Current ERPNext selects the gateway with a module-level function.
		self.assertNotIn("get_gateway_details", ShopPaymentRequest.__dict__)

	def test_shop_order_does_not_delegate_to_webshop(self):
		from shop.overrides.payment_request import ShopPaymentRequest

		doc = ShopPaymentRequest({"doctype": "Payment Request"})
		with (
			patch.object(doc, "for_store_order", return_value=True),
			patch("frappe.get_attr") as get_controller,
		):
			self.assertIsNone(doc.on_payment_authorized("Failed"))
			get_controller.assert_not_called()
