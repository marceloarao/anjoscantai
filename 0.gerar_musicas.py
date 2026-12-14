#!/usr/bin/env python3
"""
Gera o arquivo musicas.json a partir da estrutura de pastas na RAIZ.

Estrutura esperada (tudo na raiz do projeto):

  Áudio Geral/
    ├── 1 - Chegou o Natal.mp3
    ├── 2 - Noite de Natal.mp3
    └── ...
  Playback/
    ├── 1 - Chegou o Natal.mp3
    └── ...
  1 Soprano/
  Contralto/
  Tenor/
  Baixo/
  ...

  Partituras/
    ├── 1 - Chegou o Natal-1.jpg
    ├── 1 - Chegou o Natal-2.jpg
    └── ...

Uso:
  python gerar_musicas.py

Execute este script na pasta raiz do projeto
(onde estão as pastas das versões e a pasta Partituras/).
"""

import json
import re
from pathlib import Path
from collections import defaultdict

PASTA_PARTITURAS = Path("Partituras")
ARQUIVO_SAIDA = Path("musicas.json")

# Pastas que NÃO devem ser tratadas como versão de áudio
IGNORAR = {
    "Partituras",
    "partituras",
    "__pycache__",
    ".git",
    "node_modules",
}


def titulo_amigavel(nome_arquivo: str) -> str:
    """
    Remove a extensão e o prefixo numérico opcional.
    Ex: "1 - Chegou o Natal.mp3" → "Chegou o Natal"
         "Chegou o Natal.mp3"     → "Chegou o Natal"
    """
    nome = Path(nome_arquivo).stem  # remove .mp3
    m = re.match(r"^\d+\s*[-–.]\s*(.+)$", nome)
    return m.group(1).strip() if m else nome


def contar_paginas_partitura(nome_base: str) -> int:
    """
    Conta quantas imagens de partitura existem para aquela música.
    Procura por:  {nome_base}-1.jpg, {nome_base}-2.jpg, ...
    """
    if not PASTA_PARTITURAS.is_dir():
        return 0

    padrao = re.compile(
        re.escape(nome_base) + r"-(\d+)\.(jpg|jpeg|png)$",
        re.IGNORECASE
    )

    numeros = set()
    for item in PASTA_PARTITURAS.iterdir():
        if item.is_file():
            m = padrao.match(item.name)
            if m:
                numeros.add(int(m.group(1)))

    return max(numeros) if numeros else 0


def gerar():
    raiz = Path(".")

    # 1. Descobre as pastas de versão (qualquer pasta na raiz que contenha .mp3)
    pastas_versao = []
    for item in sorted(raiz.iterdir(), key=lambda p: p.name.lower()):
        if not item.is_dir():
            continue
        if item.name in IGNORAR:
            continue

        tem_mp3 = any(
            f.is_file() and f.suffix.lower() == ".mp3"
            for f in item.iterdir()
        )
        if tem_mp3:
            pastas_versao.append(item)

    if not pastas_versao:
        print("ERRO: Nenhuma pasta de versão com arquivos .mp3 encontrada na raiz.")
        print("Certifique-se de que as pastas (Áudio Geral, Playback, Soprano, etc.)")
        print("estão na mesma pasta deste script e contêm arquivos .mp3.")
        return

    print(f"Versões encontradas: {[p.name for p in pastas_versao]}\n")

    # 2. Mapeia: nome_do_mp3 → lista de versões que o possuem
    #    { "1 - Chegou o Natal.mp3": ["Áudio Geral", "Playback", ...] }
    musicas_map = defaultdict(list)

    for pasta in pastas_versao:
        for arquivo in sorted(pasta.iterdir()):
            if arquivo.is_file() and arquivo.suffix.lower() == ".mp3":
                musicas_map[arquivo.name].append(pasta.name)

    if not musicas_map:
        print("ERRO: Nenhum arquivo .mp3 encontrado dentro das pastas de versão.")
        return

    # 3. Monta a lista final de músicas
    musicas = []

    # Ordena pelo nome do arquivo (respeita a numeração 1, 2, 3...)
    for nome_arquivo in sorted(musicas_map.keys()):
        nome_base = Path(nome_arquivo).stem  # sem .mp3
        versoes_nomes = musicas_map[nome_arquivo]

        versoes = [
            {"nome": v, "arquivo": nome_arquivo}
            for v in versoes_nomes
        ]

        total_paginas = contar_paginas_partitura(nome_base)

        musica = {
            "id": nome_base,
            "titulo": titulo_amigavel(nome_arquivo),
            "arquivo": nome_arquivo,
            "prefixoImagem": f"Partituras/{nome_base}",
            "totalPaginas": total_paginas,
            "versoes": versoes
        }
        musicas.append(musica)

        print(f"✓ {musica['titulo']}")
        print(f"    Versões : {', '.join(versoes_nomes)}")
        print(f"    Partitura: {total_paginas} página(s)\n")

    with open(ARQUIVO_SAIDA, "w", encoding="utf-8") as f:
        json.dump(musicas, f, ensure_ascii=False, indent=2)

    print(f"Arquivo gerado: {ARQUIVO_SAIDA.resolve()}")
    print(f"Total de músicas: {len(musicas)}")


if __name__ == "__main__":
    gerar()
