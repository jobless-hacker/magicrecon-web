import pytest
from fastapi.testclient import TestClient
from unittest.mock import patch
import os

os.environ['MAGICRECON_USER'] = 'admin'
os.environ['MAGICRECON_PASS'] = 'test'

from app.main import app

client = TestClient(app)
AUTH = ('admin', 'test')

def test_dashboard_requires_auth():
    response = client.get('/')
    assert response.status_code == 401

def test_dashboard_with_auth():
    response = client.get('/', auth=AUTH)
    assert response.status_code == 200

def test_scan_list():
    response = client.get('/scans/', auth=AUTH)
    assert response.status_code == 200
    assert isinstance(response.json(), list)

def test_invalid_scan_stop():
    response = client.post('/scans/stop/nonexistent', auth=AUTH)
    assert response.status_code == 404
