import os
import tempfile
import unittest

from sentinel_track.store import (
    check_imei_public,
    get_device_by_code,
    record_checkin,
    register_device,
    set_device_status,
)

class SentinelTrackTests(unittest.TestCase):
    def test_register_checkin_and_stolen_imei_flow(self) -> None:
        fd, db_path = tempfile.mkstemp(suffix=".sqlite3")
        os.close(fd)
        try:
            reg = register_device(db_path, "Chinedu", "Samsung A15", "356938035643809", "08113449550")
            self.assertEqual(len(reg["recovery_code"]), 6)

            ping = record_checkin(db_path, reg["device_token"], 4.8156, 7.0498, 84, "MTN NG 4G")
            self.assertTrue(ping["ok"])

            self.assertTrue(set_device_status(db_path, reg["recovery_code"], "STOLEN"))

            tracked = get_device_by_code(db_path, reg["recovery_code"])
            self.assertIsNotNone(tracked)
            self.assertEqual(tracked["status"], "STOLEN")
            self.assertEqual(len(tracked["checkins"]), 1)

            public_check = check_imei_public(db_path, "356938035643809")
            self.assertEqual(public_check["status"], "STOLEN")
            self.assertEqual(public_check["emergency_contact"], "08113449550")
        finally:
            if os.path.exists(db_path):
                os.remove(db_path)

if __name__ == "__main__":
    unittest.main()
