import telegram
from config import TG_KEY, TG_CHAT_ID
import os

class TelegramBot:
    def __init__(self):
        self.bot = telegram.Bot(token=TG_KEY)

    def upload_file(self, file_path):
        with open(file_path, 'rb') as f:
            message = self.bot.send_document(chat_id=TG_CHAT_ID, document=f)
        return message

    def download_file(self, file_id, download_folder, filename):
        file = self.bot.get_file(file_id)
        filepath = os.path.join(download_folder, filename)
        file.download(filepath)
        return filepath
