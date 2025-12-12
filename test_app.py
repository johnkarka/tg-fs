import unittest
import os
import json
from app import app, DOWNLOAD_FOLDER
from file_system import FileSystem
from unittest.mock import patch

class AppTestCase(unittest.TestCase):
    def setUp(self):
        self.app = app.test_client()

        # Use a separate index for testing
        self.index_file = 'test_index.json'
        if os.path.exists(self.index_file):
            os.remove(self.index_file)
        self.fs = FileSystem(index_file=self.index_file)

        # Patch the FileSystem instance used by the app
        self.fs_patcher = patch('app.fs', self.fs)
        self.fs_patcher.start()

        self.test_file_content = 'This is a test file for the API.'
        self.test_filename = 'test_api_file.txt'

        # Create a test file to be "uploaded"
        with open(self.test_filename, 'w') as f:
            f.write(self.test_file_content)

        # Ensure download folder exists
        if not os.path.exists(DOWNLOAD_FOLDER):
            os.makedirs(DOWNLOAD_FOLDER)

    def tearDown(self):
        self.fs_patcher.stop()
        if os.path.exists(self.index_file):
            os.remove(self.index_file)
        if os.path.exists(self.test_filename):
            os.remove(self.test_filename)

        # Clean up downloaded file
        downloaded_file_path = os.path.join(DOWNLOAD_FOLDER, self.test_filename)
        if os.path.exists(downloaded_file_path):
            os.remove(downloaded_file_path)

    @patch('telegram_bot.TelegramBot.upload_file')
    def test_upload_file(self, mock_upload_file):
        mock_upload_file.return_value.message_id = 12345
        mock_upload_file.return_value.document.file_id = 'file_id_123'
        with open(self.test_filename, 'rb') as f:
            response = self.app.post('/upload', data={'file': (f, self.test_filename)})

        self.assertEqual(response.status_code, 200)
        data = json.loads(response.data)
        self.assertEqual(data['message'], 'File uploaded successfully')
        self.assertIn(self.test_filename, self.fs.list_files())

    def test_list_files(self):
        self.fs.add_file(self.test_filename, 12345, 'file_id_123')
        response = self.app.get('/list')
        self.assertEqual(response.status_code, 200)
        data = json.loads(response.data)
        self.assertIn(self.test_filename, data)

    @patch('telegram_bot.TelegramBot.download_file')
    def test_download_file(self, mock_download_file):
        # Add file to the test index
        self.fs.add_file(self.test_filename, 12345, 'file_id_123')

        # The download endpoint will call bot.download_file, which we mock.
        # Then it calls send_from_directory, which needs the file to exist.
        # So we simulate the download by creating the file.
        downloaded_file_path = os.path.join(DOWNLOAD_FOLDER, self.test_filename)
        with open(downloaded_file_path, 'w') as f:
            f.write(self.test_file_content)

        mock_download_file.return_value = downloaded_file_path

        response = self.app.get(f'/download/{self.test_filename}')

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data.decode('utf-8'), self.test_file_content)

if __name__ == '__main__':
    unittest.main()
