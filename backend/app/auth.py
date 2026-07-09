import secrets
import os
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBasic, HTTPBasicCredentials

security = HTTPBasic()

def get_current_user(credentials: HTTPBasicCredentials = Depends(security)):
    correct_username = os.environ.get('MAGICRECON_USER', 'admin')
    correct_password = os.environ.get('MAGICRECON_PASS', 'changeme')
    is_correct_username = secrets.compare_digest(credentials.username.encode('utf8'), correct_username.encode('utf8'))
    is_correct_password = secrets.compare_digest(credentials.password.encode('utf8'), correct_password.encode('utf8'))
    if not (is_correct_username and is_correct_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail='Invalid credentials',
            headers={'WWW-Authenticate': 'Basic'},
        )
    return credentials.username
