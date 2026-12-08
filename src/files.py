"""Leitura segura em disco para a casca imperativa da Onda 1."""

from __future__ import annotations

from pathlib import Path


def ensure_within_root(target: Path, allowed_root: Path) -> Path:
    """Garante que o alvo não usa symlinks e resolve estritamente dentro da raiz permitida."""
    resolved_root = allowed_root.resolve()
    candidate = target if target.is_absolute() else (resolved_root / target)

    if candidate.is_symlink():
        raise ValueError(f"Symlink não permitido no caminho: {candidate}")
    for parent in candidate.parents:
        if parent == resolved_root:
            break
        if parent.is_symlink():
            raise ValueError(f"Symlink não permitido em ancestral: {parent}")

    resolved_target = candidate.resolve()
    if not resolved_target.is_relative_to(resolved_root):
        raise ValueError(f"Caminho fora da raiz permitida ({resolved_root}): {candidate}")
    return resolved_target


def read_text_utf8(path: Path, allowed_root: Path) -> str:
    """Lê texto UTF-8 validando contenção estrita sob a raiz permitida."""
    safe_path = ensure_within_root(path, allowed_root)
    return safe_path.read_text(encoding="utf-8")


def read_html_tree(root: Path) -> dict[str, str]:
    """Lê recursivamente todos os arquivos HTML sob a raiz com chaves POSIX relativas."""
    resolved_root = root.resolve()
    if not resolved_root.is_dir():
        raise ValueError(f"Diretório estático inexistente: {root}")

    html_files: dict[str, str] = {}
    for file_path in sorted(resolved_root.rglob("*.html")):
        safe_path = ensure_within_root(file_path, resolved_root)
        rel_key = safe_path.relative_to(resolved_root).as_posix()
        html_files[rel_key] = safe_path.read_text(encoding="utf-8")
    return html_files
