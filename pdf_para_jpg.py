#!/usr/bin/env python3
"""
Converte PDFs de partitura em imagens JPG numeradas.

Padrão de saída (igual ao que o app espera):
  3 - Gloria.pdf  →  3 - Gloria-1.jpg
                     3 - Gloria-2.jpg
                     3 - Gloria-3.jpg
                     ...

Uso:
  1) Converter TODOS os PDFs da pasta Partituras:
       python pdf_para_jpg.py

  2) Converter um PDF específico:
       python pdf_para_jpg.py "Partituras/3 - Gloria.pdf"

  3) Converter e apagar o PDF original depois:
       python pdf_para_jpg.py --apagar
       python pdf_para_jpg.py "Partituras/3 - Gloria.pdf" --apagar

Requisito:
  pip install pymupdf
"""

import sys
import argparse
from pathlib import Path

try:
    import fitz  # PyMuPDF
except ImportError:
    print("Biblioteca 'pymupdf' não encontrada.")
    print("Instale com:  pip install pymupdf")
    sys.exit(1)


# Qualidade da imagem (DPI). 150 = bom equilíbrio. 200 = mais nítido, arquivos maiores.
DPI = 150
# Qualidade JPG (1-100)
QUALIDADE_JPG = 85

PASTA_PARTITURAS = Path("Partituras")


def converter_pdf(caminho_pdf: Path, apagar_original: bool = False) -> int:
    """
    Converte um PDF em JPGs numerados.
    Retorna a quantidade de páginas convertidas.
    """
    if not caminho_pdf.is_file():
        print(f"  ✗ Arquivo não encontrado: {caminho_pdf}")
        return 0

    if caminho_pdf.suffix.lower() != ".pdf":
        print(f"  ✗ Não é um PDF: {caminho_pdf.name}")
        return 0

    nome_base = caminho_pdf.stem  # ex: "3 - Gloria"
    pasta_saida = caminho_pdf.parent

    try:
        doc = fitz.open(caminho_pdf)
    except Exception as e:
        print(f"  ✗ Erro ao abrir PDF: {e}")
        return 0

    total = len(doc)
    if total == 0:
        print(f"  ✗ PDF vazio: {caminho_pdf.name}")
        doc.close()
        return 0

    print(f"  → {caminho_pdf.name}  ({total} página{'s' if total > 1 else ''})")

    # Fator de zoom para atingir o DPI desejado (padrão do PyMuPDF é 72 DPI)
    zoom = DPI / 72.0
    matriz = fitz.Matrix(zoom, zoom)

    convertidas = 0
    for i, pagina in enumerate(doc, start=1):
        pix = pagina.get_pixmap(matrix=matriz, alpha=False)

        nome_jpg = f"{nome_base}-{i}.jpg"
        caminho_jpg = pasta_saida / nome_jpg

        # Salva como JPG
        pix.save(str(caminho_jpg), output="jpeg", jpg_quality=QUALIDADE_JPG)
        convertidas += 1
        print(f"      ✓ {nome_jpg}")

    doc.close()

    if apagar_original and convertidas > 0:
        try:
            caminho_pdf.unlink()
            print(f"      (PDF original apagado)")
        except Exception as e:
            print(f"      Aviso: não foi possível apagar o PDF: {e}")

    return convertidas


def main():
    parser = argparse.ArgumentParser(
        description="Converte PDFs de partitura em JPGs numerados (padrão do app)."
    )
    parser.add_argument(
        "arquivo",
        nargs="?",
        default=None,
        help="Caminho de um PDF específico. Se omitido, processa todos os PDFs em Partituras/",
    )
    parser.add_argument(
        "--apagar",
        action="store_true",
        help="Apaga o PDF original após converter com sucesso.",
    )
    args = parser.parse_args()

    print("=" * 50)
    print("  Conversor PDF → JPG (partituras)")
    print("=" * 50)

    total_paginas = 0
    total_arquivos = 0

    if args.arquivo:
        # Converte um único arquivo
        caminho = Path(args.arquivo)
        paginas = converter_pdf(caminho, apagar_original=args.apagar)
        if paginas > 0:
            total_paginas += paginas
            total_arquivos += 1
    else:
        # Converte todos os PDFs da pasta Partituras
        if not PASTA_PARTITURAS.is_dir():
            print(f"\nERRO: Pasta '{PASTA_PARTITURAS}' não encontrada.")
            print("Execute este script na raiz do projeto (onde está a pasta Partituras/).")
            sys.exit(1)

        pdfs = sorted(PASTA_PARTITURAS.glob("*.pdf")) + sorted(PASTA_PARTITURAS.glob("*.PDF"))
        # Remove duplicatas (Windows é case-insensitive)
        pdfs = list({p.resolve(): p for p in pdfs}.values())

        if not pdfs:
            print(f"\nNenhum PDF encontrado em '{PASTA_PARTITURAS}/'.")
            sys.exit(0)

        print(f"\nEncontrados {len(pdfs)} PDF(s) em '{PASTA_PARTITURAS}/':\n")

        for pdf in pdfs:
            paginas = converter_pdf(pdf, apagar_original=args.apagar)
            if paginas > 0:
                total_paginas += paginas
                total_arquivos += 1
            print()

    print("=" * 50)
    print(f"Concluído: {total_arquivos} arquivo(s), {total_paginas} página(s) convertida(s).")
    print()
    print("Próximo passo: rode  python gerar_musicas.py  para atualizar o musicas.json")
    print("=" * 50)


if __name__ == "__main__":
    main()
