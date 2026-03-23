"""Fingerprint SDK wrapper for the ZKFinger device."""

import time
from ctypes import (
    cdll,
    c_void_p,
    c_int,
    c_ubyte,
    pointer,
    POINTER,
    create_string_buffer,
)
from typing import Optional, Tuple, List
from fingerprint_login.config import (
    SDK_LIBRARY_PATH,
    FINGERPRINT_DEVICE_INDEX,
    FINGERPRINT_TEMPLATE_SIZE,
    FINGERPRINT_IMAGE_WIDTH,
    FINGERPRINT_IMAGE_HEIGHT,
    FINGERPRINT_CAPTURE_TIMEOUT,
)
from fingerprint_login.exceptions import (
    DeviceNotFoundError,
    DeviceInitError,
    DeviceBusyError,
    CaptureTimeoutError,
    TemplateCorruptedError,
)


class FingerprintDevice:
    """Wrapper for ZKFinger fingerprint SDK."""

    def __init__(self, library_path: str = SDK_LIBRARY_PATH):
        """Initialize fingerprint device wrapper.

        Args:
            library_path: Path to libzkfp.so
        """
        self.library_path = library_path
        self.dll = None
        self.initialized = False
        self.device_handle = None
        self.db_handle = None
        self.width = FINGERPRINT_IMAGE_WIDTH
        self.height = FINGERPRINT_IMAGE_HEIGHT

    def init(self) -> None:
        """Initialize the SDK.

        Raises:
            DeviceInitError: If SDK initialization fails
        """
        try:
            self.dll = cdll.LoadLibrary(self.library_path)
        except OSError as e:
            raise DeviceInitError(f"Failed to load SDK library: {e}")

        # Set up argtypes and restype for SDK functions
        self.dll.ZKFPM_Init.argtypes = []
        self.dll.ZKFPM_Init.restype = c_int

        self.dll.ZKFPM_Terminate.argtypes = []
        self.dll.ZKFPM_Terminate.restype = None

        self.dll.ZKFPM_GetDeviceCount.argtypes = []
        self.dll.ZKFPM_GetDeviceCount.restype = c_int

        ret = self.dll.ZKFPM_Init()
        if ret != 0:
            raise DeviceInitError(f"SDK initialization failed with code: {ret}")

        self.initialized = True

    def get_device_count(self) -> int:
        """Get number of connected fingerprint devices.

        Returns:
            Number of devices
        """
        if not self.initialized:
            raise DeviceInitError("SDK not initialized")

        return self.dll.ZKFPM_GetDeviceCount()

    def open_device(self, device_index: int = FINGERPRINT_DEVICE_INDEX) -> None:
        """Open fingerprint device.

        Args:
            device_index: Device index to open

        Raises:
            DeviceNotFoundError: If no device at index
            DeviceInitError: If device open fails
        """
        if not self.initialized:
            raise DeviceInitError("SDK not initialized")

        device_count = self.get_device_count()
        if device_count == 0:
            raise DeviceNotFoundError("No fingerprint device connected")

        if device_index >= device_count:
            raise DeviceNotFoundError(f"Device index {device_index} not found")

        self.dll.ZKFPM_OpenDevice.argtypes = [c_int]
        self.dll.ZKFPM_OpenDevice.restype = c_void_p
        self.device_handle = self.dll.ZKFPM_OpenDevice(device_index)

        if self.device_handle is None:
            raise DeviceInitError("Failed to open fingerprint device")

        # Get device parameters
        self._get_device_parameters()

    def _get_device_parameters(self) -> None:
        """Get device image dimensions."""
        self.dll.ZKFPM_GetParameters.argtypes = [
            c_void_p,
            c_int,
            POINTER(c_int),
            POINTER(c_int),
        ]
        self.dll.ZKFPM_GetParameters.restype = c_int

        width = c_int(0)
        height = c_int(0)
        size = c_int(4)

        ret = self.dll.ZKFPM_GetParameters(
            c_void_p(self.device_handle),
            1,  # Width parameter
            pointer(width),
            pointer(size),
        )
        if ret != 0:
            raise DeviceInitError(f"Failed to get device width parameter: {ret}")

        ret = self.dll.ZKFPM_GetParameters(
            c_void_p(self.device_handle),
            2,  # Height parameter
            pointer(height),
            pointer(size),
        )
        if ret != 0:
            raise DeviceInitError(f"Failed to get device height parameter: {ret}")

        self.width = width.value
        self.height = height.value

    def close_device(self) -> None:
        """Close fingerprint device."""
        if self.device_handle and self.dll:
            self.dll.ZKFPM_CloseDevice.argtypes = [c_void_p]
            self.dll.ZKFPM_CloseDevice.restype = None
            self.dll.ZKFPM_CloseDevice(c_void_p(self.device_handle))
            self.device_handle = None

    def init_database(self) -> None:
        """Initialize fingerprint database for matching."""
        if not self.dll:
            raise DeviceInitError("SDK not initialized")

        self.dll.ZKFPM_DBInit.argtypes = []
        self.dll.ZKFPM_DBInit.restype = c_void_p
        self.db_handle = self.dll.ZKFPM_DBInit()

        if self.db_handle is None:
            raise DeviceInitError("Failed to initialize fingerprint database")

    def close_database(self) -> None:
        """Close fingerprint database."""
        if self.db_handle and self.dll:
            self.dll.ZKFPM_DBFree.argtypes = [c_void_p]
            self.dll.ZKFPM_DBFree.restype = None
            self.dll.ZKFPM_DBFree(c_void_p(self.db_handle))
            self.db_handle = None

    def _capture_template(
        self, timeout: float = FINGERPRINT_CAPTURE_TIMEOUT
    ) -> Tuple[bytes, int]:
        """Capture a fingerprint template from the device.

        Args:
            timeout: Timeout in seconds

        Returns:
            Tuple of (template_bytes, template_size)

        Raises:
            CaptureTimeoutError: If no finger detected within timeout
        """
        if not self.device_handle:
            raise DeviceInitError("Device not opened")

        self.dll.ZKFPM_AcquireFingerprint.argtypes = [
            c_void_p,
            c_void_p,
            c_int,
            c_void_p,
            POINTER(c_int),
        ]
        self.dll.ZKFPM_AcquireFingerprint.restype = c_int

        fptemplate = (c_ubyte * FINGERPRINT_TEMPLATE_SIZE)()
        size = c_int(FINGERPRINT_TEMPLATE_SIZE)
        fpimage = (c_ubyte * self.width * self.height)()

        start_time = time.time()

        while time.time() - start_time < timeout:
            ret = self.dll.ZKFPM_AcquireFingerprint(
                c_void_p(self.device_handle),
                fpimage,
                self.width * self.height,
                fptemplate,
                pointer(size),
            )

            if ret == 0:
                # Success - convert to bytes
                template_bytes = bytes(fptemplate[: size.value])
                return template_bytes, size.value

            time.sleep(0.1)

        raise CaptureTimeoutError("No fingerprint detected within timeout period")

    def _match_templates(self, template1: bytes, template2: bytes) -> bool:
        """Compare two fingerprint templates.

        Args:
            template1: First template
            template2: Second template

        Returns:
            True if templates match
        """
        if not self.db_handle:
            raise DeviceInitError("Database not initialized")

        self.dll.ZKFPM_DBMatch.argtypes = [c_void_p, c_void_p, c_int, c_void_p, c_int]
        self.dll.ZKFPM_DBMatch.restype = c_int

        # Convert bytes to ctypes arrays by creating array and copying data
        t1 = (c_ubyte * len(template1))()
        t2 = (c_ubyte * len(template2))()
        for i, b in enumerate(template1):
            t1[i] = b
        for i, b in enumerate(template2):
            t2[i] = b

        # Match templates
        score = self.dll.ZKFPM_DBMatch(
            c_void_p(self.db_handle), t1, len(template1), t2, len(template2)
        )

        # Score > 0 indicates match
        return score > 0

    def enroll(self, timeout: float = FINGERPRINT_CAPTURE_TIMEOUT) -> bytes:
        """Enroll a new fingerprint (capture 3 samples and merge).

        Args:
            timeout: Timeout per capture in seconds

        Returns:
            Merged fingerprint template

        Raises:
            CaptureTimeoutError: If capture times out
            TemplateCorruptedError: If templates don't match
        """
        if not self.device_handle:
            raise DeviceInitError("Device not opened")

        if not self.db_handle:
            raise DeviceInitError("Database not initialized")

        print("Please place your finger on the scanner...")
        print("Capture 1 of 3")
        template1, size1 = self._capture_template(timeout)
        print("Capture 1 successful")

        print("Remove finger, then place again...")
        print("Capture 2 of 3")
        time.sleep(1)
        template2, size2 = self._capture_template(timeout)
        print("Capture 2 successful")

        # Verify first two match
        if not self._match_templates(template1, template2):
            raise TemplateCorruptedError("Fingerprints do not match, please try again")

        print("Remove finger, then place again...")
        print("Capture 3 of 3")
        time.sleep(1)
        template3, size3 = self._capture_template(timeout)
        print("Capture 3 successful")

        # Verify third matches first
        if not self._match_templates(template1, template3):
            raise TemplateCorruptedError("Fingerprints do not match, please try again")

        # Merge templates
        return self._merge_templates(template1, template2, template3)

    def _merge_templates(
        self, template1: bytes, template2: bytes, template3: bytes
    ) -> bytes:
        """Merge three fingerprint templates into one.

        Args:
            template1: First template
            template2: Second template
            template3: Third template

        Returns:
            Merged fingerprint template

        Raises:
            TemplateCorruptedError: If merge fails
        """
        if not self.db_handle:
            raise DeviceInitError("Database not initialized")

        self.dll.ZKFPM_DBMerge.argtypes = [
            c_void_p,
            c_void_p,
            c_void_p,
            c_void_p,
            c_void_p,
            POINTER(c_int),
        ]
        self.dll.ZKFPM_DBMerge.restype = c_int

        reg_template = (c_ubyte * FINGERPRINT_TEMPLATE_SIZE)()
        cb_reg_template = c_int(FINGERPRINT_TEMPLATE_SIZE)

        # Convert bytes to ctypes arrays by creating array and copying data
        t1 = (c_ubyte * len(template1))()
        t2 = (c_ubyte * len(template2))()
        t3 = (c_ubyte * len(template3))()
        for i, b in enumerate(template1):
            t1[i] = b
        for i, b in enumerate(template2):
            t2[i] = b
        for i, b in enumerate(template3):
            t3[i] = b

        ret = self.dll.ZKFPM_DBMerge(
            c_void_p(self.db_handle), t1, t2, t3, reg_template, pointer(cb_reg_template)
        )

        if ret != 0:
            raise TemplateCorruptedError("Failed to merge fingerprint templates")

        return bytes(reg_template[: cb_reg_template.value])

    def verify(
        self, stored_template: bytes, timeout: float = FINGERPRINT_CAPTURE_TIMEOUT
    ) -> bool:
        """Verify a fingerprint against stored template.

        Args:
            stored_template: Previously enrolled template
            timeout: Capture timeout in seconds

        Returns:
            True if fingerprint matches

        Raises:
            CaptureTimeoutError: If no finger detected
        """
        if not self.device_handle:
            raise DeviceInitError("Device not opened")

        print("Please place your finger on the scanner...")
        captured_template, _ = self._capture_template(timeout)
        print("Fingerprint captured")

        return self._match_templates(stored_template, captured_template)

    def cleanup(self) -> None:
        """Clean up resources."""
        self.close_database()
        self.close_device()

        if self.dll and self.initialized:
            self.dll.ZKFPM_Terminate()
            self.initialized = False
            self.dll = None
