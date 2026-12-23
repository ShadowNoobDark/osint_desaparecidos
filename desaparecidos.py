#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
╔══════════════════════════════════════════════════════════════╗
║          OSINT — Base de Desaparecidos Internacional        ║
║                                                              ║
║  Fontes: Interpol · FBI · Europol · Gov.br · SOS Desa.      ║
║  Uso: busca em bases PÚBLICAS e ABERTAS                      ║
║  Finalidade: localização de pessoas desaparecidas            ║
╚══════════════════════════════════════════════════════════════╝
"""

import requests
import time
import sys
import json
from bs4 import BeautifulSoup
from urllib.parse import quote_plus, urljoin
from datetime import datetime
from pathlib import Path

# ─────────────────────────────────────────────────────────────
# CONFIGURAÇÕES
# ─────────────────────────────────────────────────────────────

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/120.0.0.0 Safari/537.36"
    ),
    "Accept-Language": "pt-BR,pt;q=0.9,en-US;q=0.8,en;q=0.7",
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
}

HEADERS_JSON = {**HEADERS, "Accept": "application/json"}
DELAY        = 3
TIMEOUT      = 15

# ─────────────────────────────────────────────────────────────
# CORES CLI
# ─────────────────────────────────────────────────────────────

R  = "\033[0m"
V  = "\033[92m"    # verde
AM = "\033[93m"    # amarelo
AZ = "\033[94m"    # azul
VM = "\033[91m"    # vermelho
CZ = "\033[90m"    # cinza
CY = "\033[96m"    # ciano
MG = "\033[95m"    # magenta
BD = "\033[1m"     # bold

# ─────────────────────────────────────────────────────────────
# BANNER
# ─────────────────────────────────────────────────────────────

def banner():
    print(f"""{AZ}{BD}
