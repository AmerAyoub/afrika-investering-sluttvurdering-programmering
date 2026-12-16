"""Analyserer økonomiske indikatorer for afrikanske land med World Bank og FRED.

Brukeren velger analyseperiode og vekting. Resultatene rangeres etter
normaliserte indikatorer; endringsberegningene inngår ikke i scoren.
"""

import csv

import requests
import keyring
from abc import ABC, abstractmethod
from analysefunksjoner import (
    grupper_data,
    beregn_gjennomsnitt,
    normaliser,
    ranger_land,
    beregn_endring
)
import numpy as np

# Valider analyseperioden før API-forespørslene sendes.
while True:
    start_år = input("Oppgi startår: ")
    slutt_år = input("Oppgi sluttår: ")

    try:
        start_år = int(start_år)
        slutt_år = int(slutt_år)

        if start_år >= 2015 and slutt_år <= 2024 and start_år < slutt_år:
            break
        else:
            print("Oppgi årstall innenfor perioden 2015–2024. Startåret må være mindre enn sluttåret.")

    except ValueError:
        print("Vennligst oppgi gyldige heltall.")



# --------------------------------------------------
# 1. WORLD BANK API
# Henter økonomiske data for afrikanske land
# --------------------------------------------------

# Årlig BNP-vekst i prosent
bnp_vekst = "NY.GDP.MKTP.KD.ZG"

# BNP per innbygger i løpende amerikanske dollar
bnp_per_innbygger = "NY.GDP.PCAP.CD"

# Utenlandske direkteinvesteringer som prosent av BNP
fdi = "BX.KLT.DINV.WD.GD.ZS"

# Årlig inflasjon i prosent
inflasjon = "FP.CPI.TOTL.ZG"

# Gjenbrukes ved beregning av gjennomsnitt og endringer.
indikatorer_worldbank = [bnp_vekst, bnp_per_innbygger, fdi, inflasjon]

# Basis-URL for World Bank API
worldbank_base_url = "https://api.worldbank.org/v2/country/all/indicator/"

# URL for de fire indikatorene i perioden brukeren har valgt.
worldbank_url = (
    worldbank_base_url
    + bnp_vekst + ";"
    + bnp_per_innbygger + ";"
    + fdi + ";"
    + inflasjon
    + f"?source=2&date={start_år}:{slutt_år}&format=json&per_page=20000"
)


class ApiBase(ABC):
    """
    Abstrakt baseklasse for API-kommunikasjon.

    Inneholder en konkret metode, getrequest(), som sender
    HTTP-forespørsler og håndterer forespørselsfeil.

    Inneholder en abstrakt metode, getresults(), som må
    implementeres i underklassene.
    """

    def getrequest(self, url):
        """Sender en HTTP-forespørsel med 30 sekunders tidsavbrudd.

        Returnerer responsen ved HTTP-status 200, ellers None.
        """
        try:
            response = requests.get(url, timeout=30)
            if response.status_code == 200:
                return response
            else:
                print(f"Error: Received status code {response.status_code}")
                return None
        except requests.exceptions.RequestException:
            print("Error fetching data")

    @abstractmethod
    def getresults(self):
        """Definerer metoden som underklassene må implementere."""
        pass

class WorldBankApi(ApiBase):
    """Henter World Bank-data ved hjelp av den arvede forespørselsmetoden."""

    def getresults(self):
        """Dekoder JSON fra World Bank-URL-en, eller returnerer None ved forespørselsfeil."""
        response = self.getrequest(worldbank_url)
        if response is not None:
            data = response.json()
            return data

api = WorldBankApi()
data = api.getresults()

if data is None:
    print("Failed to fetch data from World Bank API")
    exit()
# --------------------------------------------------
# 2. FILTRERING AV AFRIKANSKE LAND
# Beholder bare data for afrikanske land
# --------------------------------------------------

afrikanske_land = [
    "DZA", "AGO", "BEN", "BWA", "BFA", "BDI",
    "CPV", "CMR", "CAF", "TCD", "COM", "COD",
    "COG", "CIV", "DJI", "EGY", "GNQ", "ERI",
    "SWZ", "ETH", "GAB", "GMB", "GHA", "GIN",
    "GNB", "KEN", "LSO", "LBR", "LBY", "MDG",
    "MWI", "MLI", "MRT", "MUS", "MAR", "MOZ",
    "NAM", "NER", "NGA", "RWA", "STP", "SEN",
    "SYC", "SLE", "SOM", "ZAF", "SSD", "SDN",
    "TZA", "TGO", "TUN", "UGA", "ZMB", "ZWE"
]

