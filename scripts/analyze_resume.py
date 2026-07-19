#!/usr/bin/env python3
"""
analyze_resume.py — Extrai sinais estruturais de um currículo (PDF ou DOCX)
que são relevantes para compatibilidade com ATS (Applicant Tracking Systems).

Este script NÃO decide se o currículo é "bom" ou "ruim" — ele apenas mede
fatos objetivos e mecânicos (existe tabela? existe coluna dupla? o texto é
extraível? quais fontes são usadas? etc). A interpretação, a pontuação e o
julgamento sobre qualidade de conteúdo (verbos de ação, quantificação,
correspondência com a vaga) ficam a cargo de quem lê o JSON de saída.

Uso:
    python analyze_resume.py caminho/para/curriculo.pdf
    python analyze_resume.py caminho/para/curriculo.docx

Saída: JSON no stdout.
"""

import io
import sys
import json
import re
import zipfile
from pathlib import Path
from collections import Counter

# Garante que o stdout aceite Unicode (resolve cp1252 no Windows)
if sys.stdout.encoding and sys.stdout.encoding.lower() != "utf-8":
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

# --------------------------------------------------------------------------
# Padrões usados nas heurísticas de texto (PT-BR e EN, já que currículos
# aparecem nos dois idiomas)
# --------------------------------------------------------------------------

STANDARD_SECTION_HEADINGS = [
    # Experiência
    "experiencia", "experiencia profissional", "professional experience",
    "work experience", "experience", "employment history", "histórico profissional",
    # Educação
    "educacao", "educação", "formacao", "formação", "formacao academica",
    "education", "academic background",
    # Habilidades
    "habilidades", "competencias", "competências", "skills", "technical skills",
    "core competencies",
    # Resumo/Objetivo
    "resumo", "resumo profissional", "objetivo", "perfil", "summary",
    "professional summary", "profile", "objective", "about me", "sobre mim",
    # Outros comuns
    "certificacoes", "certificações", "certifications", "idiomas", "languages",
    "projetos", "projects", "cursos", "courses", "publicacoes", "publications",
    "premios", "prêmios", "awards", "voluntariado", "volunteer",
    "competencias tecnicas", "competências técnicas", "cursos e certificacoes",
    "cursos e certificações", "projeto em destaque", "projetos em destaque",
    "featured project", "featured projects",
]

DATE_PATTERNS = {
    # nomes de mês (pt + en combinados num único grupo, para não contar
    # "jan" como dois estilos diferentes só porque a abreviação é igual).
    # Aceita separador por espaço, ponto ou barra (ex: "Jan 2020", "jan/2020").
    "mes_ano_extenso": r"\b(jan|fev|feb|mar|abr|apr|mai|may|jun|jul|ago|aug|set|sep|out|oct|nov|dez|dec)[a-z]*[./]?\s*(?:de\s*)?\d{4}\b",
    "mm_aaaa_barra": r"\b\d{1,2}/\d{4}\b",
    "aaaa_aaaa_hifen": r"\b\d{4}\s*-\s*\d{4}\b",
    "aaaa_aaaa_ate": r"\b\d{4}\s*(?:a|to|–|—)\s*\d{4}\b",
    "somente_ano": r"\b(19|20)\d{2}\b",
}

PRESENT_WORDS = r"\b(presente|atual|atualmente|current|present|now)\b"

EMAIL_RE = re.compile(r"[\w.+-]+@[\w-]+\.[\w.-]+")
PHONE_RE = re.compile(
    r"(\+?\d{1,3}[\s.-]?)?\(?\d{2,3}\)?[\s.-]?\d{4,5}[\s.-]?\d{4}"
)

BULLET_CHARS = ["•", "◦", "▪", "‣", "●", "-", "*", "➤", "»", "✓", "✔", "→"]
RISKY_BULLET_CHARS = ["➤", "✓", "✔", "→", "★", "☆", "⚡", "🔹", "🔸", "📌"]

SAFE_FONTS = {
    "arial", "calibri", "helvetica", "times new roman", "georgia", "verdana",
    "garamond", "cambria", "tahoma", "trebuchet ms", "book antiqua", "century gothic",
}


def word_count(text: str) -> int:
    return len(re.findall(r"\S+", text))


