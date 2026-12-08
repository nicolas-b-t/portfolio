"""Leitura e escrita seguras em disco para a casca imperativa."""

from __future__ import annotations

import json
import os
from pathlib import Path
import tempfile

from src.content import ContentBundle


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


def read_content_bundle(content_dir: Path) -> ContentBundle:
    """Lê os arquivos JSON estruturados de conteúdo sob contenção estrita de raiz."""
    if content_dir.is_symlink():
        raise ValueError(f"Symlink não permitido no diretório de conteúdo: {content_dir}")
    resolved_root = content_dir.resolve()
    if not resolved_root.is_dir():
        raise ValueError(f"Diretório de conteúdo inexistente: {content_dir}")

    locales_raw = json.loads(read_text_utf8(Path("locales.json"), resolved_root))
    profile_raw = json.loads(read_text_utf8(Path("profile") / "profile.json", resolved_root))
    skills_raw = json.loads(read_text_utf8(Path("profile") / "skills.json", resolved_root))
    projects_raw = json.loads(read_text_utf8(Path("profile") / "projects.json", resolved_root))

    ui_raw: dict[str, dict] = {}
    ui_dir = resolved_root / "ui"
    if ui_dir.exists():
        safe_ui_dir = ensure_within_root(Path("ui"), resolved_root)
        for ui_file in sorted(safe_ui_dir.glob("*.json")):
            safe_ui_file = ensure_within_root(ui_file, resolved_root)
            ui_raw[safe_ui_file.stem] = json.loads(safe_ui_file.read_text(encoding="utf-8"))

    return ContentBundle(
        locales_raw=locales_raw,
        ui_raw=ui_raw,
        profile_raw=profile_raw,
        skills_raw=skills_raw,
        projects_raw=projects_raw,
    )


def write_site(
    files: dict[str, str],
    out_dir: Path,
    *,
    is_sample: bool,
    protected_dir: Path,
) -> None:
    """Valida todos os caminhos (fase 1) e grava arquivos HTML atomicamente em UTF-8 + LF (fase 2)."""
    if out_dir.is_symlink():
        raise ValueError(f"Symlink não permitido no diretório de saída: {out_dir}")
    resolved_out = out_dir.resolve()
    resolved_protected = protected_dir.resolve()
    if is_sample and (resolved_out == resolved_protected or resolved_out.is_relative_to(resolved_protected)):
        raise ValueError(
            f"Dados de exemplo (is_sample=true) não podem sobrescrever a pasta protegida: {out_dir}"
        )

    targets: list[tuple[Path, str]] = []
    for rel_path, content in sorted(files.items()):
        rel = Path(rel_path)
        if not rel_path or rel.is_absolute():
            raise ValueError(f"Caminho relativo inválido para escrita: {rel_path!r}")
        safe_target = ensure_within_root(rel, resolved_out)
        targets.append((safe_target, content))

    for safe_target, content in targets:
        safe_target.parent.mkdir(parents=True, exist_ok=True)
        fd, tmp_name = tempfile.mkstemp(
            dir=safe_target.parent, prefix=f".{safe_target.name}.", suffix=".tmp"
        )
        tmp_path = Path(tmp_name)
        try:
            with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as handle:
                handle.write(content)
            os.replace(tmp_path, safe_target)
        except BaseException:
            tmp_path.unlink(missing_ok=True)
            raise
