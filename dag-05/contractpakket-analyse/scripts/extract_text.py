"""Zet contractdocumenten om naar platte tekst, zodat citaten controleerbaar zijn.

Gebruik: python extract_text.py <uitvoermap> <bestand> [<bestand> ...]
Schrijft per bestand <uitvoermap>/<bestandsnaam zonder extensie>.txt
Ondersteunt .pdf (pdftotext), .docx (pandoc of python-docx), .md en .txt.
"""
import shutil
import subprocess
import sys
from pathlib import Path


def tekst_van(pad: Path) -> str:
    ext = pad.suffix.lower()
    if ext in (".md", ".txt"):
        return pad.read_text(encoding="utf-8", errors="replace")
    if ext == ".pdf":
        uit = subprocess.run(["pdftotext", "-layout", str(pad), "-"], capture_output=True, text=True, check=True).stdout
        if len(uit.strip()) < 50:
            print(f"LET OP: {pad.name} levert vrijwel geen tekst op. Mogelijk een scan: eerst OCR toepassen.", file=sys.stderr)
        return uit
    if ext == ".docx":
        if shutil.which("pandoc"):
            # track changes accepteren: de tekst zoals die nu geldt
            return subprocess.run(["pandoc", "--track-changes=accept", "-t", "plain", "--wrap=none", str(pad)],
                                  capture_output=True, text=True, check=True).stdout
        import docx
        return "\n".join(p.text for p in docx.Document(str(pad)).paragraphs)
    raise SystemExit(f"Onbekend formaat: {pad.name}")


def main():
    if len(sys.argv) < 3:
        raise SystemExit(__doc__)
    uitmap = Path(sys.argv[1])
    uitmap.mkdir(parents=True, exist_ok=True)
    for arg in sys.argv[2:]:
        pad = Path(arg)
        doel = uitmap / f"{pad.stem}.txt"
        doel.write_text(tekst_van(pad), encoding="utf-8")
        print(f"{pad.name} -> {doel}")


if __name__ == "__main__":
    main()
