# registry/upload.py
# Copies a model file into the models/ folder and writes a small metadata file with a checksum.
import os, shutil, json, hashlib, time

REGISTRY_DIR = "models"
os.makedirs(REGISTRY_DIR, exist_ok=True)

def compute_sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(8192), b""):
            h.update(chunk)
    return h.hexdigest()

def publish_model(src_path, name=None, metadata=None):
    name = name or f"model_{int(time.time())}.pt"
    dest = os.path.join(REGISTRY_DIR, name)
    
    # Convert to absolute paths for comparison
    src_abs = os.path.abspath(src_path)
    dest_abs = os.path.abspath(dest)
    
    # Only copy if source and destination are different
    if src_abs != dest_abs:
        shutil.copy(src_path, dest)
        print(f"✓ Published model: {src_path} → {dest}")
    else:
        print(f"✓ Model already at destination: {dest}")
    
    # Compute metadata for the model
    meta = {
        "artifact": name,
        "checksum": compute_sha256(dest),
        "published_at": time.time(),
        "metadata": metadata or {}
    }
    meta_path = dest + ".meta.json"
    with open(meta_path, "w") as f:
        json.dump(meta, f, indent=2)
    
    return dest, meta