#!/usr/bin/env python3
"""
compare_versions.py — Compara os sinais estruturais de duas versões de um
currículo (a "antiga" e a "nova") e gera um relatório em Markdown das
diferenças.

Este script não decide se a mudança foi "boa" ou "ruim" — ele reporta os
fatos (o que apareceu, o que sumiu, o que mudou) para quem estiver lendo
(usuário ou modelo) julgar. A pontuação e a interpretação continuam sendo
feitas com base em `references/rubrica_pontuacao.md`, comparando o veredito
para cada versão.

Uso:
    python compare_versions.py <antigo.pdf|docx> <novo.pdf|docx> [--out arquivo.md]

Se --out não for informado, o relatório é salvo em:
    <pasta deste script>/../historico_comparacoes/<timestamp>_comparacao.md

e o caminho final é impresso no stdout.
"""

import io
import sys
import json
import argparse
from pathlib import Path
from datetime import datetime

# Garante que o stdout aceite Unicode (resolve cp1252 no Windows)
if sys.stdout.encoding and sys.stdout.encoding.lower() != "utf-8":
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

sys.path.insert(0, str(Path(__file__).parent))
from analyze_resume import analyze_file  # noqa: E402


# Campos booleanos/numéricos simples que vale comparar diretamente.
SCALAR_FIELDS = [
    ("tipo_arquivo", "Tipo de arquivo"),
    ("texto_extraivel", "Texto extraível"),
    ("provavel_pdf_escaneado_ou_imagem", "Provável PDF escaneado/imagem"),
    ("possui_tabelas", "Possui tabelas"),
    ("num_tabelas", "Número de tabelas"),
    ("possui_caixas_de_texto", "Possui caixas de texto"),
    ("possui_colunas_de_secao", "Possui colunas de seção (DOCX)"),
    ("provavel_layout_multicoluna", "Provável layout multicoluna (PDF)"),
    ("possui_imagens", "Possui imagens"),
    ("num_imagens", "Número de imagens"),
    ("possui_cabecalho_com_conteudo", "Conteúdo em cabeçalho"),
    ("possui_rodape_com_conteudo", "Conteúdo em rodapé"),
    ("contagem_palavras", "Contagem de palavras"),
]


def fmt(value):
    if isinstance(value, bool):
        return "sim" if value else "não"
    if value is None or value == "":
        return "(vazio)"
    return str(value)


def diff_list(old_list, new_list):
    old_set, new_set = set(old_list or []), set(new_list or [])
    added = sorted(new_set - old_set)
    removed = sorted(old_set - new_set)
    kept = sorted(old_set & new_set)
    return added, removed, kept


