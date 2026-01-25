#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
any2eps: 指定ディレクトリ内の png/jpg/pdf を EPS に一括変換するユーティリティ。

デフォルト:
  入力: imgprocessor/in
  出力: imgprocessor/out

サポート形式:
  - 画像: .png, .jpg, .jpeg （Pillow を使用して EPS 書き出し）
  - PDF:   .pdf             （Ghostscript を使用して EPS 変換）

注意:
  - PDF は既定で先頭ページのみを EPS に変換します（--first-page/--last-page で制御可）。
  - 透明ピクセルを含む PNG は白背景でフラット化して EPS 化します。
  - Ghostscript(コマンド gs) が必要です（Homebrew 等でインストール可）。
  - Pillow が必要です（画像→EPS）。

使い方例:
  python imgprocessor/any2eps.py
  python imgprocessor/any2eps.py --in imgprocessor/in --out imgprocessor/out --recursive
  python imgprocessor/any2eps.py --in some_dir --out some_out --first-page 1 --last-page 1
"""

from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path
from typing import Iterable

try:
    from PIL import Image
except Exception as e:  # noqa: BLE001 - informative error below
    Image = None  # type: ignore[assignment]
    _pillow_import_err = e
else:
    _pillow_import_err = None

SUPPORTED_RASTER_EXTS = {".png", ".jpg", ".jpeg"}
SUPPORTED_EXTS = SUPPORTED_RASTER_EXTS | {".pdf"}


def find_inputs(in_dir: Path, recursive: bool) -> Iterable[Path]:
    if recursive:
        yield from (p for p in in_dir.rglob("*") if p.is_file() and p.suffix.lower() in SUPPORTED_EXTS)
    else:
        yield from (p for p in in_dir.iterdir() if p.is_file() and p.suffix.lower() in SUPPORTED_EXTS)


def ensure_outdir(path: Path) -> None:
    path.mkdir(parents=True, exist_ok=True)


def has_ghostscript() -> bool:
    from shutil import which

    return which("gs") is not None


def convert_pdf_to_eps(pdf_path: Path, eps_path: Path, first_page: int = 1, last_page: int | None = 1) -> None:
    """Ghostscript を用いて PDF を EPS に変換する。既定では先頭ページのみ。

    If last_page is None, convert only first_page as well (same as single page).
    """
    if not has_ghostscript():
        raise RuntimeError(
            "Ghostscript(gs) が見つかりません。Homebrew 等でインストールしてください: brew install ghostscript"
        )

    # 先頭ページのみ: -dFirstPage=N -dLastPage=M を指定
    args = [
        "gs",
        "-dSAFER",
        "-dBATCH",
        "-dNOPAUSE",
        "-sDEVICE=eps2write",
        "-dEPSCrop",
        f"-dFirstPage={first_page}",
        f"-dLastPage={last_page or first_page}",
        f"-sOutputFile={str(eps_path)}",
        str(pdf_path),
    ]

    subprocess.run(args, check=True)


def _flatten_transparency(img: Image.Image, bg=(255, 255, 255)) -> Image.Image:  # type: ignore[name-defined]
    if img.mode in ("RGBA", "LA") or (img.mode == "P" and "transparency" in img.info):
        alpha = img.convert("RGBA")
        bg_img = Image.new("RGBA", alpha.size, bg + (255,))
        composited = Image.alpha_composite(bg_img, alpha)
        return composited.convert("RGB")
    if img.mode != "RGB":
        return img.convert("RGB")
    return img


def convert_raster_to_eps(image_path: Path, eps_path: Path) -> None:
    if Image is None:
        raise RuntimeError(
            "Pillow の読み込みに失敗しました。 'pip install pillow' でインストールしてください。\n"
            f"詳細: {_pillow_import_err}"
        )
    with Image.open(image_path) as im:
        im2 = _flatten_transparency(im)
        # Pillow の EPS 書き出し。必要に応じて dpi を指定可能（例: dpi=(300,300)）。
        im2.save(eps_path, format="EPS")


def convert_one(src: Path, dst_dir: Path, in_root: Path, first_page: int, last_page: int | None, overwrite: bool) -> Path | None:
    """
    入力ファイル `src` の in_root からの相対パスを保持して、出力先に同階層で `.eps` を生成する。

    例:
      in_root = /.../imgprocessor/in
      src = /.../imgprocessor/in/plots/x.png
      out = /.../imgprocessor/out/plots/x.eps
    """
    try:
        rel = src.relative_to(in_root)
    except ValueError:
        # 念のため in_root 外のファイルが来た場合はフラットに出力
        rel = Path(src.name)
    out_path = dst_dir / rel.with_suffix(".eps")
    if out_path.exists() and not overwrite:
        return None

    if src.suffix.lower() == ".pdf":
        ensure_outdir(out_path.parent)
        convert_pdf_to_eps(src, out_path, first_page=first_page, last_page=last_page)
    elif src.suffix.lower() in SUPPORTED_RASTER_EXTS:
        ensure_outdir(out_path.parent)
        convert_raster_to_eps(src, out_path)
    else:
        # Unsupported (should not reach due to filter)
        return None
    return out_path


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Convert images (png/jpg/pdf) to EPS.")
    script_dir = Path(__file__).resolve().parent
    default_in = script_dir / "in"
    default_out = script_dir / "out"

    parser.add_argument("--in", dest="in_dir", type=Path, default=default_in, help="入力ディレクトリ")
    parser.add_argument("--out", dest="out_dir", type=Path, default=default_out, help="出力ディレクトリ")
    parser.add_argument("--recursive", action="store_true", help="入力を再帰的に探索する")
    parser.add_argument("--overwrite", action="store_true", help="既存のEPSを上書きする")
    parser.add_argument("--first-page", type=int, default=1, help="PDFの開始ページ（既定: 1）")
    parser.add_argument("--last-page", type=int, default=1, help="PDFの終了ページ（既定: 1）")

    args = parser.parse_args(argv)

    in_dir: Path = args.in_dir
    out_dir: Path = args.out_dir
    recursive: bool = args.recursive
    overwrite: bool = args.overwrite
    first_page: int = args.first_page
    last_page: int | None = args.last_page

    if not in_dir.exists():
        print(f"[WARN] 入力ディレクトリが見つかりません: {in_dir}", file=sys.stderr)
        return 1

    ensure_outdir(out_dir)

    targets = list(find_inputs(in_dir, recursive))
    if not targets:
        print(f"[INFO] 対象ファイルがありません（対応拡張子: {', '.join(sorted(SUPPORTED_EXTS))}）: {in_dir}")
        return 0

    success = 0
    failed = 0
    skipped = 0

    for src in targets:
        try:
            outp = convert_one(src, out_dir, in_root=in_dir, first_page=first_page, last_page=last_page, overwrite=overwrite)
            if outp is None:
                print(f"[SKIP] 既存のためスキップ: {src.name}")
                skipped += 1
            else:
                # 出力は out_dir からの相対パスで表示
                try:
                    shown = outp.relative_to(out_dir)
                except ValueError:
                    shown = outp
                print(f"[OK] {src} -> {shown}")
                success += 1
        except subprocess.CalledProcessError as e:
            print(f"[ERR] Ghostscript 変換失敗: {src} ({e})", file=sys.stderr)
            failed += 1
        except Exception as e:  # noqa: BLE001
            print(f"[ERR] 変換失敗: {src} ({e})", file=sys.stderr)
            failed += 1

    print(f"[SUMMARY] success={success}, skipped={skipped}, failed={failed}, out={out_dir}")
    return 0 if failed == 0 else 2


if __name__ == "__main__":
    raise SystemExit(main())
