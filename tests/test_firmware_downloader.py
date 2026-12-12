"""Unit tests for firmware_downloader."""

import unittest
from unittest.mock import patch

from bs4 import BeautifulSoup

from brother_printer_fwupd.firmware_downloader import get_download_url
from brother_printer_fwupd.models import FWInfo, SNMPPrinterInfo


class TestFirmwareDownloader(unittest.TestCase):
    @patch("brother_printer_fwupd.firmware_downloader.requests.post")
    def test_hl_l3270cdw_request(self, post):
        """Use the EWS request only for the HL-L3270CDW."""
        post.return_value.text = "<RESPONSEINFO><VERSIONCHECK>1</VERSIONCHECK></RESPONSEINFO>"
        printer = SNMPPrinterInfo(model="HL-L3270CDW", spec="0003")
        printer.fw_versions = [FWInfo("MAIN", "1.35"), FWInfo("SUB5", "1.00")]

        get_download_url(printer, "LINUX", "MAIN")
        get_download_url(printer, "LINUX", "SUB5")
        post.assert_called_once()
        request = BeautifulSoup(post.call_args.kwargs["data"], "xml")
        self.assertEqual(request.NAME.text, "HL-L3270CDW series")
        self.assertEqual(request.FIRMCATEGORY.text, "MAIN")
        self.assertEqual(request.DRIVER.text, "EWS")
        self.assertEqual(request.INSPECTMODE.text, "0")

        get_download_url(SNMPPrinterInfo(model="MFC-9332CDW", spec="0403"), "LINUX")
        request = BeautifulSoup(post.call_args.kwargs["data"], "xml")
        self.assertEqual(request.DRIVER.text, "")
        self.assertEqual(request.INSPECTMODE.text, "1")
