from flask import Flask, request, jsonify, send_from_directory
from werkzeug.utils import secure_filename
from file_system import FileSystem
from telegram_bot import TelegramBot
import os

app = Flask(__name__)
fs = FileSystem()
bot = TelegramBot()

UPLOAD_FOLDER = 'uploads'
if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER)

DOWNLOAD_FOLDER = 'downloads'
if not os.path.exists(DOWNLOAD_FOLDER):
    os.makedirs(DOWNLOAD_FOLDER)

@app.route('/upload', methods=['POST'])
def upload_file():
    if 'file' not in request.files:
        return jsonify({"error": "No file part"}), 400
    file = request.files['file']
    if file.filename == '':
        return jsonify({"error": "No selected file"}), 400
    if file:
        filename = secure_filename(file.filename)
        filepath = os.path.join(UPLOAD_FOLDER, filename)
        file.save(filepath)
        message = bot.upload_file(filepath)
        fs.add_file(filepath, message.message_id, message.document.file_id)
        os.remove(filepath)  # Clean up the temporary file
        return jsonify({"message": "File uploaded successfully", "filename": filename}), 200

@app.route('/list', methods=['GET'])
def list_files():
    files = fs.list_files()
    return jsonify(files), 200

@app.route('/download/<filename>', methods=['GET'])
def download_file(filename):
    file_id = fs.get_file_id(filename)
    if file_id:
        filepath = bot.download_file(file_id, DOWNLOAD_FOLDER, filename)
        try:
            return send_from_directory(DOWNLOAD_FOLDER, filename, as_attachment=True)
        finally:
            os.remove(filepath)
    return jsonify({"error": "File not found"}), 404

if __name__ == '__main__':
    app.run(debug=True, port=5001)
