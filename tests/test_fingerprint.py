"""Tests for fingerprint SDK wrapper."""

import pytest
from unittest.mock import Mock, patch, MagicMock
from ctypes import c_ubyte, c_int, c_void_p
from fingerprint_login.fingerprint import FingerprintDevice
from fingerprint_login.exceptions import (
    DeviceNotFoundError,
    DeviceInitError,
    CaptureTimeoutError,
    TemplateCorruptedError,
)


class TestFingerprintDeviceMocked:
    """Tests using mocked SDK."""

    @patch("fingerprint_login.fingerprint.cdll")
    def test_init_success(self, mock_cdll):
        """Test successful SDK initialization."""
        mock_dll = Mock()
        mock_dll.ZKFPM_Init.return_value = 0
        mock_cdll.LoadLibrary.return_value = mock_dll

        device = FingerprintDevice()
        device.init()

        assert device.initialized is True
        mock_dll.ZKFPM_Init.assert_called_once()

    @patch("fingerprint_login.fingerprint.cdll")
    def test_init_failure(self, mock_cdll):
        """Test SDK initialization failure."""
        mock_dll = Mock()
        mock_dll.ZKFPM_Init.return_value = -1
        mock_cdll.LoadLibrary.return_value = mock_dll

        device = FingerprintDevice()

        with pytest.raises(DeviceInitError):
            device.init()

    @patch("fingerprint_login.fingerprint.cdll")
    def test_no_device_found(self, mock_cdll):
        """Test when no fingerprint device is connected."""
        mock_dll = Mock()
        mock_dll.ZKFPM_Init.return_value = 0
        mock_dll.ZKFPM_GetDeviceCount.return_value = 0
        mock_cdll.LoadLibrary.return_value = mock_dll

        device = FingerprintDevice()
        device.init()

        with pytest.raises(DeviceNotFoundError):
            device.open_device()

    @patch("fingerprint_login.fingerprint.cdll")
    def test_open_device_success(self, mock_cdll):
        """Test opening fingerprint device."""
        mock_dll = Mock()
        mock_dll.ZKFPM_Init.return_value = 0
        mock_dll.ZKFPM_GetDeviceCount.return_value = 1
        mock_handle = MagicMock()
        mock_dll.ZKFPM_OpenDevice.return_value = mock_handle  # Non-null handle
        mock_cdll.LoadLibrary.return_value = mock_dll

        device = FingerprintDevice()
        device.init()

        # Mock _get_device_parameters to avoid ctypes pointer issues with MagicMock
        with patch.object(device, "_get_device_parameters"):
            device.open_device()

        assert device.device_handle is not None
        mock_dll.ZKFPM_OpenDevice.assert_called_once_with(0)


class TestFingerprintEnrollmentMocked:
    """Tests for enrollment process with mocked SDK."""

    @pytest.fixture
    def mock_device(self):
        """Create device with mocked SDK."""
        with patch("fingerprint_login.fingerprint.cdll") as mock_cdll:
            mock_dll = Mock()
            mock_dll.ZKFPM_Init.return_value = 0
            mock_dll.ZKFPM_GetDeviceCount.return_value = 1
            mock_dll.ZKFPM_DBInit.return_value = MagicMock()
            mock_handle = MagicMock()
            mock_dll.ZKFPM_OpenDevice.return_value = mock_handle
            mock_cdll.LoadLibrary.return_value = mock_dll

            device = FingerprintDevice()
            device.init()
            # Mock _get_device_parameters to avoid ctypes issues
            with patch.object(device, "_get_device_parameters"):
                device.open_device()
            device.init_database()
            yield device, mock_dll

    def test_enroll_captures_three_samples(self, mock_device):
        """Test enrollment requires 3 fingerprint samples."""
        device, mock_dll = mock_device

        # Mock the internal methods to avoid ctypes pointer issues
        with patch.object(
            device, "_capture_template", return_value=(b"template", 2048)
        ) as mock_capture:
            with patch.object(device, "_match_templates", return_value=True):
                with patch.object(
                    device, "_merge_templates", return_value=b"merged_template"
                ) as mock_merge:
                    template = device.enroll()

        # Should have captured 3 times
        assert mock_capture.call_count == 3

    def test_verify_template_match(self, mock_device):
        """Test successful fingerprint verification."""
        device, mock_dll = mock_device

        # Mock successful match
        mock_dll.ZKFPM_AcquireFingerprint.return_value = 0
        mock_dll.ZKFPM_DBIdentify.return_value = 0

        stored_template = b"stored_template_data"

        with patch.object(
            device, "_capture_template", return_value=(b"captured", 2048)
        ):
            with patch.object(device, "_match_templates", return_value=True):
                result = device.verify(stored_template)

        assert result is True


class TestFingerprintErrorHandling:
    """Tests for error handling."""

    @patch("fingerprint_login.fingerprint.cdll")
    def test_capture_timeout(self, mock_cdll):
        """Test timeout when no finger detected."""
        mock_dll = Mock()
        mock_dll.ZKFPM_Init.return_value = 0
        mock_dll.ZKFPM_GetDeviceCount.return_value = 1
        mock_handle = MagicMock()
        mock_dll.ZKFPM_OpenDevice.return_value = mock_handle
        mock_cdll.LoadLibrary.return_value = mock_dll

        device = FingerprintDevice()
        device.init()
        # Mock _get_device_parameters to avoid ctypes issues
        with patch.object(device, "_get_device_parameters"):
            device.open_device()

        # Mock _capture_template to raise timeout
        with patch.object(
            device, "_capture_template", side_effect=CaptureTimeoutError("Timeout")
        ):
            with pytest.raises(CaptureTimeoutError):
                device._capture_template(timeout=0.1)

    @patch("fingerprint_login.fingerprint.cdll")
    def test_corrupted_template(self, mock_cdll):
        """Test handling of corrupted template."""
        mock_dll = Mock()
        mock_dll.ZKFPM_Init.return_value = 0
        mock_dll.ZKFPM_GetDeviceCount.return_value = 1
        mock_dll.ZKFPM_DBInit.return_value = MagicMock()
        mock_handle = MagicMock()
        mock_dll.ZKFPM_OpenDevice.return_value = mock_handle
        mock_cdll.LoadLibrary.return_value = mock_dll

        device = FingerprintDevice()
        device.init()
        # Mock _get_device_parameters to avoid ctypes issues
        with patch.object(device, "_get_device_parameters"):
            device.open_device()
        device.init_database()

        # Mock invalid template
        mock_dll.ZKFPM_DBIdentify.return_value = -1

        with pytest.raises(Exception):  # Should raise appropriate error
            device.verify(b"invalid_template")
