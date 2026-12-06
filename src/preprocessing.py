import html
import re

from Sastrawi.Stemmer.StemmerFactory import StemmerFactory

stemmer = StemmerFactory().create_stemmer()


def normalize_title(text): # benerin karakter aneh, whitespace, dan kutip
    text = html.unescape(str(text))
    text = text.replace("“", '"').replace("”", '"')
    text = text.replace("‘", "'").replace("’", "'")
    text = re.sub(r"\s+", " ", text)
    return text.strip()


def fix_encoding_artifacts(text): # benerin karakter rusak
    text = text.replace("¬†", " ")
    text = text.replace("‚Äô", "'").replace("‚Äò", "'")
    text = text.replace("‚Äú", '"').replace("‚Äù", '"')
    text = text.replace("‚Äé", "")
    text = re.sub(r"[^\x00-\x7F]+", " ", text)
    return re.sub(r"\s+", " ", text).strip()


def to_with_symbol(text): # mempertahankan simbol, tapi lowercase dan whitespace bersih
    return re.sub(r"\s+", " ", text.lower()).strip()


def to_no_symbol(text): # menghapus simbol, tapi lowercase dan whitespace bersih
    text = re.sub(r"[^a-z0-9\s]", " ", text.lower())
    return re.sub(r"\s+", " ", text).strip()


def stem_text(text): # mengubah kata ke bentuk dasarnya
    return stemmer.stem(text)


def preprocess(title): # fungsi yang menggabungkan seluruh fungsi sebelumnya
    clean = fix_encoding_artifacts(normalize_title(title))
    no_symbol = to_no_symbol(clean)
    return {
        "title_clean": clean,
        "text_with_symbol": to_with_symbol(clean),
        "text_no_symbol": no_symbol,
        "text_stemmed": stem_text(no_symbol),
    }