africa_data = []

class WorldBankData:
    """Representerer én observasjon fra World Bank API."""
    def __init__(self, record):
        """Henter landkode, indikator-ID, år og verdi fra responsen."""
        self.land = record["countryiso3code"]
        self.indikator = record["indicator"]["id"]
        self.år = record["date"]
        self.verdi = record["value"]

# World Bank-responsens andre element inneholder observasjonene.
for record in data[1]:
    if record["countryiso3code"] in afrikanske_land:
        objekt = WorldBankData(record)
        africa_data.append(objekt)

# --------------------------------------------------
# 3. GRUPPERING AV DATA
# Samler observasjonene etter land
# --------------------------------------------------

gruppert_data = grupper_data(africa_data)

# --------------------------------------------------
# 4. BEREGNING AV GJENNOMSNITT
# Beregner gjennomsnitt for hver indikator per land
# --------------------------------------------------

alle_gjennomsnitt = beregn_gjennomsnitt(gruppert_data, indikatorer_worldbank)

# --------------------------------------------------
# 5. ENDRING MELLOM VALGTE ÅR
# Beregner forskjellen mellom sluttåret og startåret
# --------------------------------------------------

alle_endringer = beregn_endring(gruppert_data, start_år, slutt_år, indikatorer_worldbank)


# Samler gjennomsnitt og endring i én dictionary
resultater = {}

for land in gruppert_data:

    resultater[land] = {
        "gjennomsnitt": alle_gjennomsnitt[land],
        "endring": alle_endringer[land]
    }

# --------------------------------------------------
# 6. NORMALISERING
# Gjør indikatorene sammenlignbare med score fra 0 til 1
# --------------------------------------------------

# ---------- BNP-VEKST ----------

bnp_score = normaliser(alle_gjennomsnitt, bnp_vekst)

# ---------- BNP PER INNBYGGER ----------

bnp_per_innbygger_score = normaliser(alle_gjennomsnitt, bnp_per_innbygger)

# ---------- FDI ----------

fdi_score = normaliser(alle_gjennomsnitt, fdi)

# ---------- INFLASJON ----------

inflasjon_score = normaliser(alle_gjennomsnitt, inflasjon)

# --------------------------------------------------
# 7. SAMLER ALLE NORMALISERTE SCORER
# --------------------------------------------------

samlede_score = {}

for land in alle_gjennomsnitt:

    # Landet tas bare med hvis alle fire scorer finnes
    if (
        land in bnp_score
        and land in bnp_per_innbygger_score
        and land in fdi_score
        and land in inflasjon_score
    ):

        samlede_score[land] = {
            "bnp_score": bnp_score[land],
            "bnp_per_innbygger_score":
                bnp_per_innbygger_score[land],
            "fdi_score": fdi_score[land],
            "inflasjon_score": inflasjon_score[land]
        }

# --------------------------------------------------
# 8. BEREGNER ÉN SAMLET SCORE PER LAND
# --------------------------------------------------

samlet_score = {}

for land in samlede_score:

    if len(samlede_score[land]) == 4:

        bnp = samlede_score[land]["bnp_score"]

        bnp_innbygger = (
            samlede_score[land]["bnp_per_innbygger_score"]
        )

        fdi_1 = samlede_score[land]["fdi_score"]

        inflasjon_1 = samlede_score[land]["inflasjon_score"]

        # Gjennomsnitt av de fire normaliserte scorene
        score = (
            bnp
            + bnp_innbygger
            + fdi_1
            + inflasjon_1
        ) / 4

        samlet_score[land] = score

    else:
        print(
            land,
            "mangler en eller flere scorer"
        )

# --------------------------------------------------
# 9. VELGER TOPP 10 LAND
# Finner landet med høyest score én etter én
# --------------------------------------------------

topp_10 = ranger_land(samlet_score, 10)

# --------------------------------------------------
# 10. HENTER ISO3-KODENE TIL TOPP 10
# --------------------------------------------------