def build_report(old_path, new_path, old_result, new_result):
    lines = []
    lines.append(f"# Comparação de currículos")
    lines.append("")
    lines.append(f"- **Versão antiga**: `{Path(old_path).name}`")
    lines.append(f"- **Versão nova**: `{Path(new_path).name}`")
    lines.append(f"- **Gerado em**: {datetime.now().strftime('%Y-%m-%d %H:%M')}")
    lines.append("")

    lines.append("## Sinais estruturais")
    lines.append("")
    lines.append("| Sinal | Antes | Depois | Mudou? |")
    lines.append("|---|---|---|---|")
    for key, label in SCALAR_FIELDS:
        old_v = old_result.get(key)
        new_v = new_result.get(key)
        changed = "⚠️ sim" if old_v != new_v else ""
        lines.append(f"| {label} | {fmt(old_v)} | {fmt(new_v)} | {changed} |")
    lines.append("")

    # fontes
    old_fonts = old_result.get("fontes_nao_padrao", [])
    new_fonts = new_result.get("fontes_nao_padrao", [])
    added, removed, kept = diff_list(old_fonts, new_fonts)
    lines.append("## Fontes não padrão")
    lines.append("")
    lines.append(f"- Antes: {', '.join(old_fonts) if old_fonts else '(nenhuma)'}")
    lines.append(f"- Depois: {', '.join(new_fonts) if new_fonts else '(nenhuma)'}")
    if added:
        lines.append(f"- **Novas fontes não padrão introduzidas**: {', '.join(added)}")
    if removed:
        lines.append(f"- Fontes não padrão resolvidas: {', '.join(removed)}")
    lines.append("")

    # seções padrão
    old_sections = old_result.get("secoes_padrao_encontradas", [])
    new_sections = new_result.get("secoes_padrao_encontradas", [])
    added, removed, kept = diff_list(
        [s.lower() for s in old_sections], [s.lower() for s in new_sections]
    )
    lines.append("## Seções padrão encontradas")
    lines.append("")
    lines.append(f"- Antes ({len(old_sections)}): {', '.join(old_sections) if old_sections else '(nenhuma)'}")
    lines.append(f"- Depois ({len(new_sections)}): {', '.join(new_sections) if new_sections else '(nenhuma)'}")
    if added:
        lines.append(f"- **Novas seções detectadas**: {', '.join(added)}")
    if removed:
        lines.append(f"- **Seções que sumiram**: {', '.join(removed)}")
    lines.append("")

    # datas
    old_dates = old_result.get("datas", {})
    new_dates = new_result.get("datas", {})
    lines.append("## Consistência de datas")
    lines.append("")
    lines.append(f"- Antes: múltiplos estilos = {fmt(old_dates.get('multiplos_estilos_de_data'))}, "
                  f"estilos encontrados = {old_dates.get('estilos_de_data_encontrados', {})}")
    lines.append(f"- Depois: múltiplos estilos = {fmt(new_dates.get('multiplos_estilos_de_data'))}, "
                  f"estilos encontrados = {new_dates.get('estilos_de_data_encontrados', {})}")
    lines.append("")

    # marcadores
    old_bul = old_result.get("marcadores", {})
    new_bul = new_result.get("marcadores", {})
    lines.append("## Marcadores (bullets)")
    lines.append("")
    lines.append(f"- Antes: caracteres = {old_bul.get('caracteres_de_marcador_usados', {})}, "
                  f"arriscados = {fmt(old_bul.get('usa_marcadores_arriscados'))}, "
                  f"listas nativas do Word = {old_bul.get('paragrafos_com_lista_nativa_word', 'N/A')}")
    lines.append(f"- Depois: caracteres = {new_bul.get('caracteres_de_marcador_usados', {})}, "
                  f"arriscados = {fmt(new_bul.get('usa_marcadores_arriscados'))}, "
                  f"listas nativas do Word = {new_bul.get('paragrafos_com_lista_nativa_word', 'N/A')}")
    lines.append("")

    # contato
    old_contact = old_result.get("contato", {})
    new_contact = new_result.get("contato", {})
    lines.append("## Contato encontrado no corpo do texto")
    lines.append("")
    lines.append(f"- Antes: e-mails = {old_contact.get('emails_encontrados', [])}, "
                  f"telefones = {old_contact.get('telefones_encontrados', [])}")
    lines.append(f"- Depois: e-mails = {new_contact.get('emails_encontrados', [])}, "
                  f"telefones = {new_contact.get('telefones_encontrados', [])}")
    lines.append("")

    lines.append("## Próximo passo")
    lines.append("")
    lines.append(
        "Esta tabela cobre só os sinais mecânicos extraídos pelo script. "
        "Combine com uma leitura de `texto_completo` das duas versões e com "
        "`references/rubrica_pontuacao.md` para dar um veredito de pontuação "
        "antes/depois — este script não pontua sozinho."
    )
    lines.append("")

    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description="Compara duas versões de um currículo.")
    parser.add_argument("antigo", help="Caminho do arquivo da versão antiga")
    parser.add_argument("novo", help="Caminho do arquivo da versão nova")
    parser.add_argument("--out", help="Caminho do arquivo .md de saída (opcional)")
    args = parser.parse_args()

    try:
        old_result = analyze_file(args.antigo)
        new_result = analyze_file(args.novo)
    except ValueError as e:
        print(json.dumps({"erro": str(e)}))
        sys.exit(1)

    report = build_report(args.antigo, args.novo, old_result, new_result)

    if args.out:
        out_path = Path(args.out)
    else:
        historico_dir = Path(__file__).parent.parent / "historico_comparacoes"
        historico_dir.mkdir(exist_ok=True)
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        out_path = historico_dir / f"{timestamp}_comparacao.md"

    out_path.write_text(report, encoding="utf-8")
    print(str(out_path))


if __name__ == "__main__":
    main()
