#!/usr/bin/env python3
"""
Gera o arquivo musicas.json a partir da estrutura de pastas na RAIZ.

Suporta dois formatos de partitura:
  1) Imagens (várias páginas):  1 - Chegou o Natal-1.jpg, -2.jpg, ...
  2) PDF (arquivo único):       1 - Anjos Cantai.pdf  ou  3 - Gloria.pdf

Estrutura esperada:

  Áudio Geral/
    ├── 1 - Chegou o Natal.mp3
    └── ...
  Playback/
  1Soprano/
  Contralto/
  Tenor/
  Baixo/

  Partituras/
    ├── 1 - Chegou o Natal-1.jpg   (formato imagens)
    ├── 1 - Chegou o Natal-2.jpg
    └── 3 - Gloria.pdf             (formato PDF)

Uso:
  python gerar_musicas.py
"""

import json
import re
from pathlib import Path
from collections import defaultdict

PASTA_PARTITURAS = Path("Partituras")
ARQUIVO_SAIDA = Path("musicas.json")

IGNORAR = {
    "Partituras",
    "partituras",
    "__pycache__",
    ".git",
    "node_modules",
}


def titulo_amigavel(nome_arquivo: str) -> str:
    """Remove extensão e prefixo numérico. Ex: '1 - Chegou o Natal.mp3' → 'Chegou o Natal'"""
    nome = Path(nome_arquivo).stem
    m = re.match(r"^\d+\s*[-–.]\s*(.+)$", nome)
    return m.group(1).strip() if m else nome


def detectar_partitura(nome_base: str) -> dict:
    """
    Detecta se existe partitura em imagens ou em PDF para a música.
    Retorna dict com: tipo, totalPaginas, arquivoPdf, prefixoImagem
    """
    resultado = {
        "tipoPartitura": "nenhuma",
        "totalPaginas": 0,
        "arquivoPdf": None,
        "prefixoImagem": f"Partituras/{nome_base}",
    }

    if not PASTA_PARTITURAS.is_dir():
        return resultado

    # 1) Tenta encontrar sequência de imagens: {nome_base}-1.jpg, -2.jpg, ...
    padrao_img = re.compile(
        re.escape(nome_base) + r"-(\d+)\.(jpg|jpeg|png)$",
        re.IGNORECASE
    )
    numeros = set()
    for item in PASTA_PARTITURAS.iterdir():
        if item.is_file():
            m = padrao_img.match(item.name)
            if m:
                numeros.add(int(m.group(1)))

    if numeros:
        resultado["tipoPartitura"] = "imagens"
        resultado["totalPaginas"] = max(numeros)
        return resultado

    # 2) Tenta encontrar PDF com o mesmo nome base: {nome_base}.pdf
    pdf_exato = PASTA_PARTITURAS / f"{nome_base}.pdf"
    if pdf_exato.is_file():
        resultado["tipoPartitura"] = "pdf"
        resultado["arquivoPdf"] = f"Partituras/{pdf_exato.name}"
        return resultado

    # 3) Fallback: procura PDF cujo nome contenha o título (sem o número)
    #    Ex: nome_base = "3 - Gloria" → procura arquivo que contenha "Gloria" e termine em .pdf
    titulo = titulo_amigavel(nome_base + ".mp3")
    titulo_lower = titulo.lower()

    for item in PASTA_PARTITURAS.iterdir():
        if item.is_file() and item.suffix.lower() == ".pdf":
            nome_pdf = item.stem.lower()
            # Remove prefixo numérico do PDF também
            nome_limpo = re.sub(r"^\d+\s*[-–.]\s*", "", nome_pdf).strip()
            if nome_limpo == titulo_lower or titulo_lower in nome_pdf:
                resultado["tipoPartitura"] = "pdf"
                resultado["arquivoPdf"] = f"Partituras/{item.name}"
                return resultado

    return resultado


def gerar():
    raiz = Path(".")

    # Descobre pastas de versão (contêm .mp3)
    pastas_versao = []
    for item in sorted(raiz.iterdir(), key=lambda p: p.name.lower()):
        if not item.is_dir() or item.name in IGNORAR:
            continue
        tem_mp3 = any(
            f.is_file() and f.suffix.lower() == ".mp3"
            for f in item.iterdir()
        )
        if tem_mp3:
            pastas_versao.append(item)

    if not pastas_versao:
        print("ERRO: Nenhuma pasta de versão com arquivos .mp3 encontrada na raiz.")
        return

    print(f"Versões encontradas: {[p.name for p in pastas_versao]}\n")

    # Mapeia mp3 → versões
    musicas_map = defaultdict(list)
    for pasta in pastas_versao:
        for arquivo in sorted(pasta.iterdir()):
            if arquivo.is_file() and arquivo.suffix.lower() == ".mp3":
                musicas_map[arquivo.name].append(pasta.name)

    if not musicas_map:
        print("ERRO: Nenhum arquivo .mp3 encontrado.")
        return

    musicas = []
    for nome_arquivo in sorted(musicas_map.keys()):
        nome_base = Path(nome_arquivo).stem
        versoes_nomes = musicas_map[nome_arquivo]

        versoes = [{"nome": v, "arquivo": nome_arquivo} for v in versoes_nomes]

        info_partitura = detectar_partitura(nome_base)

        musica = {
            "id": nome_base,
            "titulo": titulo_amigavel(nome_arquivo),
            "arquivo": nome_arquivo,
            "tipoPartitura": info_partitura["tipoPartitura"],
            "prefixoImagem": info_partitura["prefixoImagem"],
            "totalPaginas": info_partitura["totalPaginas"],
            "arquivoPdf": info_partitura["arquivoPdf"],
            "versoes": versoes,
        }
        musicas.append(musica)

        tipo = info_partitura["tipoPartitura"]
        if tipo == "imagens":
            detalhe = f"{info_partitura['totalPaginas']} página(s) (imagens)"
        elif tipo == "pdf":
            detalhe = f"PDF → {info_partitura['arquivoPdf']}"
        else:
            detalhe = "nenhuma"

        print(f"✓ {musica['titulo']}")
        print(f"    Versões  : {', '.join(versoes_nomes)}")
        print(f"    Partitura: {detalhe}\n")

    with open(ARQUIVO_SAIDA, "w", encoding="utf-8") as f:
        json.dump(musicas, f, ensure_ascii=False, indent=2)

    print(f"Arquivo gerado: {ARQUIVO_SAIDA.resolve()}")
    print(f"Total de músicas: {len(musicas)}")


if __name__ == "__main__":
    gerar()