topp_10_iso3 = []

for land in topp_10:

    # land[0] er ISO3-koden
    # land[1] er samlet score
    topp_10_iso3.append(
        land[0]
    )

# --------------------------------------------------
# 11. FRED API
# Bruker resultatet fra World Bank-analysen
# --------------------------------------------------

# Henter FRED API-nøkkelen fra Windows keyring.
# Selve API-nøkkelen skal ikke ligge i denne filen.
fred_api_key = keyring.get_password(
    "fred",
    "api_key"
)

if fred_api_key is None:
    print("FRED API-nøkkel mangler")
    exit()

# Indikatorene som skal undersøkes i FRED
indikatorer_fred = [
    "ungdomsledighet",
    "reer",
    "offentlig_gjeld"
]

# Kobler hvert land og hver indikator
# til riktig FRED series_id
# None markerer at en serie-ID ikke er tilgjengelig i oppsettet.
fred_serier = {

    "SYC": {
        "ungdomsledighet": None,
        "reer": "SYCEREERIX",
        "offentlig_gjeld": "SYCGGXWDGG01GDPPT"
    },

    "MOZ": {
        "ungdomsledighet": "SLUEM1524ZSMOZ",
        "reer": "MOZEREERIX",
        "offentlig_gjeld": "MOZGGXWDGG01GDPPT"
    },

    "MUS": {
        "ungdomsledighet": "SLUEM1524ZSMUS",
        "reer": "MUSEREERIX",
        "offentlig_gjeld": "MUSGGXWDGG01GDPPT"
    },

    "DJI": {
        "ungdomsledighet": "SLUEM1524ZSDJI",
        "reer": None,
        "offentlig_gjeld": "DJIGGDGDPGDPPT"
    },

    "SEN": {
        "ungdomsledighet": "SLUEM1524ZSSEN",
        "reer": "SENEREERIX",
        "offentlig_gjeld": "SENGGXWDGG01GDPPT"
    },

    "CPV": {
        "ungdomsledighet": "SLUEM1524ZSCPV",
        "reer": "CPVEREERIX",
        "offentlig_gjeld": "CPVGGXWDGG01GDPPT"
    },

    "MRT": {
        "ungdomsledighet": "SLUEM1524ZSMRT",
        "reer": None,
        "offentlig_gjeld": "MRTGGDGDPGDPPT"
    },

    "LBY": {
        "ungdomsledighet": "SLUEM1524ZSLBY",
        "reer": None,
        "offentlig_gjeld": "LBYGGDGDPGDPPT"
    },

    "BWA": {
        "ungdomsledighet": "SLUEM1524ZSBWA",
        "reer": "BWAEREERIX",
        "offentlig_gjeld": "BWAGGXWDGG01GDPPT"
    },

    "GAB": {
        "ungdomsledighet": "SLUEM1524ZSGAB",
        "reer": "GABEREERIX",
        "offentlig_gjeld": "GABGGXWDGG01GDPPT"
    },

    "NAM": {
        "ungdomsledighet": "SLUEM1524ZSNAM",
        "reer": "NAMEREERIX",
        "offentlig_gjeld": "NAMGGXWDGG01GDPPT"
    },

    "GMB": {
        "ungdomsledighet": "SLUEM1524ZSGMB",
        "reer": "GMBEREERIX",
        "offentlig_gjeld": "GMBGGXWDGG01GDPPT"
    },

    "GIN": {
        "ungdomsledighet": "SLUEM1524ZSGIN",
        "reer": "GINEREERIX",
        "offentlig_gjeld": "GINGGXWDGG01GDPPT"
    },

    "CIV": {
        "ungdomsledighet": "SLUEM1524ZSCIV",
        "reer": "CIVEREERIX",
        "offentlig_gjeld": "CIVGGXWDGG01GDPPT"
    },

    "STP": {
        "ungdomsledighet": "SLUEM1524ZSSTP",
        "reer": "STPEREERIX",
        "offentlig_gjeld": "STPGGXWDGG01GDPPT"
    },

    "NER": {
        "ungdomsledighet": "SLUEM1524ZSNER",
        "reer": None,
        "offentlig_gjeld": None
    },

    "RWA": {
        "ungdomsledighet": "SLUEM1524ZSRWA",
        "reer": "RWAEREERIX",
        "offentlig_gjeld": "RWAGGXWDGG01GDPPT"
    },

    "ETH": {
        "ungdomsledighet": "SLUEM1524ZSETH",
        "reer": "ETHEREERIX",
        "offentlig_gjeld": "ETHGGXWDGG01GDPPT"
    },

    "ZAF": {
        "ungdomsledighet": "SLUEM1524ZSZAF",
        "reer": "ZAFEREERIX",
        "offentlig_gjeld": "ZAFGGXWDGG01GDPPT"
    },

    "UGA": {
        "ungdomsledighet": "SLUEM1524ZSUGA",
        "reer": "UGAEREERIX",
        "offentlig_gjeld": "UGAGGXWDGG01GDPPT"
    }
}

