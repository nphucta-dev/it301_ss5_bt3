"""Kiểm thử độc lập (không phải bộ chấm chính thức của giảng viên)."""
import subprocess
import sys
import unittest
from pathlib import Path
from van_don import *


class TestWaybill(unittest.TestCase):
    def test_clean(self):
        self.assertEqual(clean('jt 8402-1937-52'), 'JT8402193752')
        self.assertEqual(clean(''), '')
        self.assertEqual(clean(' \t- '), '')

    def test_luhn(self):
        self.assertEqual(luhn_sum('8402193752', False), 40)
        self.assertEqual(luhn_sum('', True), 0)
        self.assertEqual(luhn_sum('9', True), 9)

    def test_format_checksum(self):
        self.assertTrue(is_valid('jt 8402-1937-52'))
        for code in ('JT8402193753', '', 'AT8402193752', 'JT123', 'JT12345678901', 'JT840219375X', 'JT８402193752'):
            self.assertFalse(is_valid(code))
        with self.assertRaisesRegex(ValueError, FORMAT_ERROR):
            validate('JT123')
        with self.assertRaisesRegex(ValueError, CHECKSUM_ERROR):
            validate('JT8402193753')

    def test_generation(self):
        self.assertEqual(make_code('260455901'), 'JT2604559019')
        self.assertEqual(make_code('000000000'), 'JT0000000000')
        with self.assertRaises(ValueError):
            make_code('123')

    def test_batch(self):
        codes = ['bad', 'jt 8402-1937-52', '', 'JT8402193753', 'JT2604559019']
        self.assertEqual(invalid_codes(codes), ['bad', '', 'JT8402193753'])
        self.assertEqual(invalid_codes([]), [])
        self.assertEqual(invalid_codes(['JT2604559019']), [])
        self.assertEqual(len(codes), 5)

    def test_receive(self):
        parcels = make_parcels()
        self.assertEqual(len(parcels), 3)
        self.assertTrue(all(is_valid(p[0]) for p in parcels))
        before = [p[:] for p in parcels]
        for code, name in [('JT8402193752', 'A'), ('JT2604559019', ' '), ('JT8402193753', 'A'), ('bad', 'A')]:
            with self.assertRaises(ValueError):
                receive(parcels, code, name)
            self.assertEqual(parcels, before)
        self.assertEqual(receive(parcels, 'jt2604559019', ' A '), 'JT2604559019')
        self.assertEqual(parcels[-1], ['JT2604559019', 'A'])

    def test_cli(self):
        lines = ['1','1','jt 8402-1937-52','1','1','JT8402193753','1','2','260455901',
                 '1','1','JT123','1','2','123','1','9','9',
                 '2','JT8402193752','A','2','JT2604559019',' ',
                 '2','JT8402193753','A','2','JT2604559019','A',
                 '3','JT2604559019, bad, JT8402193753','3','','3','JT2604559019','4','5']
        run = subprocess.run([sys.executable, str(Path(__file__).with_name('main.py'))],
                             input='\n'.join(lines)+'\n', text=True, capture_output=True,
                             encoding='utf-8', timeout=5)
        self.assertEqual(run.returncode, 0, run.stderr)
        for msg in ['Mã JT8402193752 hợp lệ.', 'Mã JT8402193753 sai chữ số kiểm tra.',
                    'Mã đầy đủ: JT2604559019', 'Lỗi: '+FORMAT_ERROR, 'Lỗi: '+CHECKSUM_ERROR,
                    'Lựa chọn không hợp lệ.', 'Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.',
                    'Mã vận đơn đã được nhận', 'Người nhận không được để trống',
                    'Đã nhận đơn JT2604559019.', 'Hợp lệ 1/3 mã.', 'Mã sai: bad, JT8402193753',
                    'Hợp lệ 0/0 mã.', 'Hợp lệ 1/1 mã.', 'Tổng: 4 đơn.', 'Tạm biệt!']:
            self.assertIn(msg, run.stdout)
        self.assertEqual(run.stdout.count('Mã sai:'), 1)


if __name__ == '__main__':
    unittest.main(verbosity=2)
