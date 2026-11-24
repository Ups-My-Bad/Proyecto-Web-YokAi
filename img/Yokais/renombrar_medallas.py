#!/usr/bin/env python3
"""Renombra las imágenes .png de la carpeta actual según el Medallium de Yo-kai Watch."""

import base64
import json
import os
import re
import shutil
import sys
import urllib.request
from pathlib import Path

LM_STUDIO_URL = os.environ.get("LM_STUDIO_URL", "http://localhost:1234/v1/chat/completions")
MODEL = os.environ.get("LM_STUDIO_MODEL", "google/gemma-4-12b")
TIMEOUT = int(os.environ.get("LM_STUDIO_TIMEOUT", "300"))
LM_STUDIO_API_KEY = os.environ.get("LM_STUDIO_API_KEY", "")
MAX_TOKENS = int(os.environ.get("LM_STUDIO_MAX_TOKENS", "2048"))

PROMPT = (
    "Responde solo con el identificador exacto en formato NUM_Nombre, "
    "por ejemplo 093_Jibanyan o 001_Alcaldero. "
    "Sin explicaciones."
)

MEDALLS = [
    ("001", "Alcaldero"), ("002", "Sinná"), ("003", "Sinnareno"), ("004", "Katano"),
    ("005", "Katananái"), ("006", "Katakroken"), ("007", "Mochimacho"), ("008", "Machimío"),
    ("009", "Yelmandante"), ("010", "Juntollero"), ("011", "Genedáver"), ("012", "Flamileón"),
    ("013", "Tembloleón"), ("014", "Sirleón"), ("015", "Ludorái"), ("016", "Lustre"),
    ("017", "Furtre"), ("018", "Dortre"), ("019", "Benkei"), ("020", "B3-NK1"),
    ("021", "Sushiyama"), ("022", "Kapunki"), ("023", "Lucharabajo"), ("024", "Camperabajo"),
    ("025", "Chafarabajo"), ("026", "Osfurio"), ("027", "Sacoco"), ("028", "Mokopavo"),
    ("029", "Pachús"), ("030", "Komemo"), ("031", "Tontolín"), ("032", "Yopaso"),
    ("033", "Puf"), ("034", "Yanomás"), ("035", "Algazara"), ("036", "Labizula"),
    ("037", "Cotilleja"), ("038", "Marulleja"), ("039", "Esquelleja"), ("040", "Cupístolo"),
    ("041", "Casanovo"), ("042", "Casanono"), ("043", "Ondívoro"), ("044", "Coberturo"),
    ("045", "Estatinarca"), ("046", "Telespejo"), ("047", "Malpejismo"), ("048", "Ilúho"),
    ("049", "Elúho"), ("050", "Ubiúho"), ("051", "Trilépata"), ("052", "Tetrariosa"),
    ("053", "Tengu"), ("054", "Flamngu"), ("055", "Kyubi"), ("056", "Nievacolas"),
    ("057", "Tentelento"), ("058", "Tentemacho"), ("059", "Tenterila"), ("060", "Nihablar"),
    ("061", "Impás"), ("062", "Murallín"), ("063", "Lorigón"), ("064", "Inquielifante"),
    ("065", "Perselefante"), ("066", "Globqueo"), ("067", "Globtundente"), ("068", "Montaña Loca"),
    ("069", "Lord Lava"), ("070", "Rebelcebú"), ("071", "Caporrista"), ("072", "Hermanión"),
    ("073", "Pegarabajo"), ("074", "Enormarabajo"), ("075", "Cuernarabajo"), ("076", "Castelius III"),
    ("077", "Castelius II"), ("078", "Castelius I"), ("079", "Maxicastelius"), ("080", "Robonyan"),
    ("081", "Aureonyan"), ("082", "Pom"), ("083", "Flus"), ("084", "Deslumbrella"),
    ("085", "Rechinella"), ("086", "Esquelebella"), ("087", "Ningarra"), ("088", "Habilgarra"),
    ("089", "Cantigarra"), ("090", "Escanlofrío"), ("091", "Frihuahua"), ("092", "Lavadenco"),
    ("093", "Jibanyan"), ("094", "Espinyan"), ("095", "Pelochnyan"), ("096", "Kappandante"),
    ("097", "Kappadachín"), ("098", "Kapparfista"), ("099", "Komasan"), ("100", "Komaleón"),
    ("101", "Komajiro"), ("102", "Komatigrado"), ("103", "Baku"), ("104", "Blanpir"),
    ("105", "Pufipatitas"), ("106", "Pufilindo"), ("107", "Pufimaloso"), ("108", "Fristina"),
    ("109", "Granizia"), ("110", "Dámona"), ("111", "Cimbrón"), ("112", "Pasodón"),
    ("113", "Ritma"), ("114", "Kieroto"), ("115", "Zampo"), ("116", "Abuzampa"),
    ("117", "Gargazampa"), ("118", "Aburroz"), ("119", "Nomedá"), ("120", "Opti"),
    ("121", "Enerposa"), ("122", "Eneposa"), ("123", "Mejorposa"), ("124", "Vivariposa"),
    ("125", "Felisonte"), ("126", "Reversa"), ("127", "Reversada"), ("128", "Tricotom"),
    ("129", "Dádivo"), ("130", "Bolilete"), ("131", "Doblilete"), ("132", "Papá Rayo"),
    ("133", "Tío Infinito"), ("134", "Mamá Aura"), ("135", "Tita Corazón"), ("136", "Noguío"),
    ("137", "Topami"), ("138", "Algio"), ("139", "Agujeto"), ("140", "Machaka"),
    ("141", "Negatisquito"), ("142", "Deprisquito"), ("143", "Picorrón"), ("144", "Nomevén"),
    ("145", "Nostoy"), ("146", "Nul"), ("147", "Enciélago"), ("148", "Caseriélago"),
    ("149", "Ermiciélago"), ("150", "Suspicioni"), ("151", "Pataletoni"), ("152", "Contrarioni"),
    ("153", "Tengulecto"), ("154", "Tengullón"), ("155", "Negasus"), ("156", "Pifiasus"),
    ("157", "Timidiablo"), ("158", "Osademonio"), ("159", "Conde Caries"), ("160", "Avarqueroso"),
    ("161", "Diablés"), ("162", "Ejemtos"), ("163", "Erizlor"), ("164", "Cartepollo"),
    ("165", "Rafaz"), ("166", "Ayay"), ("167", "Horterraro"), ("168", "Alarción"),
    ("169", "Cantonio"), ("170", "Multiniche"), ("171", "Ser Bero"), ("172", "Goto"),
    ("173", "Sirimiri"), ("174", "Copo"), ("175", "Ventisquero"), ("176", "Coagulón"),
    ("177", "Reboca"), ("178", "Pilicajosa"), ("179", "Negatalia"), ("180", "Cuesco"),
    ("181", "Péditum"), ("182", "Graciosno"), ("183", "Hilarión"), ("184", "Arruñona"),
    ("185", "Belladona"), ("186", "Eterna"), ("187", "Insomna"), ("188", "Morfea"),
    ("189", "Noko"), ("190", "Florinoko"), ("191", "Pandanoko"), ("192", "Anjijila"),
    ("193", "Tenongrio"), ("194", "Urnaconda"), ("195", "Pezqueroso"), ("196", "Pezgativo"),
    ("197", "Pezquiciado"), ("198", "Draqui"), ("199", "Lord Dragón"), ("200", "Dragón Azur"),
    ("201", "Ido"), ("202", "Turdido"), ("203", "Pellurón"), ("204", "Pringurón"),
    ("205", "Boquirroto"), ("206", "Yopago"), ("207", "Charlatón"), ("208", "Tochaplátano"),
    ("209", "Mandícoro"), ("210", "Cinisierpe"), ("211", "Arfidio"), ("212", "Venocto"),
    ("213", "Venoctoscuro"), ("214", "Shogunyan"), ("215", "Komasura"), ("216", "Dandiniche"),
    ("217", "Abuflorido"), ("218", "Dorantúo"), ("219", "Zafinyan"), ("220", "Esmenyan"),
    ("221", "Rubinyan"), ("222", "Topanyan"), ("223", "Diamanyan"), ("224", "Babamandra"),
    ("225", "Termascino"), ("226", "Bergantín"), ("227", "Animanstruo"), ("228", "Fantasmurái"),
    ("229", "Tarantutor"), ("230", "Dr. Majarov"), ("231", "McKraken"), ("232", "McKraken"),
    ("233", "Duoleta"), ("234", "Cantaderna"), ("235", "Ojimandra"), ("236", "Jabalupo"),
    ("237", "Estigio VI"), ("238", "Clipso"), ("239", "Dr. Sintripas"), ("240", "Terrormadura"),
    ("241", "Calarrupto"), ("242", "Caldewok"), ("243", "Gargantúo"), ("244", "Cazamentires"),
    ("245", "Demoniorco"),
]


