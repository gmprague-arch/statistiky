# Statistiky

Jednoduchý přehled návštěvnosti webů, chráněný heslem. Data se každé pondělí stáhnou z Google Analytics,
zašifrují a uloží do `data.enc.json`.

## Nastavení (Settings → Secrets and variables → Actions)

| Druh | Název | Obsah |
|---|---|---|
| Secret | `GA_KEY` | celý JSON klíč servisního účtu |
| Secret | `STATS_PASSWORD` | heslo ke stránce, aspoň 14 znaků |
| Variable | `SITES` | seznam webů, viz níže |

```json
[{"domain": "ruskamodra.cz", "property": "123456789"}, {"domain": "salonmarse.cz"}]
```

Web bez `property` se zobrazí jako „Připravujeme“. Nikdy neukládejte klíč ani heslo do souborů v repozitáři.
