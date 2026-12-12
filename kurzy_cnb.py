import requests


def nacti_kurzy_vsechny_meny_cnb(okno_dni=90, neutralni_pasmo_pct=0.5):
    """
    Stáhne aktuální denní i historické kurzy všech měn přes oficiální REST API ČNB
    (formát JSON), spočítá 90denní klouzavý průměr a procentuální odchylku.
    Vrací slovník {kod_meny: {...}}.
    """
    base_url = "https://api.cnb.cz/cnbapi/exrates"
    hlavicky = {
        "Accept": "application/json",
        "User-Agent": "Mozilla/5.0 (Python-Projekt-Prehled)",
    }

    # Použití Session zrychlí komunikaci (znovupoužije jedno zabezpečené spojení)
    with requests.Session() as session:
        session.headers.update(hlavicky)

        # 1. Stažení aktuálního denního kurzovního lístku
        resp_denni = session.get(f"{base_url}/daily", params={"lang": "CZ"}, timeout=15)
        resp_denni.raise_for_status()
        denni_rates = resp_denni.json().get("rates", [])

        if not denni_rates:
            return {}

        # Zjištění data platnosti (API vrací formát YYYY-MM-DD, převedeme na DD.MM.RRRR)
        valid_for = denni_rates[0].get("validFor", "")
        casti_data = valid_for.split("-")
        if len(casti_data) == 3:
            rok = casti_data[0]
            datum_kurzu = f"{casti_data[2]}.{casti_data[1]}.{casti_data[0]}"
        else:
            rok = "2026"
            datum_kurzu = valid_for or "neznámé"

        # 2. Stažení historických denních kurzů za předchozí a aktuální rok
        historie_podle_meny = {}
        for r in (str(int(rok) - 1), rok):
            resp_rok = session.get(f"{base_url}/daily-year", params={"year": r}, timeout=20)
            if resp_rok.status_code != 200:
                continue

            for polozka in resp_rok.json().get("rates", []):
                kod_h = polozka.get("currencyCode")
                mnoz_h = float(polozka.get("amount") or 1)
                kurz_h = polozka.get("rate")
                datum_h = polozka.get("validFor", "")

                if kod_h and kurz_h is not None:
                    historie_podle_meny.setdefault(kod_h, []).append(
                        (datum_h, float(kurz_h) / mnoz_h)
                    )

    # 3. Výpočet 90denního průměru a odchylky pro každou měnu
    vysledky = {}

    for polozka in denni_rates:
        kod = polozka.get("currencyCode", "").strip()
        if not kod:
            continue

        zeme = polozka.get("country", "").strip()
        mena_nazev = polozka.get("currency", "").strip()
        mnozstvi = float(polozka.get("amount") or 1)
        kurz_raw = float(polozka.get("rate", 0.0))
        aktualni_kurz = kurz_raw / mnozstvi

        # Seřadíme historii chronologicky podle data (YYYY-MM-DD)
        zaznamy_meny = sorted(historie_podle_meny.get(kod, []), key=lambda x: x[0])

        # Pojistka: pokud aktuální den ještě není v ročním výpisu, doplníme ho
        if valid_for and not any(d == valid_for for d, _ in zaznamy_meny):
            zaznamy_meny.append((valid_for, aktualni_kurz))

        historie = [k for _, k in zaznamy_meny]

        posledni_okno = historie[-okno_dni:] if historie else [aktualni_kurz]
        ma90 = sum(posledni_okno) / len(posledni_okno)
        odchylka_pct = ((aktualni_kurz - ma90) / ma90) * 100

        if odchylka_pct > neutralni_pasmo_pct:
            export_stav = "Výhodnější 😊"
            import_stav = "Nevýhodnější 😞"
            souhrn = f"Výhoda pro exportéry ({odchylka_pct:+.2f} % nad MA{okno_dni})"
        elif odchylka_pct < -neutralni_pasmo_pct:
            export_stav = "Nevýhodnější 😞"
            import_stav = "Výhodnější 😊"
            souhrn = f"Výhoda pro importéry ({odchylka_pct:+.2f} % pod MA{okno_dni})"
        else:
            export_stav = "Neutrální 😐"
            import_stav = "Neutrální 😐"
            souhrn = f"Neutrální pásmo (±{neutralni_pasmo_pct} % kolem MA{okno_dni})"

        vysledky[kod] = {
            "kod": kod,
            "nazev": mena_nazev,
            "zeme": zeme,
            "datum": datum_kurzu,
            "aktualni_kurz": round(aktualni_kurz, 3),
            "ma90": round(ma90, 3),
            "odchylka_pct": round(odchylka_pct, 2),
            "export_stav": export_stav,
            "import_stav": import_stav,
            "souhrn": souhrn,
        }

    return vysledky


def ziskej_odchylku_kurzu_cnb(mena="EUR", okno_dni=90, neutralni_pasmo_pct=0.5):
    """
    Vrátí informace o vybrané měně ve stejném formátu jako dříve.
    """
    try:
        vsechny_meny = nacti_kurzy_vsechny_meny_cnb(okno_dni=okno_dni, neutralni_pasmo_pct=neutralni_pasmo_pct)
        if mena not in vsechny_meny:
            print(f"Měna {mena} nebyla v denním kurzu ČNB nalezena.")
            return None
        info = vsechny_meny[mena]
        return {
            "mena": info["kod"],
            "datum": info["datum"],
            "aktualni_kurz": info["aktualni_kurz"],
            "klouzavy_prumer": info["ma90"],
            "odchylka_pct": info["odchylka_pct"],
            "vyhodnost": info["souhrn"],
        }
    except Exception as e:
        print(f"Chyba při načítání kurzu ČNB: {e}")
        return None