# FRED bruker fullstendige datoer i stedet for bare årstall.
start_date = f"{start_år}-01-01"
slutt_date = f"{slutt_år}-12-31"

# Basis-URL for FRED.
# series/observations brukes for å hente selve datapunktene.
fred_url_base = (
    "https://api.stlouisfed.org/fred/series/observations"

)

file_type = "json"

# --------------------------------------------------
# 12. HENTER OG LAGRER FRED-DATA
# --------------------------------------------------

fred_objekter = []

class FredApi(ApiBase):
    """Henter FRED-data ved hjelp av den arvede forespørselsmetoden."""
    def getresults(self, url_fred):
        """Henter og dekoder JSON fra den angitte FRED-URL-en.

        Returnerer Python-data ved vellykket forespørsel, ellers None.
        """
        response_fred = self.getrequest(url_fred)

        if response_fred is not None:
            data_fred = response_fred.json()
            return (data_fred)
        else:
            return None

fred_api = FredApi()


class FredData:
    """Representerer én numerisk FRED-observasjon med dato og år."""
    def __init__(self, land, indikator, dato, verdi,):
        """Lagrer observasjonen og utleder årstallet fra datoen."""
        self.land = land
        self.indikator = indikator
        self.dato = dato
        self.verdi = verdi
        self.år = dato[0:4]

# Går gjennom inntil ti land fra World Bank-rangeringen.
for land in topp_10_iso3:

    if land in fred_serier:

        for indikator in indikatorer_fred:

            # Henter riktig series_id
            serie_id = fred_serier[land][indikator]

            # Henter bare data hvis series_id finnes
            if serie_id is not None:

                url_fred = (
                    fred_url_base
                    + "?series_id=" + serie_id
                    + "&api_key=" + fred_api_key
                    + "&file_type=" + file_type
                    + "&observation_start=" + start_date
                    + "&observation_end=" + slutt_date
                )

                # Henter og dekoder FRED-responsen.
                data_fred = fred_api.getresults(url_fred)

                if data_fred is not None:
                    for record in data_fred["observations"]:
                        dato = record["date"]
                        verdi = record["value"]

                        # FRED bruker punktum som markør for manglende verdi.
                        if verdi != ".":
                            verdi = float(record["value"])
                            fred_data_objekt = FredData(land, indikator, dato, verdi)
                            fred_objekter.append(fred_data_objekt)

                else:
                    print("Feil ved henting av data for", land, indikator)


            else:
                print(
                    land,
                    indikator,
                    "mangler serie_id"
                )


    else:
        print(f"{land} mangler FRED-serier og blir ikke analysert videre.")


# Kontrollerer duplikater basert på kombinasjonen av land, indikator og år.
# Kontrollen identifiserer duplikater uten å endre datagrunnlaget.

kontroll = []
for objekt in fred_objekter:
    nøkkel = (objekt.land, objekt.indikator, objekt.år)

    if nøkkel in kontroll:
        print("Duplikat:", nøkkel)

    else:
        kontroll.append(nøkkel)

print("Antall observasjoner:", len(fred_objekter))
print("Antall unike observasjoner:", len(kontroll))
# --------------------------------------------------
# 13. GRUPPERING AV FRED-DATA
# --------------------------------------------------

fred_gruppert_data = grupper_data(fred_objekter)

# --------------------------------------------------
# 14. GJENNOMSNITT FOR FRED-INDIKATORER
# --------------------------------------------------

fred_alle_gjennomsnitt = beregn_gjennomsnitt(fred_gruppert_data, indikatorer_fred)

