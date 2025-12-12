import json
import os
import hashlib

class FileSystem:
    def __init__(self, index_file='index.json'):
        self.index_file = index_file
        if not os.path.exists(self.index_file):
            with open(self.index_file, 'w') as f:
                json.dump({}, f)
        with open(self.index_file, 'r') as f:
            self.index = json.load(f)

    def _save_index(self):
        with open(self.index_file, 'w') as f:
            json.dump(self.index, f, indent=4)

    def _calculate_hash(self, file_path):
        hasher = hashlib.sha256()
        with open(file_path, 'rb') as f:
            buf = f.read()
            hasher.update(buf)
        return hasher.hexdigest()

    def add_file(self, file_path, message_id, file_id):
        filename = os.path.basename(file_path)
        file_hash = self._calculate_hash(file_path)
        if filename not in self.index:
            self.index[filename] = []
        self.index[filename].append({'hash': file_hash, 'message_id': message_id, 'file_id': file_id})
        self._save_index()

    def get_file_id(self, filename, version=-1):
        if filename in self.index:
            versions = self.index[filename]
            if versions:
                return versions[version]['file_id']
        return None

    def list_files(self):
        return self.index
