import hashlib

def hash_file(upload_file):
    sha256 = hashlib.sha256()

    while chunk := upload_file.read(8192):
        sha256.update(chunk)

    upload_file.seek(0)  # reset lại để còn dùng tiếp
    return sha256.hexdigest()