# --------------------------------------------------
# 15. ENDRING MELLOM VALGTE ÅR (FRED)
# --------------------------------------------------

fred_alle_endringer = beregn_endring(fred_gruppert_data, start_år, slutt_år, indikatorer_fred)


# --------------------------------------------------
# 16. SAMLER FRED-RESULTATER
# --------------------------------------------------
fred_resultater = {}

for land in fred_gruppert_data:

    fred_resultater[land] = {
        "gjennomsnitt": fred_alle_gjennomsnitt[land],
        "endring": fred_alle_endringer[land]
    }


# --------------------------------------------------
# 17. NORMALISERING AV FRED-INDIKATORER
# --------------------------------------------------

# ---------- UNGDOMSLEDIGHET ----------

ungdomsledighet_score = normaliser(fred_alle_gjennomsnitt, "ungdomsledighet")

# ---------- OFFENTLIG GJELD ----------

offentlig_gjeld_score = normaliser(fred_alle_gjennomsnitt, "offentlig_gjeld")

# ---------- REER: STANDARDAVVIK OG NORMALISERING ----------

# Lavere variasjon i REER gir høyere score i modellen.
fred_reer_standardavvik = {}

for land in fred_alle_gjennomsnitt:
    if "reer" in fred_alle_gjennomsnitt[land]:
        verdier = []

        # Samler gyldige REER-verdier for hvert land.
        for objekt in fred_gruppert_data[land]:
            if objekt.indikator == "reer" and objekt.verdi is not None:
                verdier.append(objekt.verdi)

        # Beregner populasjonsstandardavvik med NumPy.
        if len(verdier) > 0:
            fred_reer_standardavvik[land] = float(np.std(verdier))

# Tilpasser standardavvikene til normaliseringsfunksjonens nestede dictionary.
reer_data = {}

for land, verdi in fred_reer_standardavvik.items():
    reer_data[land] = {"reer": verdi}

# Normaliserer standardavvikene til scorer mellom 0 og 1.
reer_score = normaliser(reer_data, "reer")

# --------------------------------------------------
# 18. SAMLER NORMALISERTE FRED-SCORER
# --------------------------------------------------
# Bare land med score for alle tre FRED-indikatorer tas med videre.
fred_samlede_score = {}

for land in topp_10_iso3:
    if (
        land in ungdomsledighet_score
        and land in offentlig_gjeld_score
        and land in reer_score
    ):

        fred_samlede_score[land] = {
            "ungdomsledighet_score": ungdomsledighet_score[land],
            "offentlig_gjeld_score": offentlig_gjeld_score[land],
            "reer_score": reer_score[land]
        }

# --------------------------------------------------
# 19. BEREGNER SAMLET FRED-SCORE
# --------------------------------------------------

# De tre FRED-indikatorene vektes likt.
fred_samlet_score = {}

for land, indikator_score in fred_samlede_score.items():

    # Inkluderer kun land med score for alle tre indikatorene.
    if len(indikator_score) == 3:

        # Samler de normaliserte indikatorverdiene i en liste.
        verdier = [
            indikator_score["ungdomsledighet_score"],
            indikator_score["offentlig_gjeld_score"],
            indikator_score["reer_score"]
        ]

        # Beregner gjennomsnittlig score med NumPy.
        fred_samlet_score[land] = float(np.mean(verdier))

# --------------------------------------------------
# 20. KOMBINERER WORLD BANK-SCORE OG FRED-SCORE
# --------------------------------------------------
while True:
    worldbank_prosent = input("oppgi prosentandel for World Bank (større enn 0 og mindre enn 100): ")

    try:
        worldbank_prosent = float(worldbank_prosent)
        if 0 < worldbank_prosent < 100:
            break
        else:
            print("Vennligst oppgi et tall større enn 0 og mindre enn 100.")

    except ValueError:
        print("Vennligst oppgi et gyldig tall.")

# Vektene summerer seg til 1 og bestemmes av brukerens prosentvalg.
worldbank_vekt = worldbank_prosent / 100
fred_vekt = 1 - worldbank_vekt

# Kombinerer API-scorene for land med tilgjengelig samlet FRED-score.
endelig_score = {}