def find_section_headings(text: str):
    found = []
    lines = [l.strip() for l in text.split("\n") if l.strip()]
    for line in lines:
        # heurística: linha curta (título), sem pontuação final, compara com lista
        normalized = re.sub(r"[^a-zA-ZÀ-ÿ\s]", "", line).strip().lower()
        normalized = (
            normalized.replace("á", "a").replace("â", "a").replace("ã", "a")
            .replace("é", "e").replace("ê", "e").replace("í", "i")
            .replace("ó", "o").replace("ô", "o").replace("õ", "o")
            .replace("ú", "u").replace("ç", "c")
        )
        if len(line) <= 40 and normalized in [
            h.replace("á", "a").replace("â", "a").replace("ã", "a")
             .replace("é", "e").replace("ê", "e").replace("í", "i")
             .replace("ó", "o").replace("ô", "o").replace("õ", "o")
             .replace("ú", "u").replace("ç", "c")
            for h in STANDARD_SECTION_HEADINGS
        ]:
            found.append(line)
    return found


def analyze_dates(text: str):
    found_styles = {}
    for name, pattern in DATE_PATTERNS.items():
        if name == "somente_ano":
            continue  # ano isolado é ambíguo demais, não conta como "estilo"
        matches = re.findall(pattern, text, flags=re.IGNORECASE)
        if matches:
            found_styles[name] = len(matches)
    has_present_marker = bool(re.search(PRESENT_WORDS, text, flags=re.IGNORECASE))
    return {
        "estilos_de_data_encontrados": found_styles,
        "multiplos_estilos_de_data": len(found_styles) > 1,
        "usa_marcador_de_cargo_atual": has_present_marker,
    }


def analyze_bullets(text: str):
    counts = Counter()
    for line in text.split("\n"):
        stripped = line.strip()
        if not stripped:
            continue
        first_char = stripped[0]
        if first_char in BULLET_CHARS:
            counts[first_char] += 1
    risky_found = [c for c in counts if c in RISKY_BULLET_CHARS]
    return {
        "caracteres_de_marcador_usados": dict(counts),
        "usa_marcadores_arriscados": bool(risky_found),
        "marcadores_arriscados": risky_found,
    }


def analyze_contact_info(text: str):
    emails = EMAIL_RE.findall(text)
    phones = PHONE_RE.findall(text)
    # PHONE_RE com grupos retorna strings parciais às vezes; refazer sem grupo de captura problemático
    phone_matches = re.findall(
        r"(?:\+?\d{1,3}[\s.-]?)?\(?\d{2,3}\)?[\s.-]?\d{4,5}[\s.-]?\d{4}", text
    )
    return {
        "emails_encontrados": list(dict.fromkeys(emails)),
        "telefones_encontrados": list(dict.fromkeys(phone_matches)),
    }


def _group_words_into_lines(words, y_tolerance=2.0):
    """Agrupa palavras em linhas por proximidade vertical."""
    if not words:
        return []
    sorted_words = sorted(words, key=lambda w: (w["top"], w["x0"]))
    lines, current_line, current_top = [], [sorted_words[0]], sorted_words[0]["top"]
    for w in sorted_words[1:]:
        if abs(w["top"] - current_top) <= y_tolerance:
            current_line.append(w)
        else:
            current_line.sort(key=lambda w: w["x0"])
            lines.append(current_line)
            current_line = [w]
            current_top = w["top"]
    current_line.sort(key=lambda w: w["x0"])
    lines.append(current_line)
    return lines


# --------------------------------------------------------------------------
# PDF
# --------------------------------------------------------------------------

