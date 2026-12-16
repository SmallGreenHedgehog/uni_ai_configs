from pathlib import Path


def read_directory_names(directory: Path) -> list[str]:
    names: list[str] = []
    if directory.is_dir():
        for path in sorted(directory.iterdir()):
            names.append(path.name)
    return names


def read_subdirectory_names(directory: Path) -> list[str]:
    names: list[str] = []
    if directory.is_dir():
        for path in sorted(directory.iterdir()):
            if path.is_dir():
                names.append(path.name)
    return names
