from pathlib import Path

frontend_dist = Path(__file__).parent.parent / "frontend" / "dist"

print(f"Frontend dist path: {frontend_dist}")
print(f"Exists: {frontend_dist.exists()}")

if frontend_dist.exists():
    print(f"\nContents of {frontend_dist}:")
    for item in frontend_dist.iterdir():
        print(f"  {item.name} ({'dir' if item.is_dir() else 'file'})")
    
    assets_dir = frontend_dist / "assets"
    if assets_dir.exists():
        print(f"\nContents of {assets_dir}:")
        for item in assets_dir.iterdir():
            print(f"  {item.name}")
    
    index_html = frontend_dist / "index.html"
    if index_html.exists():
        print(f"\nindex.html exists: {index_html}")
        print(f"Size: {index_html.stat().st_size} bytes")
        print("\nindex.html content:")
        print(index_html.read_text())
else:
    print("Frontend dist directory does not exist!")
    print("Run: cd frontend && npm run build")