import unittest
import os
import json
from file_system import FileSystem

class TestFileSystem(unittest.TestCase):
    def setUp(self):
        self.index_file = 'test_index.json'
        self.fs = FileSystem(index_file=self.index_file)
        self.test_file = 'test_file.txt'
        with open(self.test_file, 'w') as f:
            f.write('This is a test file.')

    def tearDown(self):
        if os.path.exists(self.index_file):
            os.remove(self.index_file)
        if os.path.exists(self.test_file):
            os.remove(self.test_file)

    def test_add_file(self):
        self.fs.add_file(self.test_file, 12345, 'file_id_123')
        self.assertIn(self.test_file, self.fs.index)
        self.assertEqual(len(self.fs.index[self.test_file]), 1)
        self.assertEqual(self.fs.index[self.test_file][0]['message_id'], 12345)
        self.assertEqual(self.fs.index[self.test_file][0]['file_id'], 'file_id_123')

    def test_get_file_id(self):
        self.fs.add_file(self.test_file, 12345, 'file_id_123')
        file_id = self.fs.get_file_id(self.test_file)
        self.assertEqual(file_id, 'file_id_123')

    def test_list_files(self):
        self.fs.add_file(self.test_file, 12345, 'file_id_123')
        files = self.fs.list_files()
        self.assertIn(self.test_file, files)
        self.assertEqual(len(files[self.test_file]), 1)

if __name__ == '__main__':
    unittest.main()
