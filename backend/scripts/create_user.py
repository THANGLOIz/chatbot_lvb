"""Tạo/cập nhật tài khoản.  python -m scripts.create_user <username> <password> <role> "<Tên hiển thị>" """
import sys

from app import auth
from app.config import ROLE_ACCESS, get_settings

if len(sys.argv) != 5 or sys.argv[3] not in ROLE_ACCESS:
    sys.exit(f"Cách dùng: create_user <username> <password> <{'|'.join(ROLE_ACCESS)}> \"<Tên>\"")
auth.save_user(get_settings().users_file, *sys.argv[1:3], sys.argv[3], sys.argv[4])
print("OK")
