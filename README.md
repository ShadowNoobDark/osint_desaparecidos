# OSINT — Base de Desaparecidos Internacional

Script em Python para consulta automatizada a **fontes públicas e abertas** voltado à localização de pessoas desaparecidas no Brasil e no exterior.

> **Aviso legal e de uso:** Esta ferramenta consulta exclusivamente bases públicas e abertas e destina-se a fins **humanitários, acadêmicos e legítimos**. Não utilize para vigilância indevida, assédio ou qualquer finalidade ilegal. Respeite os termos de uso de cada portal, *rate limits* e a legislação de proteção de dados aplicável (como a LGPD).

---

## Fontes Consultadas

| Fonte | Tipo | Cobertura |
| :--- | :--- | :--- |
| **Interpol** (Yellow & Red Notices) | API pública | Internacional |
| **FBI** (Missing Persons & Most Wanted) | API pública | EUA / Internacional |
| **SINALID / MJSP** | Consulta web | Brasil |
| **SOS Desaparecidos** | Consulta web | Brasil |
| **NCMEC** (`missingkids.org`) | API / Consulta web | EUA |
| **Europol** (`eumostwanted.eu`) | Consulta web | Europa |
| **Google Dorks** | Geração de links | Brasil e Internacional |

---

## Pré-requisitos

* **Python 3.8+**
* Bibliotecas listadas em `requirements.txt`:
  * `requests`
  * `beautifulsoup4`

---

## Instalação

1. Clone o repositório:
   ```bash
   git clone [https://github.com/SEU_USUARIO/osint-desaparecidos.git](https://github.com/SEU_USUARIO/osint-desaparecidos.git)
   cd osint-desaparecidos
## Licença

Este projeto está licenciado sob a **Licença MIT** — veja o arquivo [LICENSE](LICENSE) para mais detalhes.

Em resumo, você pode:
* **Usar, copiar, modificar e distribuir** o código, inclusive para fins comerciais.
* **Adaptar e publicar** versões derivadas.

**Condições:**
* Manter o aviso de copyright e o texto da licença nas cópias ou partes substanciais do software.
* O software é fornecido **"como está"**, sem garantias de qualquer tipo, e os autores não se responsabilizam por eventuais danos decorrentes do uso.
