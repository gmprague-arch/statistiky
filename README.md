# Statistiky

Jednoduchý přehled návštěvnosti webů, chráněný heslem. Data se každé pondělí stáhnou z Google Analytics,
zašifrují a uloží do `data.enc.json`.

## Nastavení (Settings → Secrets and variables → Actions)

| Druh | Název | Obsah |
|---|---|---|
| Secret | `GA_KEY` | celý JSON klíč servisního účtu |
| Secret | `STATS_PASSWORD` | heslo ke stránce, aspoň 14 znaků |

## Výpadky

Období výpadku se zapisuje do `sites.json` k webu jako `"notes": [{"from": "RRRR-MM-DD", "to": "RRRR-MM-DD", "text": "…"}]`.
Stránka ho ukáže u webu a dny z tohoto období nezapočítává do průměru návštěv za den. Součty návštěv se nemění.

- ruskamodra.cz: 21. 5. – 18. 12. 2026, přechod ze starého webu na nový.

Seznam webů je v souboru `sites.json`:

```json
[{"domain": "ruskamodra.cz", "property": "123456789"}, {"domain": "salonmarse.cz"}]
```

Web bez `property` se zobrazí jako „Připravujeme“. Nikdy neukládejte klíč ani heslo do souborů v repozitáři.

## Návštěvy přes starou doménu

`"oldDomain": {"name": "ruskamodra.com", "mark": "z=com"}` u webu v `sites.json` přidá dlaždici s podílem návštěv,
které měly v adrese vstupní stránky `?z=com`. Značku přidává přesměrování (`.htaccess`) na staré doméně.
Dlaždice se ukáže až po první takové návštěvě.
