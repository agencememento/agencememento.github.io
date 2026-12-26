"""Lit la réponse de /me/accounts et affiche la clé de la page reliée à Instagram."""
import json, sys
try:
    d = json.load(sys.stdin).get("data", [])
    p = [x for x in d if x.get("instagram_business_account")]
    print(p[0]["access_token"] if p else "")
except Exception:
    print("")
