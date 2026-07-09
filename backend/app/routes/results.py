from fastapi import APIRouter, HTTPException, BackgroundTasks
from fastapi.responses import FileResponse
import shutil
import tempfile
from pathlib import Path
from app.services.results import get_scan_root
import os

router = APIRouter(prefix="/results", tags=["results"])

@router.get("/export/{domain}")
def export_results(domain: str, background_tasks: BackgroundTasks):
    try:
        root = get_scan_root(domain)
    except FileNotFoundError:
        raise HTTPException(status_code=404, detail="Results not found")

    # Create a temporary zip file
    with tempfile.NamedTemporaryFile(suffix=".zip", delete=False) as tmp:
        zip_path = tmp.name
    
    shutil.make_archive(
        zip_path.replace('.zip', ''),
        'zip',
        str(root.parent),
        root.name
    )
    background_tasks.add_task(os.unlink, zip_path)
    return FileResponse(zip_path, filename=f"{domain}_results.zip", media_type="application/zip")

@router.get("/tree/{domain}")
def list_tree(domain: str):
    try:
        root = get_scan_root(domain)
    except FileNotFoundError:
        raise HTTPException(status_code=404, detail="Results not found")

    tree = []

    for dirpath, dirnames, filenames in os.walk(root):
        dir_rel = Path(dirpath).relative_to(root)
        if str(dir_rel) != ".":
            tree.append({"path": str(dir_rel), "type": "dir"})
        for f in filenames:
            file_rel = (dir_rel / f)
            tree.append({"path": str(file_rel), "type": "file"})

    tree.sort(key=lambda x: (x["type"], x["path"]))
    return tree

@router.get("/file/{domain}")
def read_file(domain: str, path: str):
    root = get_scan_root(domain)
    file_path = (root / path).resolve()

    # Fix #3: Use is_relative_to for path traversal protection
    if not file_path.is_relative_to(root):
        raise HTTPException(status_code=403, detail="Forbidden")

    if not file_path.exists() or not file_path.is_file():
        raise HTTPException(status_code=404, detail="File not found")

    return {
        "content": file_path.read_text(errors="ignore")
    }