def analyze_pdf(path: str):
    import pdfplumber

    result = {
        "tipo_arquivo": "pdf",
        "paginas": 0,
        "texto_extraivel": True,
        "provavel_pdf_escaneado_ou_imagem": False,
        "possui_tabelas": False,
        "num_tabelas": 0,
        "provavel_layout_multicoluna": False,
        "possui_imagens": False,
        "num_imagens": 0,
        "possui_cabecalho_com_conteudo": False,
        "possui_rodape_com_conteudo": False,
        "conteudo_cabecalho": "",
        "conteudo_rodape": "",
        "fontes_usadas": [],
        "fontes_nao_padrao": [],
        "texto_completo": "",
    }

    all_text_parts = []
    fonts_found = set()
    total_images = 0
    total_tables = 0
    multicolumn_pages = 0
    header_zone_lines_by_page = []
    footer_zone_lines_by_page = []
    header_zone_original_by_page = []
    footer_zone_original_by_page = []

    with pdfplumber.open(path) as pdf:
        result["paginas"] = len(pdf.pages)
        for page in pdf.pages:
            page_text = page.extract_text() or ""
            all_text_parts.append(page_text)

            # imagens
            total_images += len(page.images)

            # tabelas
            tables = page.extract_tables()
            if tables:
                total_tables += len(tables)

            # fontes
            for ch in page.chars:
                fname = ch.get("fontname", "")
                if fname:
                    # normaliza algo tipo "ABCDEE+Arial-BoldMT" -> "Arial"
                    clean = re.sub(r"^[A-Z]{6}\+", "", fname)
                    clean = re.sub(r"(PSMT|MT|PS)$", "", clean)
                    clean = re.sub(r"[-,]?(Bold|Italic|BoldItalic|Regular)$", "", clean, flags=re.IGNORECASE)
                    fonts_found.add(clean.strip())

            # heurística de multicoluna: procura um "corredor" vertical vazio
            # (gutter) no meio da página onde nenhuma palavra começa, com
            # massa de texto significativa dos dois lados. Isso detecta
            # colunas mesmo quando as duas colunas têm linhas na mesma altura
            # (o que aconteceria em muitos currículos de 2 colunas reais).
            words = page.extract_words()
            # exige uma quantidade mínima razoável de palavras na página: com
            # poucas palavras (ex: a última página de um currículo longo, quase
            # vazia) os "buracos" no meio da página aparecem só por escassez de
            # texto, não por causa de colunas reais, e o teste dispara falso
            # positivo.
            if words and page.width and len(words) > 40:
                bin_count = 40
                bin_width = page.width / bin_count
                bins = [0] * bin_count
                for w in words:
                    idx = min(int(w["x0"] / bin_width), bin_count - 1)
                    bins[idx] += 1

                total_words = len(words)
                # procura o maior "vale" contíguo dentro da faixa central
                # (25% a 75% da largura) com pouquíssimas palavras começando ali
                search_start, search_end = int(bin_count * 0.25), int(bin_count * 0.75)
                threshold = max(1, total_words * 0.01)  # quase nenhuma palavra iniciando no vale

                best_gap = 0
                gap_len = 0
                gap_at = None
                for i in range(search_start, search_end):
                    if bins[i] <= threshold:
                        gap_len += 1
                        if gap_len > best_gap:
                            best_gap = gap_len
                            gap_at = i - gap_len + 1
                    else:
                        gap_len = 0

                if gap_at is not None and best_gap >= 2:  # vale de pelo menos ~2 bins (~5% da largura)
                    gutter_x = (gap_at + best_gap / 2) * bin_width
                    left_mass = sum(1 for w in words if w["x0"] < gutter_x)
                    right_mass = sum(1 for w in words if w["x0"] >= gutter_x)
                    # checa proporção E quantidade mínima absoluta dos dois lados,
                    # pra não deixar uma página com pouco texto (mas ainda > 40
                    # palavras) disparar por pura escassez
                    if (
                        left_mass >= total_words * 0.2
                        and right_mass >= total_words * 0.2
                        and left_mass >= 15
                        and right_mass >= 15
                    ):
                        multicolumn_pages += 1

            # heurística de header/footer: texto nos 10% superior/inferior
            # que aparece em ≥2 páginas é provável cabeçalho/rodapé.
            if words and page.height:
                header_threshold = page.height * 0.10
                footer_threshold = page.height * 0.90

                page_header_texts = set()
                page_footer_texts = set()
                page_header_original = []
                page_footer_original = []

                for line_words in _group_words_into_lines(words):
                    line_top = line_words[0]["top"]
                    line_text = " ".join(w["text"] for w in line_words).strip()
                    if not line_text:
                        continue
                    if line_top < header_threshold:
                        page_header_texts.add(line_text.lower())
                        page_header_original.append(line_text)
                    elif line_top > footer_threshold:
                        page_footer_texts.add(line_text.lower())
                        page_footer_original.append(line_text)

                header_zone_lines_by_page.append(page_header_texts)
                footer_zone_lines_by_page.append(page_footer_texts)
                header_zone_original_by_page.append(page_header_original)
                footer_zone_original_by_page.append(page_footer_original)

    # header/footer: repete em ≥2 páginas?
    if len(header_zone_lines_by_page) >= 2:
        all_header_texts = set()
        for ps in header_zone_lines_by_page:
            all_header_texts |= ps
        for text in all_header_texts:
            count = sum(1 for ps in header_zone_lines_by_page if text in ps)
            if count >= 2:
                result["possui_cabecalho_com_conteudo"] = True
                for originals in header_zone_original_by_page:
                    for orig in originals:
                        if orig.lower() == text:
                            result["conteudo_cabecalho"] = orig
                            break
                    if result["conteudo_cabecalho"]:
                        break
                break

    if len(footer_zone_lines_by_page) >= 2:
        all_footer_texts = set()
        for ps in footer_zone_lines_by_page:
            all_footer_texts |= ps
        for text in all_footer_texts:
            count = sum(1 for ps in footer_zone_lines_by_page if text in ps)
            if count >= 2:
                result["possui_rodape_com_conteudo"] = True
                for originals in footer_zone_original_by_page:
                    for orig in originals:
                        if orig.lower() == text:
                            result["conteudo_rodape"] = orig
                            break
                    if result["conteudo_rodape"]:
                        break
                break

    full_text = "\n".join(all_text_parts)
    result["texto_completo"] = full_text
    result["fontes_usadas"] = sorted(fonts_found)
    safe_fonts_normalized = {s.replace(" ", "") for s in SAFE_FONTS}
    result["fontes_nao_padrao"] = sorted(
        f for f in fonts_found if f and f.lower().replace(" ", "") not in safe_fonts_normalized
    )
    result["possui_tabelas"] = total_tables > 0
    result["num_tabelas"] = total_tables
    result["possui_imagens"] = total_images > 0
    result["num_imagens"] = total_images
    result["provavel_layout_multicoluna"] = multicolumn_pages > 0

    wc = word_count(full_text)
    result["contagem_palavras"] = wc
    # se há pouquíssimo texto extraível mas o PDF tem páginas/imagens, é sinal
    # forte de que é um PDF "escaneado" (imagem) e não texto real
    if wc < 30 and result["paginas"] > 0:
        result["texto_extraivel"] = False
        result["provavel_pdf_escaneado_ou_imagem"] = True

    return result


