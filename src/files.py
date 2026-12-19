"""Leitura e escrita seguras em disco para a casca imperativa."""

from __future__ import annotations

import json
import os
from pathlib import Path
import tempfile

from src.content import CERTIFICATE_MEDIA_DIR, Certificate, ContentBundle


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


def _has_webp_image(path: Path) -> bool:
    """Confere o contêiner RIFF e a presença de uma imagem WebP estática."""
    with path.open("rb") as stream:
        header = stream.read(12)
        if header[:4] != b"RIFF" or header[8:12] != b"WEBP":
            return False
        end = int.from_bytes(header[4:8], "little") + 8
        if end != os.fstat(stream.fileno()).st_size:
            return False

        found_image = False
        while stream.tell() < end:
            chunk = stream.read(8)
            if len(chunk) != 8:
                return False
            kind = chunk[:4]
            size = int.from_bytes(chunk[4:], "little")
            next_chunk = stream.tell() + size + size % 2
            if next_chunk > end:
                return False
            if kind in (b"VP8 ", b"VP8L"):
                if found_image:
                    return False
                if kind == b"VP8 ":
                    prefix = stream.read(min(size, 10))
                    found_image = size > 10 and (prefix[0] & 1) == 0 and prefix[3:6] == b"\x9d\x01\x2a"
                else:
                    prefix = stream.read(min(size, 5))
                    found_image = size > 5 and prefix[0] == 0x2F and prefix[4] >> 5 == 0
                if not found_image:
                    return False
            stream.seek(next_chunk)
        return found_image


def check_certificate_assets(
    certificates: tuple[Certificate, ...], primary: Path, fallback: Path | None = None
) -> list[str]:
    """Exige as imagens cadastradas e rejeita arquivos extras na raiz em validação."""
    issues: list[str] = []
    expected = {asset for entry in certificates if not entry.pdf_url for asset in (entry.thumbnail, entry.full_image)}
    expected.update(entry.pdf_url[3:] for entry in certificates if entry.pdf_url and entry.pdf_url.startswith("../"))
    for asset in sorted(expected):
        try:
            path = ensure_within_root(Path(asset), primary)
            if not path.is_file() and fallback is not None:
                path = ensure_within_root(Path(asset), fallback)
            if not path.is_file():
                issues.append(f"{asset}: arquivo ausente.")
            elif path.suffix == ".pdf":
                with path.open("rb") as stream:
                    if stream.read(5) != b"%PDF-":
                        issues.append(f"{asset}: cabeçalho PDF inválido.")
            elif not _has_webp_image(path):
                issues.append(f"{asset}: estrutura WebP inválida ou imagem estática ausente.")
        except (OSError, ValueError) as exc:
            issues.append(f"{asset}: {exc}")

    try:
        root = primary.resolve()
        media_dir = ensure_within_root(Path(CERTIFICATE_MEDIA_DIR), root)
        if media_dir.exists() and not media_dir.is_dir():
            issues.append(f"{CERTIFICATE_MEDIA_DIR}: esperado um diretório.")
        for path in sorted(media_dir.rglob("*")):
            if not path.is_symlink() and path.is_dir():
                continue
            asset = path.relative_to(root).as_posix()
            if asset not in expected:
                issues.append(f"{asset}: arquivo sem certificado cadastrado.")
    except (OSError, ValueError) as exc:
        issues.append(f"{CERTIFICATE_MEDIA_DIR}: {exc}")
    return issues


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