╔══════════════════════════════════════════════════════════════════╗
║                                                                  ║
║   ██████╗ ███████╗██╗███╗   ██╗████████╗                        ║
║  ██╔═══██╗██╔════╝██║████╗  ██║╚══██╔══╝                        ║
║  ██║   ██║███████╗██║██╔██╗ ██║   ██║                           ║
║  ██║   ██║╚════██║██║██║╚██╗██║   ██║                           ║
║  ╚██████╔╝███████║██║██║ ╚████║   ██║                           ║
║   ╚═════╝ ╚══════╝╚═╝╚═╝  ╚═══╝   ╚═╝                           ║
║                                                                  ║
║   OSINT — Base de Desaparecidos Internacional                   ║
║   Interpol · FBI · Europol · Gov.br · SOS Desaparecidos         ║
║                                                                  ║
║   ⚠  Uso exclusivo para fins humanitários e legítimos           ║
╚══════════════════════════════════════════════════════════════════╝
{R}""")

def secao(titulo, cor=CY):
    print(f"\n{cor}{BD}{'─'*64}")
    print(f"  {titulo}")
    print(f"{'─'*64}{R}")

def resultado(titulo, url="", descricao="", fonte="", nivel="INFO"):
    cores = {"ALERTA": VM, "ENCONTRADO": V, "INFO": AM, "LINK": AZ}
    cor   = cores.get(nivel, AM)
    print(f"{cor}{BD}  ▶ {titulo}{R}")
    if fonte:
        print(f"{MG}    Fonte   : {fonte}{R}")
    if url:
        print(f"{AZ}    URL     : {url}{R}")
    if descricao:
        print(f"{CZ}    Detalhe : {descricao}{R}")
    print()

# ─────────────────────────────────────────────────────────────
# 1. INTERPOL — API PÚBLICA DE NOTICES
# ─────────────────────────────────────────────────────────────

def buscar_interpol(nome: str, nacionalidade: str = ""):
    """
    Consulta a API pública da Interpol.
    Endpoint: https://ws-public.interpol.int/notices/v1/
    Tipos: red (procurados), yellow (desaparecidos), un (ONU)
    """
    secao("🔴 INTERPOL — Red Notices + 🟡 Yellow Notices (Desaparecidos)")

    partes = nome.strip().split()
    forename = partes[0] if partes else ""
    name     = " ".join(partes[1:]) if len(partes) > 1 else ""

    for notice_type, label in [("yellow", "Yellow Notice — Desaparecido"), ("red", "Red Notice — Procurado")]:
        url = (
            f"https://ws-public.interpol.int/notices/v1/{notice_type}"
            f"?forename={quote_plus(forename)}"
            f"&name={quote_plus(name)}"
            f"&nationality={quote_plus(nacionalidade)}"
            f"&resultPerPage=20&page=1"
        )
        try:
            r = requests.get(url, headers=HEADERS_JSON, timeout=TIMEOUT)
            if r.status_code != 200:
                print(f"{CZ}  [{notice_type.upper()}] Status {r.status_code}{R}")
                continue

            data  = r.json()
            total = data.get("total", 0)
            items = data.get("_embedded", {}).get("notices", [])

            print(f"{AM}  [{label}] Total encontrado: {total}{R}")

            for item in items:
                entity_id  = item.get("entity_id", "")
                fname      = item.get("forename", "—")
                lname      = item.get("name", "—")
                nasc       = item.get("date_of_birth", "—")
                nacion     = ", ".join(item.get("nationalities", []))
                sexo       = item.get("sex_id", "—")
                link_self  = item.get("_links", {}).get("self", {}).get("href", "")
                link_thumb = item.get("_links", {}).get("thumbnail", {}).get("href", "")
                link_web   = f"https://www.interpol.int/en/How-we-work/Notices/View-Red-Notices/#{entity_id}"

                resultado(
                    titulo=f"{fname} {lname}",
                    url=link_web if notice_type == "red" else link_self,
                    descricao=(
                        f"Nasc: {nasc} | Nacion: {nacion} | "
                        f"Sexo: {sexo} | ID: {entity_id}"
                    ),
                    fonte=f"Interpol {label}",
                    nivel="ALERTA" if notice_type == "red" else "ENCONTRADO",
                )
                if link_thumb:
                    print(f"{CZ}    Foto    : {link_thumb}{R}\n")

            if total == 0:
                print(f"{CZ}  Nenhum registro encontrado na base {label}.{R}\n")

        except Exception as e:
            print(f"{VM}  [ERRO Interpol {notice_type}] {e}{R}\n")

        time.sleep(DELAY)

# ─────────────────────────────────────────────────────────────
# 2. FBI — MISSING PERSONS (API PÚBLICA)
# ─────────────────────────────────────────────────────────────

def buscar_fbi(nome: str):
    """
    Consulta a API pública do FBI Most Wanted.
    https://api.fbi.gov/wanted/v1/list
    """
    secao("🇺🇸 FBI — Missing Persons & Most Wanted")

    url = f"https://api.fbi.gov/wanted/v1/list?title={quote_plus(nome)}&pageSize=20&page=1"
    try:
        r = requests.get(url, headers=HEADERS_JSON, timeout=TIMEOUT)
        if r.status_code != 200:
            print(f"{CZ}  FBI API: Status {r.status_code}{R}")
            return

        data  = r.json()
        total = data.get("total", 0)
        items = data.get("items", [])

        print(f"{AM}  Total encontrado: {total}{R}\n")

        for item in items:
            titulo      = item.get("title", "—")
            status      = item.get("status", "—")
            descricao   = item.get("description", "")
            idade       = item.get("age_range", "—")
            peso        = item.get("weight", "—")
            altura      = item.get("height_max", "—")
            olhos       = item.get("eyes", [])
            cabelo      = item.get("hair", [])
            url_pag     = item.get("url", "")
            imagens     = item.get("images", [])
            foto        = imagens[0].get("thumb", "") if imagens else ""
            subjects    = ", ".join(item.get("subjects", []))
            field_off   = item.get("field_offices", [])

            resultado(
                titulo=titulo,
                url=url_pag,
                descricao=(
                    f"Status: {status} | Subjects: {subjects}\n"
                    f"    Idade: {idade} | Altura: {altura} | Peso: {peso}\n"
                    f"    Olhos: {', '.join(olhos)} | Cabelo: {', '.join(cabelo)}\n"
                    f"    Escritório: {', '.join(field_off)}"
                ),
                fonte="FBI Most Wanted / Missing Persons",
                nivel="ALERTA",
            )
            if foto:
                print(f"{CZ}    Foto    : {foto}{R}\n")
            if descricao:
                print(f"{CZ}    Desc    : {descricao[:200]}...{R}\n")

        if total == 0:
            print(f"{CZ}  Nenhum registro encontrado na base FBI.{R}\n")

    except Exception as e:
        print(f"{VM}  [ERRO FBI] {e}{R}\n")

    time.sleep(DELAY)

# ─────────────────────────────────────────────────────────────
# 3. GOV.BR — SINALID (Desaparecidos Brasil)
# ─────────────────────────────────────────────────────────────

def buscar_sinalid(nome: str):
    """
    SINALID — Sistema Nacional de Informações de Localização
    e Identificação de Desaparecidos (MJSP).
    Portal: https://www.gov.br/mj/sinalid
    """
    secao("🇧🇷 SINALID — Sistema Nacional de Desaparecidos (MJSP)")

    url_base = "https://sinalid.mj.gov.br"
    url_busca = f"{url_base}/desaparecidos?nome={quote_plus(nome)}"

    try:
        r = requests.get(url_busca, headers=HEADERS, timeout=TIMEOUT)
        soup = BeautifulSoup(r.text, "html.parser")

        cards = soup.select(".card-desaparecido, .pessoa-card, article.card")
        if not cards:
            # Tenta seletores alternativos
            cards = soup.select("div[class*='card'], div[class*='pessoa']")

        if cards:
            print(f"{AM}  Registros encontrados: {len(cards)}{R}\n")
            for card in cards[:10]:
                nome_el  = card.select_one("h3, h4, .nome, strong")
                info_el  = card.select_one("p, .info, .descricao")
                link_el  = card.select_one("a")
                nome_txt = nome_el.text.strip() if nome_el else "—"
                info_txt = info_el.text.strip()[:150] if info_el else ""
                link_url = urljoin(url_base, link_el["href"]) if link_el and link_el.get("href") else url_busca

                resultado(
                    titulo=nome_txt,
                    url=link_url,
                    descricao=info_txt,
                    fonte="SINALID / Ministério da Justiça",
                    nivel="ENCONTRADO",
                )
        else:
            print(f"{CZ}  Nenhum registro visível no SINALID.{R}")
            print(f"{AZ}  Consulte manualmente: {url_busca}{R}\n")

    except Exception as e:
        print(f"{VM}  [ERRO SINALID] {e}{R}")
        print(f"{AZ}  URL direta: {url_busca}{R}\n")

    time.sleep(DELAY)

# ─────────────────────────────────────────────────────────────
# 4. SOS DESAPARECIDOS
# ─────────────────────────────────────────────────────────────

def buscar_sos_desaparecidos(nome: str):
    """
    SOS Desaparecidos — ONG brasileira com base pública.
    https://www.sosdesaparecidos.com.br
    """
    secao("🆘 SOS Desaparecidos — ONG Brasil")

    url = f"https://www.sosdesaparecidos.com.br/desaparecidos/?s={quote_plus(nome)}"
    try:
        r    = requests.get(url, headers=HEADERS, timeout=TIMEOUT)
        soup = BeautifulSoup(r.text, "html.parser")

        cards = soup.select("article, .card, .post, div.pessoa")
        if not cards:
            cards = soup.select("h2 a, h3 a")

        if cards:
            print(f"{AM}  Registros encontrados: {len(cards)}{R}\n")
            for card in cards[:10]:
                titulo_el = card.select_one("h2, h3, h4, a")
                info_el   = card.select_one("p, .excerpt, .resumo")
                link_el   = card.select_one("a")

                titulo_txt = titulo_el.text.strip() if titulo_el else "—"
                info_txt   = info_el.text.strip()[:150] if info_el else ""
                link_href  = link_el.get("href", url) if link_el else url

                resultado(
                    titulo=titulo_txt,
                    url=link_href,
                    descricao=info_txt,
                    fonte="SOS Desaparecidos",
                    nivel="ENCONTRADO",
                )
        else:
            print(f"{CZ}  Nenhum registro encontrado no SOS Desaparecidos.{R}")
            print(f"{AZ}  Consulte manualmente: {url}{R}\n")

    except Exception as e:
        print(f"{VM}  [ERRO SOS Desaparecidos] {e}{R}\n")

    time.sleep(DELAY)

# ─────────────────────────────────────────────────────────────
# 5. MISSING KIDS — NATIONAL CENTER (EUA)
# ─────────────────────────────────────────────────────────────

def buscar_ncmec(nome: str):
    """
    National Center for Missing & Exploited Children (NCMEC).
    https://www.missingkids.org
    """
    secao("👶 NCMEC — National Center for Missing & Exploited Children (EUA)")

    partes    = nome.strip().split()
    primeiro  = partes[0] if partes else ""
    ultimo    = partes[-1] if len(partes) > 1 else ""

    url = (
        f"https://www.missingkids.org/gethelpnow/isthischild"
        f"?CaseName={quote_plus(nome)}"
        f"&firstName={quote_plus(primeiro)}"
        f"&lastName={quote_plus(ultimo)}"
    )
    url_api = (
        f"https://www.missingkids.org/missingkids/servlet/JSONDataServlet"
        f"?action=publicSearch&searchLast={quote_plus(ultimo)}"
        f"&searchFirst={quote_plus(primeiro)}&missType=M&langId=en"
    )

    try:
        r    = requests.get(url_api, headers=HEADERS_JSON, timeout=TIMEOUT)
        data = r.json()
        cases = data.get("data", []) if isinstance(data, dict) else data

        if cases:
            print(f"{AM}  Registros encontrados: {len(cases)}{R}\n")
            for case in cases[:10]:
                nome_c    = f"{case.get('firstName','')} {case.get('lastName','')}"
                idade     = case.get("age", "—")
                sexo      = case.get("sex", "—")
                raca      = case.get("race", "—")
                estado    = case.get("state", "—")
                caso_num  = case.get("caseNumber", "")
                foto_url  = f"https://www.missingkids.org{case.get('thumbnailUrl','')}"
                link      = f"https://www.missingkids.org/en/case-details/{caso_num}"

                resultado(
                    titulo=nome_c.strip(),
                    url=link,
                    descricao=f"Idade: {idade} | Sexo: {sexo} | Raça: {raca} | Estado: {estado}",
                    fonte="NCMEC — missingkids.org",
                    nivel="ENCONTRADO",
                )
                if foto_url and caso_num:
                    print(f"{CZ}    Foto    : {foto_url}{R}\n")
        else:
            print(f"{CZ}  Nenhum registro encontrado no NCMEC.{R}")
            print(f"{AZ}  Consulte manualmente: {url}{R}\n")

    except Exception as e:
        print(f"{VM}  [ERRO NCMEC] {e}{R}")
        print(f"{AZ}  Consulte manualmente: https://www.missingkids.org{R}\n")

    time.sleep(DELAY)

# ─────────────────────────────────────────────────────────────
# 6. EUROPOL — MOST WANTED
# ─────────────────────────────────────────────────────────────

def buscar_europol(nome: str):
    """
    Europol Most Wanted — base pública europeia.
    https://eumostwanted.eu
    """
    secao("🇪🇺 Europol — EU Most Wanted")

    url = f"https://eumostwanted.eu/?s={quote_plus(nome)}"
    try:
        r    = requests.get(url, headers=HEADERS, timeout=TIMEOUT)
        soup = BeautifulSoup(r.text, "html.parser")

        cards = soup.select("article, .fugitive-card, .person-card")
        if not cards:
            cards = soup.select("h2.entry-title, h3.entry-title")

        if cards:
            print(f"{AM}  Registros encontrados: {len(cards)}{R}\n")
            for card in cards[:10]:
                titulo_el  = card.select_one("h2, h3, h4, .name")
                info_el    = card.select_one("p, .info, .description")
                link_el    = card.select_one("a")
                titulo_txt = titulo_el.text.strip() if titulo_el else "—"
                info_txt   = info_el.text.strip()[:150] if info_el else ""
                link_href  = link_el.get("href", url) if link_el else url

                resultado(
                    titulo=titulo_txt,
                    url=link_href,
                    descricao=info_txt,
                    fonte="Europol — eumostwanted.eu",
                    nivel="ALERTA",
                )
        else:
            print(f"{CZ}  Nenhum registro encontrado no Europol Most Wanted.{R}")
            print(f"{AZ}  Consulte manualmente: {url}{R}\n")

    except Exception as e:
        print(f"{VM}  [ERRO Europol] {e}{R}\n")

    time.sleep(DELAY)

# ─────────────────────────────────────────────────────────────
# 7. GOOGLE DORKS — FONTES ABERTAS BR + INTERNACIONAL
# ─────────────────────────────────────────────────────────────

def buscar_dorks(nome: str):
    """
    Busca em fontes abertas via Google com dorks específicos
    para pessoas desaparecidas no Brasil e no mundo.
    """
    secao("🔎 Google Dorks — Fontes Abertas")

    dorks = [
        # Bases oficiais BR
        (f'"{nome}" site:sinalid.mj.gov.br',               "SINALID / MJSP"),
        (f'"{nome}" site:gov.br desaparecido',              "Gov.br Geral"),
        (f'"{nome}" site:pcivil.rj.gov.br OR site:pc.sp.gov.br', "Polícia Civil"),
        # ONGs e portais BR
        (f'"{nome}" site:sosdesaparecidos.com.br',          "SOS Desaparecidos"),
        (f'"{nome}" site:desaparecidos.org.br',             "Desaparecidos.org.br"),
        (f'"{nome}" desaparecido OR desaparecida',          "Busca geral BR"),
        (f'"{nome}" "visto pela última vez"',               "Última localização"),
        (f'"{nome}" "procura-se" OR "encontrar"',           "Procura-se"),
        # Mídia BR
        (f'"{nome}" site:g1.globo.com desaparecido',        "G1 Globo"),
        (f'"{nome}" site:uol.com.br desaparecido',          "UOL"),
        (f'"{nome}" site:r7.com desaparecido',              "Record R7"),
        # Internacional
        (f'"{nome}" site:interpol.int',                     "Interpol.int"),
        (f'"{nome}" site:fbi.gov missing',                  "FBI.gov"),
        (f'"{nome}" site:missingkids.org',                  "NCMEC"),
        (f'"{nome}" missing person',                        "Internacional Geral"),
        # Documentos
        (f'"{nome}" desaparecido filetype:pdf',             "Documentos PDF"),
    ]

    for dork, fonte in dorks:
        query = quote_plus(dork)
        url   = f"https://www.google.com/search?q={query}&num=5&hl=pt-BR&gl=br"
        print(f"{AM}  [{fonte}]{R} {CZ}{dork}{R}")
        print(f"{AZ}  🔗 {url}{R}\n")
        time.sleep(1)

# ─────────────────────────────────────────────────────────────
# 8. GERADOR DE RELATÓRIO
# ─────────────────────────────────────────────────────────────

def gerar_relatorio(nome: str, nacionalidade: str, dados: dict):
    """Salva um relatório JSON com timestamp."""
    agora    = datetime.now().strftime("%Y%m%d_%H%M%S")
    nome_arq = f"relatorio_{nome.replace(' ','_')}_{agora}.json"
    caminho  = Path(nome_arq)

    relatorio = {
        "meta": {
            "nome_buscado":  nome,
            "nacionalidade": nacionalidade,
            "data_hora":     datetime.now().isoformat(),
            "ferramenta":    "OSINT Desaparecidos BR/Internacional",
            "versao":        "2.0",
        },
        "fontes_consultadas": [
            "Interpol Yellow + Red Notices",
            "FBI Most Wanted / Missing Persons",
            "SINALID / Ministério da Justiça BR",
            "SOS Desaparecidos",
            "NCMEC — National Center for Missing & Exploited Children",
            "Europol — EU Most Wanted",
            "Google Dorks — Fontes Abertas",
        ],
        "dados": dados,
    }

    with caminho.open("w", encoding="utf-8") as f:
        json.dump(relatorio, f, ensure_ascii=False, indent=2)

    print(f"\n{V}{BD}  📄 Relatório salvo: {nome_arq}{R}\n")
    return nome_arq

# ─────────────────────────────────────────────────────────────
# 9. LINKS ÚTEIS DIRETOS
# ─────────────────────────────────────────────────────────────

def exibir_links_uteis(nome: str):
    secao("🔗 Links Diretos para Consulta Manual", cor=MG)

    nome_enc = quote_plus(nome)
    links = [
        ("Interpol Yellow Notices (Desaparecidos)",
         f"https://www.interpol.int/en/How-we-work/Notices/Yellow-Notices"),
        ("Interpol Red Notices (Procurados)",
         f"https://www.interpol.int/en/How-we-work/Notices/Red-Notices"),
        ("FBI Missing Persons",
         f"https://www.fbi.gov/wanted/kidnap"),
        ("FBI Most Wanted",
         f"https://www.fbi.gov/wanted"),
        ("NCMEC Missing Kids",
         f"https://www.missingkids.org/gethelpnow/isthischild"),
        ("SINALID — Gov.br",
         f"https://sinalid.mj.gov.br/desaparecidos?nome={nome_enc}"),
        ("SOS Desaparecidos BR",
         f"https://www.sosdesaparecidos.com.br/desaparecidos/?s={nome_enc}"),
        ("Desaparecidos.org.br",
         f"https://www.desaparecidos.org.br/?s={nome_enc}"),
        ("Europol EU Most Wanted",
         f"https://eumostwanted.eu/?s={nome_enc}"),
        ("Amnesty International",
         f"https://www.amnesty.org/en/search/?q={nome_enc}"),
        ("ICRC — Comitê Internacional da Cruz Vermelha",
         f"https://familylinks.icrc.org/en/search#{{\"q\":\"{nome}\"}}"),
        ("UNHCR — Refugiados ONU",
         f"https://www.unhcr.org/search?q={nome_enc}"),
    ]

    for titulo, url in links:
        print(f"{V}  ▶ {titulo}{R}")
        print(f"{AZ}    {url}{R}\n")

# ─────────────────────────────────────────────────────────────
# MAIN
# ─────────────────────────────────────────────────────────────

def main():
    banner()

    # Argumentos
    if len(sys.argv) < 2:
        print(f"{AM}Uso:{R}  python3 osint_desaparecidos.py \"Nome Completo\" [nacionalidade]")
        print(f"{AM}Ex:{R}   python3 osint_desaparecidos.py \"Maria Silva\" BR")
        print(f"{AM}Ex:{R}   python3 osint_desaparecidos.py \"John Doe\" US")
        sys.exit(1)

    nome          = sys.argv[1].strip()
    nacionalidade = sys.argv[2].strip().upper() if len(sys.argv) >= 3 else ""

    print(f"\n{V}{BD}  Investigando:{R} {nome}")
    if nacionalidade:
        print(f"{V}{BD}  Nacionalidade:{R} {nacionalidade}")
    print(f"{CZ}  Início: {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}{R}")
    print(f"{CZ}  ⚠  Apenas fontes públicas e abertas são consultadas.{R}")

    dados = {"nome": nome, "nacionalidade": nacionalidade}

    # ── Execução das buscas ──
    buscar_interpol(nome, nacionalidade)
    buscar_fbi(nome)
    buscar_sinalid(nome)
    buscar_sos_desaparecidos(nome)
    buscar_ncmec(nome)
    buscar_europol(nome)
    buscar_dorks(nome)
    exibir_links_uteis(nome)

    # ── Relatório ──
    gerar_relatorio(nome, nacionalidade, dados)

    secao("✅ Busca Finalizada", cor=V)
    print(f"{V}  Nome buscado  : {nome}{R}")
    print(f"{V}  Fontes        : Interpol · FBI · SINALID · SOS · NCMEC · Europol{R}")
    print(f"{V}  Relatório     : salvo em JSON na pasta atual{R}")
    print(f"\n{CZ}  Em caso de localização de pessoa desaparecida:{R}")
    print(f"{AM}  → Brasil   : Ligue 190 (Polícia) ou 100 (Disque Direitos Humanos){R}")
    print(f"{AM}  → EUA      : 1-800-THE-LOST (1-800-843-5678) — NCMEC{R}")
    print(f"{AM}  → Europa   : 116 000 — Número europeu para crianças desaparecidas{R}")
    print(f"{AM}  → Internacional: contato@interpol.int{R}\n")

if __name__ == "__main__":
    main()

