from pathlib import Path

def list_files(project_path):
    folder = Path(project_path)
    if folder.exists():
        files = list(folder.rglob("*.py"))
        print(files)


if __name__ == "__main__":
    print(list_files(r"C:\Users\user\Desktop\менторство\CodeGuard\src\codeguard\tools"))