for land, score in fred_samlet_score.items():
    endelig_score[land] = fred_vekt * score + worldbank_vekt * samlet_score[land]

# --------------------------------------------------
# 21. ENDELIG RANGERING
# --------------------------------------------------

endelig_rangering = ranger_land(endelig_score, len(endelig_score))


# --------------------------------------------------
# 22. INVESTERINGSANBEFALING
# --------------------------------------------------
# Første tuppel i rangeringen inneholder landet med høyest modellscore.
if len(endelig_rangering) == 0:
    print("Ingen land å anbefale: Ingen land har score for begge API-ene.")
    exit()

else:
    anbefalt_land = endelig_rangering[0][0]
    anbefalt_score = endelig_rangering[0][1]

# --------------------------------------------------
# 23. PRESENTERER RESULTATENE
# --------------------------------------------------
# ISO3-kodene beholdes slik at alle land kan vises uten en ekstra navneliste.
print("\n" + "=" * 66)
print("INVESTERINGSANALYSE – AFRIKA")
print("=" * 66)
print(f"Analyseperiode: {start_år}–{slutt_år}")
print(f"World Bank-vekt: {worldbank_prosent} %")
print(f"FRED-vekt: {fred_vekt * 100} %")
print(f"Land i World Bank-utvalget: {len(topp_10)}")
print(f"Land med samlet score fra begge API-er: {len(endelig_rangering)}")
print("\nENDELIG RANGERING")
print("Nr.   Land (ISO3)   World Bank   FRED      Samlet")
print("-" * 50)

for nr, (land, score) in enumerate(endelig_rangering, start=1):
    print(f"{nr}     {land}           {round(samlet_score[land], 4)}       {round(fred_samlet_score[land], 4)}    {round(score, 4)}")

print("-" * 58)
print(f"Anbefalt land (ISO3): {anbefalt_land}")
print(f"Anbefalt score: {anbefalt_score:.4f}")
print("Anbefalingen er basert på modellens indikatorer, ikke en fullstendig investeringsvurdering.")

# --------------------------------------------------
# 24. EKSPORTERER RESULTATENE TIL CSV
# --------------------------------------------------
# Semikolon brukes som skilletegn i CSV-filen.
# Desimaltall eksporteres med desimalpunktum.
# UTF-8 med BOM bidrar til riktig visning av norske tegn.
filnavn = "investeringsresultater.csv"

try:
    with open(filnavn, "w", newline="", encoding="utf-8-sig") as fil:
        skriver = csv.writer(fil, delimiter=";")

        skriver.writerow([
            "Rangering",
            "Land (ISO3)",
            "World Bank-score",
            "FRED-score",
            "Endelig score",
            "Startår",
            "Sluttår",
            "World Bank-vekt (%)",
            "FRED-vekt (%)",
            "Endring BNP-vekst (prosentpoeng)",
            "Endring BNP per innbygger (USD)",
            "Endring FDI (prosentpoeng)",
            "Endring inflasjon (prosentpoeng)",
            "Endring ungdomsledighet (prosentpoeng)",
            "Endring offentlig gjeld (prosentpoeng)",
            "Endring REER (indekspoeng)"
        ])

        for nr, (land, score) in enumerate(endelig_rangering, start=1):

            wb_endringer = resultater[land]["endring"]
            fred_endringer = fred_resultater[land]["endring"]

            endringsverdier = []

            for indikator in indikatorer_worldbank:
                verdi = wb_endringer.get(indikator)

                if verdi is not None:
                    endringsverdier.append(round(verdi, 4))
                else:
                    endringsverdier.append("")

            for indikator in ["ungdomsledighet", "offentlig_gjeld", "reer"]:
                verdi = fred_endringer.get(indikator)

                if verdi is not None:
                    endringsverdier.append(round(verdi, 4))
                else:
                    endringsverdier.append("")

            skriver.writerow([
                nr,
                land,
                round(samlet_score[land], 4),
                round(fred_samlet_score[land], 4),
                round(score, 4),
                start_år,
                slutt_år,
                worldbank_prosent,
                round(fred_vekt * 100, 4)
            ] + endringsverdier)

    print(f"\nResultatene er lagret i {filnavn}.")

except OSError:
    print(f"Kunne ikke lagre {filnavn}. Kontroller tilgang og om filen er åpen i Excel.")
