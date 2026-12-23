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


def upload(encoded, version):
    if not isinstance(encoded, str) or len(encoded) > 4 * ((MAX_BYTES + 2) // 3):
        raise ValueError("Dosya boyutu 8 MB sınırını aşıyor.")
    try:
        raw = base64.b64decode(encoded, validate=True)
    except binascii.Error as exc:
        raise ValueError("Dosya aktarımı başarısız.") from exc
    return dict(analyze(runtime(version), raw), token=uuid.uuid4().hex)


ui = st.components.v2.component(
    "seyir",
    html='<div id="atlas" lang="tr"></div>',
    css=(ROOT / "assets/style.css").read_text(encoding="utf-8"),
    js=(ROOT / "assets/atlas.js").read_text(encoding="utf-8"),
)
with st.spinner("Seyir açılıyor…"):
    version = (MODEL.stat().st_mtime_ns, MODEL.with_suffix(".json").stat().st_mtime_ns,
               (ROOT / "assets/seyir.svg").stat().st_mtime_ns)
    data = initial_data(version)
data["upload"] = st.session_state.get("last_image")
data["error"] = st.session_state.pop("upload_error", None)
event = ui(key="observatory", data=data, on_image_change=lambda: None)
if event.image is not None:
    try:
        st.session_state.last_image = upload(event.image, version) if event.image else None
    except ValueError as error:
        st.session_state.upload_error = {"message": str(error), "id": uuid.uuid4().hex}
    st.rerun()