def build_valid_keys():
    keys = set()
    for num, name in MEDALLS:
        clean = name.split("(")[0].strip()
        keys.add(f"{num}_{clean}")
        if "(" in name:
            keys.add(f"{num}_{name.strip()}")
    return keys


VALID_KEYS = build_valid_keys()


def ask_lmstudio(image_b64: str) -> str:
    payload = {
        "model": MODEL,
        "max_tokens": MAX_TOKENS,
        "messages": [
            {
                "role": "user",
                "content": [
                    {"type": "text", "text": PROMPT},
                    {
                        "type": "image_url",
                        "image_url": {"url": f"data:image/png;base64,{image_b64}"},
                    },
                ],
            }
        ],
    }
    req = urllib.request.Request(
        LM_STUDIO_URL,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json", **({"Authorization": f"Bearer {LM_STUDIO_API_KEY}"} if LM_STUDIO_API_KEY else {})},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=TIMEOUT) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    return data["choices"][0]["message"]["content"]


def extract_key(answer: str):
    """Extrae el primer 'NUM_Nombre' valido de la respuesta del modelo."""
    if not answer:
        return None
    pattern = re.compile(
        r"(\d{3})\s*[\_ ]?\s*([A-Za-zÁÉÍÓÚÑáéíóúñü0-9\-]+(?:\s+[A-Za-zÁÉÍÓÚÑáéíóúñü0-9\-]+)*)"
    )
    m = pattern.search(answer)
    if not m:
        return None
    key = f"{int(m.group(1)):03d}_{m.group(2).strip()}"
    if key in VALID_KEYS:
        return key
    return None


def main() -> int:
    images_dir = Path(".")
    out_dir = Path("medallas_ordenadas")
    revisar_dir = out_dir / "revisar"

    images = sorted(
        [p for p in images_dir.glob("*.png") if p.is_file()],
        key=lambda p: p.name.lower(),
    )

    print(f"Imágenes .png encontradas: {len(images)}")
    out_dir.mkdir(exist_ok=True)
    revisar_dir.mkdir(parents=True, exist_ok=True)

    if not images:
        print("No se encontraron imágenes .png en la carpeta actual.")
        return 0

    ya_renombradas = set()
    procesadas = 0
    correctas = 0
    erroneas = 0

    for img in images:
        procesadas += 1
        print(f"[{procesadas}/{len(images)}] Procesando: {img.name}", flush=True)
        try:
            image_b64 = base64.b64encode(img.read_bytes()).decode("ascii")
            answer = ask_lmstudio(image_b64)
            respuesta = " ".join(answer.split())
            print(f"    Respuesta del modelo: {respuesta}", flush=True)
        except Exception as e:
            print(f"    ERROR: no se pudo contactar con LM Studio ({e}).", flush=True)
            shutil.copy2(img, revisar_dir / img.name)
            erroneas += 1
            continue

        key = extract_key(respuesta)
        destino = None
        if key and key not in ya_renombradas:
            ya_renombradas.add(key)
            destino = out_dir / f"{key}.png"
            correctas += 1
        else:
            destino = revisar_dir / img.name
            if key:
                print(f"    Nombre duplicado o repetido: {key}", flush=True)
            erroneas += 1

        shutil.copy2(img, destino)
        print(f"    -> Guardado en: {destino}", flush=True)

    print("\n--- Resumen ---")
    print(f"Imágenes procesadas: {procesadas}")
    print(f"Renombradas correctamente: {correctas}")
    print(f"Enviadas a revisar: {erroneas}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