# --------------------------------------------------------------------------
# DOCX
# --------------------------------------------------------------------------

def analyze_docx(path: str):
    import docx

    document = docx.Document(path)

    result = {
        "tipo_arquivo": "docx",
        "texto_extraivel": True,
        "possui_tabelas": False,
        "num_tabelas": 0,
        "possui_caixas_de_texto": False,
        "possui_colunas_de_secao": False,
        "possui_imagens": False,
        "num_imagens": 0,
        "possui_cabecalho_com_conteudo": False,
        "possui_rodape_com_conteudo": False,
        "conteudo_cabecalho": "",
        "conteudo_rodape": "",
        "fontes_usadas": [],
        "fontes_nao_padrao": [],
        "texto_completo": "",
    }

    # tabelas
    result["num_tabelas"] = len(document.tables)
    result["possui_tabelas"] = len(document.tables) > 0

    # texto do corpo (parágrafos + texto dentro de tabelas, já que ATS às vezes
    # consegue puxar texto de tabelas simples mas não a ordem correta)
    body_paragraphs = [p.text for p in document.paragraphs]
    table_text = []
    for table in document.tables:
        for row in table.rows:
            for cell in row.cells:
                if cell.text.strip():
                    table_text.append(cell.text)

    full_text = "\n".join(body_paragraphs)
    result["texto_completo"] = full_text
    result["contagem_palavras"] = word_count(full_text)
    if result["contagem_palavras"] < 30:
        result["texto_extraivel"] = False

    # cabeçalho / rodapé
    header_texts, footer_texts = [], []
    for section in document.sections:
        for p in section.header.paragraphs:
            if p.text.strip():
                header_texts.append(p.text.strip())
        for p in section.footer.paragraphs:
            if p.text.strip():
                footer_texts.append(p.text.strip())
        # colunas de seção
        sect_pr = section._sectPr
        cols = sect_pr.find("{http://schemas.openxmlformats.org/wordprocessingml/2006/main}cols")
        if cols is not None:
            num = cols.get("{http://schemas.openxmlformats.org/wordprocessingml/2006/main}num")
            if num and int(num) > 1:
                result["possui_colunas_de_secao"] = True

    result["conteudo_cabecalho"] = " | ".join(header_texts)
    result["conteudo_rodape"] = " | ".join(footer_texts)
    result["possui_cabecalho_com_conteudo"] = bool(header_texts)
    result["possui_rodape_com_conteudo"] = bool(footer_texts)

    # fontes usadas nos runs (nível run) + fallback para a fonte padrão do
    # documento (docDefaults em styles.xml), já que currículos bem feitos
    # costumam definir a fonte uma vez no estilo em vez de em cada run —
    # nesse caso run.font.name vem None para tudo, mas a fonte real existe.
    fonts_found = set()
    for p in document.paragraphs:
        for run in p.runs:
            if run.font and run.font.name:
                fonts_found.add(run.font.name)
    if not fonts_found:
        try:
            with zipfile.ZipFile(path) as z:
                styles_xml = z.read("word/styles.xml").decode("utf-8", errors="ignore")
                m = re.search(r"<w:docDefaults>.*?<w:rFonts\b([^/]*)/>", styles_xml, re.DOTALL)
                if m:
                    ascii_match = re.search(r'w:ascii="([^"]+)"', m.group(1))
                    if ascii_match:
                        fonts_found.add(ascii_match.group(1))
        except Exception:
            pass
    result["fontes_usadas"] = sorted(fonts_found)
    safe_fonts_normalized = {s.replace(" ", "") for s in SAFE_FONTS}
    result["fontes_nao_padrao"] = sorted(
        f for f in fonts_found if f and f.lower().replace(" ", "") not in safe_fonts_normalized
    )

    # imagens e caixas de texto: inspeciona o XML bruto do document.xml
    # (python-docx não expõe caixas de texto / imagens flutuantes diretamente)
    try:
        with zipfile.ZipFile(path) as z:
            xml_bytes = z.read("word/document.xml")
            xml_str = xml_bytes.decode("utf-8", errors="ignore")
            num_images = len(re.findall(r"<a:blip[ />]", xml_str)) or len(
                re.findall(r"<pic:pic[ >]", xml_str)
            )
            has_textboxes = bool(re.search(r"<(w:txbxContent|wps:txbx)", xml_str))
            result["possui_imagens"] = num_images > 0
            result["num_imagens"] = num_images
            result["possui_caixas_de_texto"] = has_textboxes
    except Exception as e:
        result["erro_inspecao_xml"] = str(e)

    # marcadores nativos do Word (listas com numPr, aplicadas via o botão de
    # lista do Word em vez de digitar "•"/"-" manualmente). python-docx não
    # inclui o glifo do marcador em paragraph.text, então sem essa checagem
    # a análise de marcadores (que olha só o texto) reportaria "nenhum
    # marcador" mesmo num currículo cheio de bullets — o que é enganoso,
    # já que listas nativas geralmente são lidas bem por ATS.
    numpr_paragraphs = 0
    w_ns = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
    for p in document.paragraphs:
        if p._p.find(f".//{w_ns}numPr") is not None and p.text.strip():
            numpr_paragraphs += 1
    result["paragrafos_com_lista_nativa_word"] = numpr_paragraphs

    return result


