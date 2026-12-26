from pathlib import Path
from hashlib import sha256
import urllib.request

base = (
    "https://huggingface.co/Xenova/paraphrase-multilingual-MiniLM-L12-v2/resolve/main/"
)


def fetch(dest, source, digest):
    dest = Path(__file__).parent / dest

    def valid(file):
        return file.is_file() and sha256(file.read_bytes()).hexdigest() == digest

    if not valid(dest):
        tmp = dest.with_suffix(".part")
        urllib.request.urlretrieve(base + source, tmp)
        if not valid(tmp):
            raise ValueError("Empreinte inattendue, vérifier la version du modèle.")
        tmp.replace(dest)
    print(dest.name, "OK")


fetch(
    "mini.onnx",
    "onnx/model_quantized.onnx",
    "66fc00f5f29afcaff34092e1bdd20008ca3918265a82fb9695a551e510cc4ebc",
)
fetch(
    "tokenizer.json",
    "tokenizer.json",
    "b60b6b43406a48bf3638526314f3d232d97058bc93472ff2de930d43686fa441",
)
