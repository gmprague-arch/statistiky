"""Stáhne denní návštěvnost z Google Analytics a uloží ji zašifrovanou do data.enc.json.

Nastavení (proměnné prostředí):
  GA_KEY          JSON klíč servisního účtu
  STATS_PASSWORD  heslo ke stránce

Seznam webů je v sites.json; web bez "property" se zobrazí jako zatím bez měření.
"""
import base64, datetime, json, os, pathlib

from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC

FILE = pathlib.Path(__file__).resolve().parent.parent / "data.enc.json"
ITERATIONS = 600_000


def key(password, salt, iterations):
    return PBKDF2HMAC(hashes.SHA256(), 32, salt, iterations).derive(password.encode())


def encrypt(data, password):
    salt, iv = os.urandom(16), os.urandom(12)
    sealed = AESGCM(key(password, salt, ITERATIONS)).encrypt(iv, json.dumps(data).encode(), None)
    enc = lambda b: base64.b64encode(b).decode()
    return {"iterations": ITERATIONS, "salt": enc(salt), "iv": enc(iv), "data": enc(sealed)}


def decrypt(box, password):
    dec = base64.b64decode
    k = key(password, dec(box["salt"]), box["iterations"])
    return json.loads(AESGCM(k).decrypt(dec(box["iv"]), dec(box["data"]), None))


def fetch(session, prop, until, mark=None):
    """Denní [návštěvy, zobrazení]; se značkou jen návštěvy, které ji měly v adrese vstupní stránky."""
    only = {"dimensionFilter": {"filter": {"fieldName": "landingPagePlusQueryString", "stringFilter": {"matchType": "CONTAINS", "value": mark}}}} if mark else {}
    response = session.post(
        f"https://analyticsdata.googleapis.com/v1beta/properties/{prop}:runReport",
        json={
            "dateRanges": [{"startDate": "2020-01-01", "endDate": until}],
            "dimensions": [{"name": "date"}],
            "metrics": [{"name": "sessions"}, {"name": "screenPageViews"}],
            "limit": 100000,
            **only,
        },
        timeout=60,
    )
    response.raise_for_status()
    days = {}
    for row in response.json().get("rows", []):
        d = row["dimensionValues"][0]["value"]
        days[f"{d[:4]}-{d[4:6]}-{d[6:]}"] = [int(m["value"]) for m in row["metricValues"]]
    return days


def main():
    from google.auth.transport.requests import AuthorizedSession
    from google.oauth2 import service_account

    password = os.environ["STATS_PASSWORD"]
    if len(password) < 14:
        raise SystemExit("STATS_PASSWORD musí mít aspoň 14 znaků (soubor s daty je veřejný).")
    creds = service_account.Credentials.from_service_account_info(
        json.loads(os.environ["GA_KEY"]),
        scopes=["https://www.googleapis.com/auth/analytics.readonly"],
    )
    session = AuthorizedSession(creds)
    # Starší data zůstávají v souboru, i kdyby je Google už nevracel.
    # Špatné heslo u existujícího souboru skript zastaví, aby se historie nepřepsala.
    old = decrypt(json.loads(FILE.read_text()), password) if FILE.exists() else {"sites": []}
    history = {s["domain"]: s["days"] for s in old["sites"]}
    marked = {s["domain"]: s.get("marked", {}) for s in old["sites"]}
    until = (datetime.date.today() - datetime.timedelta(days=1)).isoformat()
    sites = []
    for site in json.loads((FILE.parent / "sites.json").read_text()):
        days = history.get(site["domain"], {})
        if site.get("property"):
            days = {**days, **fetch(session, site["property"], until)}
        entry = {"domain": site["domain"], "days": days, "notes": site.get("notes", [])}
        old_domain = site.get("oldDomain")
        if old_domain and site.get("property"):
            found = fetch(session, site["property"], until, old_domain["mark"])
            entry["oldDomain"] = old_domain["name"]
            entry["marked"] = {**marked.get(site["domain"], {}), **{d: v[0] for d, v in found.items()}}
        sites.append(entry)
    FILE.write_text(json.dumps(encrypt({"until": until, "updated": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"), "sites": sites}, password)))
    print("Uloženo:", ", ".join(f'{s["domain"]} ({len(s["days"])} dní)' for s in sites))


if __name__ == "__main__":
    main()