# --------------------------------------------------------------------------
# Main
# --------------------------------------------------------------------------

def analyze_file(path):
    """Analisa um único arquivo (.pdf ou .docx) e devolve o dict de resultado
    completo. Função reutilizável — usada tanto pelo CLI deste script quanto
    por scripts/compare_versions.py."""
    ext = Path(path).suffix.lower()

    if ext == ".pdf":
        result = analyze_pdf(path)
    elif ext == ".docx":
        result = analyze_docx(path)
    else:
        raise ValueError(f"formato não suportado: {ext}. Use .pdf ou .docx")

    text = result.get("texto_completo", "")
    result["secoes_padrao_encontradas"] = find_section_headings(text)
    result["datas"] = analyze_dates(text)
    result["marcadores"] = analyze_bullets(text)
    if "paragrafos_com_lista_nativa_word" in result:
        result["marcadores"]["paragrafos_com_lista_nativa_word"] = result.pop(
            "paragrafos_com_lista_nativa_word"
        )
    result["contato"] = analyze_contact_info(text)
    return result


def main():
    if len(sys.argv) != 2:
        print(json.dumps({"erro": "uso: analyze_resume.py <arquivo.pdf|arquivo.docx>"}))
        sys.exit(1)

    path = sys.argv[1]
    try:
        result = analyze_file(path)
    except ValueError as e:
        print(json.dumps({"erro": str(e)}))
        sys.exit(1)

    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
