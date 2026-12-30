"""Check the integration identity without connecting to Baidu."""

import json
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import IsolatedAsyncioTestCase

from homeassistant.core import HomeAssistant
from homeassistant.helpers import config_entry_oauth2_flow as oauth

from custom_components import xiaodu_mcp
from custom_components.xiaodu_mcp.config_flow import OAuth2FlowHandler
from custom_components.xiaodu_mcp.const import DOMAIN


class DomainTest(IsolatedAsyncioTestCase):
    async def test_package_manifest_flow_and_oauth_agree(self):
        package = Path(xiaodu_mcp.__file__).parent
        manifest = json.loads((package / "manifest.json").read_text(encoding="utf-8"))
        self.assertEqual(DOMAIN, "xiaodu_mcp")
        self.assertEqual(package.name, DOMAIN)
        self.assertEqual(manifest["domain"], DOMAIN)
        self.assertEqual(OAuth2FlowHandler.DOMAIN, DOMAIN)
        with TemporaryDirectory() as config_dir:
            hass = HomeAssistant(config_dir)
            self.assertTrue(await xiaodu_mcp.async_setup(hass, {}))
            implementations = await oauth.async_get_implementations(hass, DOMAIN)
            self.assertIn(DOMAIN, implementations)
            self.assertNotIn("xiaodu", implementations)
