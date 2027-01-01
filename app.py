"""Run with streamlit run app.py from the project directory."""
import base64
import binascii
import csv
import hashlib
import json
import uuid

import streamlit as st

from inference import MODEL, ROOT, MAX_BYTES, analyze, new_session
from models_info import KAGGLE_SHA256
from study import DATA, GALLERY
from upload_filter import GALAXY_GATE, analyze_upload

st.set_page_config(page_title="Seyir · Galaksi analizi", page_icon=ROOT / "assets/seyir.svg", layout="wide")
st.html("""<style>
header[data-testid="stHeader"], #MainMenu, footer {display:none}
.stMainBlockContainer {padding:0!important; max-width:none!important}
.stApp, .stMain {background:#080c12}
[data-testid="stElementContainer"]:has(.stHtml){display:none}
</style>""")


@st.cache_resource
def runtime(version):
    return new_session()


@st.cache_resource
def galaxy_gate(version):
    return new_session(GALAXY_GATE)


@st.cache_data(show_spinner=False)
def initial_data(version):
    with (DATA / "test_tahminleri.csv").open(encoding="utf-8") as source:
        rows = csv.reader(source)
        next(rows)
        labels = {int(idx): int(true) for idx, true, _ in rows}
    meta = json.loads(MODEL.with_suffix(".json").read_text())
    if (meta["trial"] != "D4" or meta["origin"] != "kaggle"
            or meta["checkpoint_sha256"] != KAGGLE_SHA256
            or hashlib.sha256(MODEL.read_bytes()).hexdigest() != meta["onnx_sha256"]):
        raise RuntimeError("D4 ağırlıkları ve model bilgileri eşleşmiyor.")
    catalog = json.loads((DATA / "hubble/catalog.json").read_text(encoding="utf-8"))
    items = []
    for record in catalog:
        raw = (DATA / "hubble" / (record["id"] + ".jpg")).read_bytes()
        items.append(dict(analyze(runtime(version), raw), **record))
    for idx in GALLERY:
        image = analyze(runtime(version), (DATA / "gallery" / f"{idx}.png").read_bytes())
        items.append(dict(image, idx=idx, truth=labels[idx]))
    return dict(gallery=items, logo=(ROOT / "assets/seyir.svg").read_text(),
                metrics=meta["test"])


def decode_upload(encoded):
    if not isinstance(encoded, str) or len(encoded) > 4 * ((MAX_BYTES + 2) // 3):
        raise ValueError("Dosya boyutu 8 MB sınırını aşıyor.")
    try:
        return base64.b64decode(encoded, validate=True)
    except binascii.Error as exc:
        raise ValueError("Dosya aktarımı başarısız.") from exc


def handle_image(event, gallery, previous, version):
    if not isinstance(event, dict):
        raise ValueError("Fotoğraf isteği okunamadı.")
    action = event.get("action")
    if action == "clear":
        return None

    gallery_index = None
    framing = None
    if action == "upload":
        raw = decode_upload(event.get("encoded"))
    elif action == "frame":
        gallery_index = event.get("gallery_index")
        framing = event.get("framing")
        if gallery_index == -1 and previous is not None:
            if previous["result"]["scores"] is None:
                raise ValueError("Analiz için başka bir galaksi fotoğrafı seç.")
            raw = previous["raw"]
            gallery_index = previous["result"]["gallery_index"]
        elif type(gallery_index) is int and 0 <= gallery_index < len(gallery):
            record = gallery[gallery_index]
            path = (DATA / "hubble" / (record["id"] + ".jpg") if "id" in record
                    else DATA / "gallery" / f"{record['idx']}.png")
            raw = path.read_bytes()
        else:
            raise ValueError("Kadraj için önce bir fotoğraf seç.")
    else:
        raise ValueError("Fotoğraf isteği okunamadı.")
    result = (analyze_upload(runtime(version), galaxy_gate(version), raw) if action == "upload"
              else analyze(runtime(version), raw, framing))
    result.update(token=uuid.uuid4().hex, gallery_index=gallery_index, edited=action == "frame")
    return {"raw": raw, "result": result}


ui = st.components.v2.component(
    "seyir",
    html='<div id="atlas" lang="tr"></div>',
    css=(ROOT / "assets/style.css").read_text(encoding="utf-8"),
    js=(ROOT / "assets/atlas.js").read_text(encoding="utf-8"),
)
with st.spinner("Seyir açılıyor…"):
    version = (MODEL.stat().st_mtime_ns, MODEL.with_suffix(".json").stat().st_mtime_ns,
               GALAXY_GATE.stat().st_mtime_ns, (ROOT / "assets/seyir.svg").stat().st_mtime_ns)
    data = initial_data(version)
previous = st.session_state.get("last_analysis")
data["upload"] = previous["result"] if previous is not None else None
data["error"] = st.session_state.pop("upload_error", None)
event = ui(key="observatory", data=data, on_image_change=lambda: None)
if event.image is not None:
    try:
        st.session_state.last_analysis = handle_image(event.image, data["gallery"], previous, version)
    except ValueError as error:
        st.session_state.upload_error = {"message": str(error), "id": uuid.uuid4().hex}
    st.rerun()
