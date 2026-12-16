# Investering i Afrika – Python-basert analyse av økonomiske indikatorer

Sluttvurdering i programmering | Dataanalytiker, Fagskolen Viken | Høst 2026

## 1. Prosjektformål og begrunnelse

Formålet med prosjektet er å undersøke hvilke afrikanske
land som kan være attraktive for investeringer, basert
på utvalgte økonomiske indikatorer.

Programmet henter data fra World Bank og FRED, gjennomfører
beregninger og rangerer landene ut fra en samlet score.

Målgruppen er personer som ønsker å sammenligne økonomiske
forhold i afrikanske land ved hjelp av data.

Anbefalingen er basert på indikatorene i modellen og er
ikke en fullstendig investeringsvurdering.


## 2. Prosjektoversikt

Programmet kjøres i terminalen. Brukeren velger:

- Startår og sluttår innenfor perioden 2015–2024.
- Startåret må være mindre enn sluttåret.
- World Bank-vekt mellom 0 og 100 prosent,
  uten å inkludere 0 og 100.
- FRED får den resterende vekten.

### Arbeidsflyt

1. Henter fire økonomiske indikatorer fra World Bank
   for 54 afrikanske land.
2. Oppretter objekter, grupperer data per land og
   beregner gjennomsnitt og endringer.
3. Normaliserer indikatorverdiene, beregner World Bank-score
   og velger opptil ti av de høyest rangerte landene.
4. Henter tilgjengelige FRED-data for de utvalgte landene.
5. Oppretter FRED-objekter og beregner gjennomsnitt,
   endringer og standardavvik for REER.
6. Normaliserer FRED-indikatorene og beregner samlet
   FRED-score for land med alle tre indikatorene.
7. Kombinerer World Bank-score og FRED-score
   basert på brukerens valgte vekter.
8. Presenterer rangeringen, anbefaler et land og
   lagrer resultatene i en CSV-fil.

### Filstruktur

```text
prosjektmappe/
├── afrika_investering.py
├── analysefunksjoner.py
├── requirements.txt
├── README.md
├── .gitignore
└── investeringsresultater.csv
```

| Fil | Beskrivelse |
|---|---|
| `afrika_investering.py` | Hovedprogram med klasser, API-kommunikasjon og analyse. |
| `analysefunksjoner.py` | Gjenbrukbare funksjoner for beregning og rangering. |
| `requirements.txt` | Biblioteker og versjoner som brukes i prosjektet. |
| `README.md` | Dokumentasjon av prosjektet. |
| `.gitignore` | Filer og mapper som Git skal ignorere. |
| `investeringsresultater.csv` | Resultater fra investeringsanalysen. |

Filen `.gitignore` inneholder følgende:

```gitignore
.venv/
__pycache__/
*.pyc
.env
```

API-nøkkelen lagres med Keyring og skal ikke lastes opp
til GitHub.

### Objektorientert programmering

Prosjektet bruker objektorientert programmering for å
organisere API-kommunikasjon og data.

| Klasse | Formål |
|---|---|
| `ApiBase` | Abstrakt baseklasse med felles metode for API-kommunikasjon. |
| `WorldBankApi` | Henter data fra World Bank. |
| `FredApi` | Henter data fra FRED. |
| `WorldBankData` | Representerer en observasjon fra World Bank. |
| `FredData` | Representerer en observasjon fra FRED. |

`WorldBankApi` og `FredApi` arver fra `ApiBase`.

Begge klassene bruker den felles metoden `getrequest()`
og har sin egen implementasjon av `getresults()`.

Dataklassene `WorldBankData` og `FredData` har felles
attributter for land, indikator, år og verdi.

`FredData` har også attributtet dato.

Dette gjør det mulig å bruke de samme beregningsfunksjonene
på data fra begge API-ene.

### Gjenbrukbare funksjoner

Analysefunksjonene er samlet i en egen Python-modul
for å gjøre koden mer oversiktlig og gjenbrukbar.

| Funksjon | Input | Output |
|---|---|---|
| `grupper_data()` | Liste med objekter | Dictionary med land og objektlister |
| `beregn_gjennomsnitt()` | Grupperte data og indikatorer | Nestet dictionary med gjennomsnitt |
| `beregn_endring()` | Grupperte data, årstall og indikatorer | Nestet dictionary med endringer |
| `normaliser()` | Nestet dictionary og indikator | Dictionary med normaliserte scorer |
| `ranger_land()` | Dictionary med scorer og antall land | Liste med tupler med land og score |

### Beregningsmodell

#### Gjennomsnitt

Gjennomsnitt beregnes ved å summere gyldige observasjoner
og dele summen på antall observasjoner.

`Gjennomsnitt = sum av verdier / antall verdier`

Manglende verdier ignoreres.

#### Endring

Endring beregnes som forskjellen mellom verdien i sluttåret
og verdien i startåret.

`Endring = sluttverdi - startverdi`

Dersom en av verdiene mangler, beregnes ikke endringen.

Endringene eksporteres til CSV-filen for videre analyse
av den økonomiske utviklingen, men inngår ikke i rangeringen.

#### Normalisering

Normalisering brukes for å gjøre indikatorer med ulike
måleenheter sammenlignbare.

Alle indikatorverdier omregnes til scorer mellom 0 og 1.

Vanlig normalisering:

`(verdi - min) / (max - min)`

Omvendt normalisering:

`(max - verdi) / (max - min)`

Omvendt normalisering brukes for indikatorer der lavere
verdier gir høyere score:

- Inflasjon
- Ungdomsledighet
- Offentlig gjeld
- Standardavvik for REER

Dersom minimum og maksimum er like, får landene en
nøytral score på 0,5.

Dersom det ikke finnes gyldige verdier, returnerer
funksjonen en tom dictionary.

#### Standardavvik

Standardavvik brukes for å undersøke hvor mye REER
varierer i analyseperioden.

Beregningen utføres med NumPy:

```python
float(np.std(verdier))
```

Funksjonen beregner populasjonsstandardavvik.

Lavere standardavvik gir høyere score i modellen.

#### Samlet World Bank-score

World Bank-score beregnes som gjennomsnittet av
de fire normaliserte indikatorscorene.

Alle fire indikatorene vektes likt.

#### Samlet FRED-score

FRED-score beregnes som gjennomsnittet av
de tre normaliserte indikatorscorene ved hjelp av NumPy:

```python
float(np.mean(verdier))
```

Alle tre indikatorene vektes likt.

#### Endelig score

Den endelige scoren beregnes ved å kombinere
World Bank-score og FRED-score med brukerens vekter.

`Endelig score = World Bank-vekt * World Bank-score + FRED-vekt * FRED-score`

Landene rangeres etter endelig score.

Landet med høyest score blir anbefalt av modellen.
Scorene brukes til å sammenligne landene og representerer
ikke sannsynlighet for avkastning.


## 3. Beskrivelse av brukte API-er

### World Bank API

World Bank API gir tilgang til økonomiske data
fra ulike land og krever ikke API-nøkkel.

Prosjektet bruker data fra World Development Indicators
med kilde-ID 2.

| Indikator | Indikatorkode | Ønsket verdi i modellen |
|---|---|---|
| Årlig BNP-vekst (%) | `NY.GDP.MKTP.KD.ZG` | Høy |
| BNP per innbygger (USD) | `NY.GDP.PCAP.CD` | Høy |
| Utenlandske direkteinvesteringer (% av BNP) | `BX.KLT.DINV.WD.GD.ZS` | Høy |
| Årlig inflasjon (%) | `FP.CPI.TOTL.ZG` | Lav |

Offisiell dokumentasjon:

[World Bank API](https://datahelpdesk.worldbank.org/knowledgebase/articles/889392)

### FRED API

FRED står for Federal Reserve Economic Data og gir
tilgang til økonomiske data og tidsserier.

FRED krever API-nøkkel. Programmet bruker
endepunktet `series/observations` for å hente observasjoner.

| Indikator | Ønsket verdi i modellen |
|---|---|
| Ungdomsledighet | Lav |
| Offentlig gjeld | Lav |
| Standardavvik for real effektiv valutakurs (REER) | Lav |

FRED bruker en egen serie-ID for hver tidsserie.

Serie-ID-ene er organisert i en nestet dictionary
med landkoder og indikatorer.

Dictionaryen inneholder serieoppsett for 20 land.
Programmet henter tilgjengelige serier for opptil ti land
fra World Bank-rangeringen.

Eksempel på serie-ID-er for Botswana:

| Indikator | Serie-ID |
|---|---|
| Ungdomsledighet | `SLUEM1524ZSBWA` |
| Offentlig gjeld | `BWAGGXWDGG01GDPPT` |
| REER | `BWAEREERIX` |

Ikke alle land har tilgjengelige data for alle indikatorene,
og ikke alle registrerte serier er testet.

Offisiell dokumentasjon:

[FRED API](https://fred.stlouisfed.org/docs/api/fred/)


## 4. Instruksjoner for API-nøkkelanskaffelse

World Bank krever ikke API-nøkkel.

For å bruke FRED API må brukeren:

1. Opprette eller logge inn på en konto hos
   [FRED](https://fred.stlouisfed.org/).
2. Opprette en API-nøkkel på
   [FRED API Keys](https://fred.stlouisfed.org/docs/api/api_key.html).
3. Installere bibliotekene som er beskrevet i punkt 7 og 8.
4. Lagre API-nøkkelen ved hjelp av Keyring.

Aktiver det virtuelle miljøet og kjør følgende kommando:

```bash
python -c "import keyring, getpass; keyring.set_password('fred', 'api_key', getpass.getpass('FRED API-nøkkel: '))"
```

API-nøkkelen tastes inn uten at den vises i terminalen.

Programmet henter API-nøkkelen med:

```python
fred_api_key = keyring.get_password("fred", "api_key")
```

Dette gjør at API-nøkkelen ikke trenger å være lagret
direkte i Python-koden.

API-nøkkelen skal ikke deles eller lastes opp til GitHub.


## 5. API-parameterdokumentasjon

API-parametere brukes for å bestemme hvilke data
programmet skal hente, hvilken periode dataene skal
dekke, og hvilket format de skal returneres i.

### World Bank

Endepunkt:

`https://api.worldbank.org/v2/country/all/indicator/`

| Parameter | Verdi i prosjektet | Forklaring |
|---|---|---|
| `country/all` | `all` | Henter data for alle land og landgrupper |
| `indicator` | Fire indikatorkoder | Bestemmer hvilke indikatorer som hentes |
| `source` | `2` | World Development Indicators |
| `date` | `2015:2024` eller valgt periode | Bestemmer analyseperioden |
| `format` | `json` | Returnerer data i JSON-format |
| `per_page` | `20000` | Angir ønsket antall observasjoner per side |

De fire indikatorkodene skilles med semikolon i URL-en.

Programmet filtrerer deretter dataene ved hjelp av
en liste med 54 afrikanske landkoder.

Eksempel på API-forespørsel:

`https://api.worldbank.org/v2/country/all/indicator/NY.GDP.MKTP.KD.ZG;NY.GDP.PCAP.CD;BX.KLT.DINV.WD.GD.ZS;FP.CPI.TOTL.ZG?source=2&date=2015:2024&format=json&per_page=20000`

Offisiell dokumentasjon:

[World Bank API-parametere](https://datahelpdesk.worldbank.org/knowledgebase/articles/898581-api-basic-call-structures)

### FRED

Endepunkt:

`https://api.stlouisfed.org/fred/series/observations`

| Parameter | Eksempel | Forklaring |
|---|---|---|
| `series_id` | `SLUEM1524ZSBWA` | Bestemmer hvilken tidsserie som hentes |
| `api_key` | `<API_KEY>` | API-nøkkel som hentes fra Keyring |
| `file_type` | `json` | Returnerer data i JSON-format |
| `observation_start` | `2015-01-01` | Startdato for analyseperioden |
| `observation_end` | `2024-12-31` | Sluttdato for analyseperioden |

Eksempel på API-forespørsel:

`https://api.stlouisfed.org/fred/series/observations?series_id=SLUEM1524ZSBWA&api_key=<API_KEY>&file_type=json&observation_start=2015-01-01&observation_end=2024-12-31`

`<API_KEY>` er en plassholder og ikke en ekte API-nøkkel.

Analyseperioden i begge API-forespørslene tilpasses
årstallene som brukeren velger.

Offisiell dokumentasjon:

[FRED API-parametere](https://fred.stlouisfed.org/docs/api/fred/series_observations.html)


## 6. Dokumentasjon for API-responsformat

Begge API-ene returnerer data i JSON-format.
Programmet konverterer JSON-dataene til Python-datastrukturer
som lister og dictionaries.

Eksemplene nedenfor er forenklede eksempler på hvordan
dataene er strukturert.

### World Bank

World Bank returnerer en liste med to hoveddeler:

- Informasjon om API-responsen ved indeks 0.
- En liste med observasjoner ved indeks 1.

Eksempel:

```json
[
    {
        "page": 1,
        "pages": 1,
        "total": 1
    },
    [
        {
            "countryiso3code": "BWA",
            "indicator": {
                "id": "NY.GDP.MKTP.KD.ZG"
            },
            "date": "2024",
            "value": 2.5
        }
    ]
]
```

Listen med observasjoner hentes med:

```python
data[1]
```

Fra hver observasjon hentes følgende informasjon:

| Kode | Informasjon |
|---|---|
| `record["countryiso3code"]` | Landkode |
| `record["indicator"]["id"]` | Indikatorkode |
| `record["date"]` | Årstall |
| `record["value"]` | Indikatorverdi |

Informasjonen lagres i objekter av klassen `WorldBankData`.

Manglende verdier representeres som `null` i JSON
og `None` i Python. Disse ignoreres ved beregning
av gjennomsnitt.

### FRED

FRED returnerer en dictionary som inneholder
en liste med observasjoner.

Eksempel:

```json
{
    "observations": [
        {
            "date": "2024-01-01",
            "value": "45.296"
        },
        {
            "date": "2024-02-01",
            "value": "."
        }
    ]
}
```

Listen med observasjoner hentes med:

```python
data_fred["observations"]
```

Fra hver observasjon hentes:

| Kode | Informasjon |
|---|---|
| `record["date"]` | Dato |
| `record["value"]` | Indikatorverdi |

Gyldige indikatorverdier konverteres til `float`.
Manglende verdier, som representeres med `"."`,
hoppes over.

Informasjonen lagres i objekter av klassen `FredData`.

### Organisering av data i Python

Etter innhenting grupperes objektene per land
i en dictionary.

Eksempel:

```python
{"BWA": [objekt1, objekt2]}
```

Verdien i det første objektet kan hentes med:

```python
gruppert_data["BWA"][0].verdi
```

Gjennomsnitt lagres i en nestet dictionary:

```python
{"BWA": {"reer": 95.2}}
```

Rangeringen lagres som en liste med tupler:

```python
[("BWA", 0.6670)]
```

Dette gjør det mulig å organisere dataene og bruke
dem videre i beregninger og rangering.


## 7. Oppsett av virtuelt miljø

Et virtuelt miljø brukes for å holde prosjektets
biblioteker adskilt fra andre Python-prosjekter.

Prosjektet er utviklet i Windows med Visual Studio Code.

### Windows

Åpne prosjektmappen i VS Code og kjør følgende
kommando for å opprette et virtuelt miljø:

```powershell
python -m venv .venv
```

Aktiver miljøet:

```powershell
.\.venv\Scripts\Activate.ps1
```

### macOS og Linux

```bash
python3 -m venv .venv
source .venv/bin/activate
```

Velg `.venv` som Python-interpreter i VS Code.

Hvis PowerShell blokkerer aktivering av miljøet,
kan Command Prompt brukes med følgende kommando:

```cmd
.venv\Scripts\activate.bat
```


## 8. Avhengighetsinstallasjon

Installer bibliotekene som prosjektet trenger:

```bash
python -m pip install -r requirements.txt
```

Kontroller at bibliotekene er installert:

```bash
python -m pip check
```

Kontroller at de viktigste bibliotekene kan importeres:

```bash
python -c "import requests, keyring, numpy; print('Import OK')"
```

### Biblioteker

| Bibliotek | Versjon | Formål |
|---|---|---|
| `requests` | 2.34.2 | Hente data fra API-er |
| `keyring` | 25.7.0 | Sikker lagring av API-nøkkel |
| `numpy` | 2.5.5 | Beregne REER-standardavvik og samlet FRED-score |
| `abc` | Innebygd i Python | Abstrakte klasser |
| `csv` | Innebygd i Python | Eksportere analyseresultater |

Filen `requirements.txt` inneholder de eksterne
bibliotekene, deres versjoner og øvrige avhengigheter.

Filen ble oppdatert etter installasjon av NumPy
med følgende kommando:

```bash
python -m pip freeze > requirements.txt
```

Hvis et bibliotek mangler, kontroller at riktig
virtuelt miljø er aktivert i VS Code.

Under utviklingen ble direkte bruk av `pip` blokkert
av Windows. Problemet ble løst ved å bruke `python -m pip`.


## 9. Instruksjoner for applikasjonsutførelse

Før programmet kjøres, må følgende være på plass:

1. Begge Python-filene må ligge i samme mappe.
2. Det virtuelle miljøet må være aktivert.
3. Nødvendige biblioteker må være installert.
4. FRED API-nøkkelen må være lagret med Keyring.

Kjør hovedprogrammet:

```bash
python afrika_investering.py
```

### Eksempel på brukerinput

| Parameter | Verdi |
|---|---|
| Startår | 2015 |
| Sluttår | 2024 |
| World Bank-vekt | 60 % |
| FRED-vekt | 40 % (beregnes automatisk) |

Programmet henter data, utfører beregninger og
presenterer resultatene i terminalen.

### Eksempel på analyseresultat

Resultater fra sluttkontrollen med analyseperioden
2015–2024 og vektingen 60/40:

| Rang | Land | World Bank-score | FRED-score | Endelig score |
|---:|---|---:|---:|---:|
| 1 | BWA | 0,5812 | 0,7959 | 0,6670 |
| 2 | SEN | 0,5961 | 0,7572 | 0,6605 |
| 3 | MUS | 0,6541 | 0,6042 | 0,6341 |
| 4 | GAB | 0,5778 | 0,6362 | 0,6011 |
| 5 | CPV | 0,5934 | 0,6025 | 0,5970 |
| 6 | MOZ | 0,6846 | 0,4188 | 0,5783 |

Seks av de ti utvalgte landene fra World Bank
fikk samlet score fra begge API-ene.

Botswana (BWA) fikk høyest score og anbefales derfor
av modellen i denne analysen.

Resultatene kan endre seg dersom brukeren velger
andre årstall eller vekter, eller dersom datakildene
oppdateres.

### Eksport til CSV

Resultatene lagres i filen `investeringsresultater.csv`.

CSV-filen inneholder 16 kolonner:

- Rangering
- Landkode
- World Bank-score
- FRED-score
- Endelig score
- Startår
- Sluttår
- World Bank-vekt (%)
- FRED-vekt (%)
- Endring BNP-vekst (prosentpoeng)
- Endring BNP per innbygger (USD)
- Endring FDI (prosentpoeng)
- Endring inflasjon (prosentpoeng)
- Endring ungdomsledighet (prosentpoeng)
- Endring offentlig gjeld (prosentpoeng)
- Endring REER (indekspoeng)

Dersom en endringsberegning mangler, blir feltet tomt.

CSV-filen bruker semikolon som skilletegn,
desimalpunktum og UTF-8 med BOM som tegnkoding.

Scorene og endringsverdiene avrundes til fire desimaler ved eksport.
Avrundingen påvirker ikke selve rangeringen.

Filen overskrives ved hver vellykket eksport.
Dersom programmet avsluttes uten nye resultater,
kan den tidligere CSV-filen fortsatt ligge i mappen.

### Import av CSV i Excel

Resultatene kan åpnes i Excel for videre analyse.

Hvis Excel ikke viser kolonnene eller tallene riktig,
kan filen importeres på følgende måte:

1. Åpne en tom arbeidsbok i Excel.
2. Velg **Data → Fra tekst/CSV**.
3. Velg `investeringsresultater.csv`.
4. Velg UTF-8 som filopprinnelse og semikolon
   som skilletegn.
5. Velg **Transformer data** dersom desimaltallene
   ikke vises riktig.
6. Velg desimaltall som datatype med nasjonal
   innstilling engelsk (USA) for kolonnene med
   desimaltall. Fjern først eventuell feil
   automatisk endring av datatype.
7. Velg **Lukk og last inn**.

Import av en tidligere versjon av CSV-filen ble testet.
Den nyeste CSV-filen er kontrollert, men Excel-importen
er ikke testet separat her.


## 10. Feilhåndtering og begrensninger

### Feilhåndtering

- Brukerens valg av årstall og vekting valideres ved hjelp av løkker, betingelser og `try/except`.
- Programmet håndterer nettverksfeil, HTTP-feil og tidsavbrudd ved API-kommunikasjon.
- Programmet avsluttes dersom World Bank-data eller FRED API-nøkkelen ikke er tilgjengelig.
- Manglende FRED-serier og observasjoner kan føre til at enkelte land utelates fra rangeringen.
- Normaliseringsfunksjonen håndterer tomme verdilister og identiske verdier.
- Programmet håndterer feil ved eksport til CSV.
- Duplikatkontrollen identifiserer duplikater i FRED-data og teller unike observasjoner uten å endre datagrunnlaget.

### Begrensninger

- Kun opptil ti av de høyest rangerte landene fra World Bank analyseres videre med FRED-data.
- Datatilgjengeligheten varierer mellom land, indikatorer og år.
- Gjennomsnitt beregnes ut fra tilgjengelige observasjoner. Endringsberegningen kan påvirkes dersom det finnes flere observasjoner i samme år.
- Ekstreme verdier kan påvirke resultatene av normaliseringen.
- Modellen bygger på utvalgte økonomiske indikatorer og tar ikke hensyn til alle forhold som kan påvirke investeringer.
- Ikke alle FRED-serier og mulige analyseperioder er testet.
- En tidligere registrert World Bank-score for Botswana avviker fra sluttkontrollen. Årsaken er ikke avklart, men dagens beregninger er kontrollert og bekreftet i referansetesten.


### Testing under utviklingen og sluttkontroll

Under utviklingen ble programmet testet etter hver større endring.
De gjenbrukbare funksjonene ble testet både før og etter at de ble
flyttet til en egen modul.

Formålet med testingen var å kontrollere at beregningene var riktige,
at programmet håndterte feil, og at endringer i koden ikke påvirket
resultatene.

### Gjennomførte tester

| Test | Resultat |
|---|---|
| Analyseperiode 2015–2024, vekting 60/40 | Seks land i rangeringen. Botswana på førsteplass med 0,6670. |
| Analyseperiode 2018–2023, vekting 70/30 | Sju land i rangeringen. Botswana på førsteplass med 0,6778. |
| Ugyldige årstall | Programmet avviser ugyldige årstall og ber om ny input. |
| Ugyldig vekting | Programmet avviser tekst og verdier utenfor det tillatte intervallet. |
| Nettverksfeil | Programmet avsluttes kontrollert dersom World Bank-data ikke kan hentes. |
| Manglende API-nøkkel | Programmet gir en feilmelding og avsluttes. |
| Manglende FRED-data | Programmet fortsetter, men land uten nødvendige scorer utelates. |
| Normalisering uten verdier | Returnerer en tom dictionary. |
| Like minimums- og maksimumsverdier | Gir en nøytral score på 0,5. |
| Resultatpresentasjon | Rangering, analyseperiode, vekter og anbefaling vises korrekt. |
| CSV-eksport | Resultatene lagres i en CSV-fil. |
| Installasjon av biblioteker | Nødvendige biblioteker ble installert i det virtuelle miljøet. |

### Testing etter innføring av NumPy

NumPy ble tatt i bruk 10. desember 2026 for å forenkle
beregningen av standardavvik og samlet FRED-score.

Funksjonene `np.std()` og `np.mean()` er gjennomgått i
undervisningen i uke 43.

| Test | Resultat |
|---|---|
| Standardavvik med `np.std()` | Samme resultater som den manuelle beregningen for alle sju land, avrundet til seks desimaler. |
| Samlet FRED-score med `np.mean()` | Samme endelige scorer og rangering, avrundet til fire desimaler. |
| Endring av duplikatkontrollen | Programmet kjører og gir samme rangering. |
| CSV-eksport etter endringene | Programmet rapporterer at resultatene er lagret. |

### Testing etter kodeforenklinger (etter innlevering)

Overflødige datastrukturer ble fjernet for å gjøre programmet
enklere og mer oversiktlig.

| Test | Resultat |
|---|---|
| Fjerning av `fred_data` | Uendret rangering og viste scorer. |
| Fjerning av `samlede_resultater` | Uendret rangering og viste scorer. |
| Direkte uthenting av endringer | CSV-eksport gjennomført. |
| Kontroll av CSV-innhold | Seks land og 16 kolonner. |
| Fjerning av ubrukt FRED-rangering | Koden er kontrollert; ny API-kjøring gjenstår. |

Testene av datastrukturene ble gjennomført med analyseperioden
2015–2024 og vektingen 60/40.

### Manuell kontroll av beregninger

For å kontrollere at programmet beregner riktige verdier,
ble enkelte resultater for Botswana i perioden 2015–2024
også beregnet manuelt.

| Beregning | Resultat |
|---|---:|
| Endring i BNP-vekst | 2,0714 prosentpoeng |
| Endring i ungdomsledighet | 10,5530 prosentpoeng |
| World Bank-score | 0,5812 |
| FRED-score | 0,7959 |
| Endelig vektet score | 0,6670 |

Eksempel på beregning av endelig score med vekting 60/40:

`(0.6 * 0.5812) + (0.4 * 0.7959) = 0.66708`

Beregningen gir omtrent samme resultat som programmet.
Den lille forskjellen skyldes avrunding av verdiene i eksemplet.

### Oppsummering av testingen

Testene viser at programmet fungerer som forventet i de
undersøkte tilfellene. Endringene med NumPy har ikke påvirket
den viste rangeringen eller anbefalingen.

Ikke alle analyseperioder, vekter og feilsituasjoner er testet.
Alternative perioder og vekter er heller ikke testet på nytt
etter NumPy-endringene.

Installasjon i et helt nytt virtuelt miljø og import av den
nyeste CSV-filen i Excel er ikke testet separat.


## 11. Fremtidige forbedringer

Prosjektet kan videreutvikles for å forbedre datakvaliteten,
beregningene og presentasjonen av resultatene.

| Forslag til forbedring | Formål |
|---|---|
| Kontrollere datakvaliteten og tilgjengeligheten av data | Sikre bedre grunnlag for analysen |
| Forbedre feilhåndteringen ved API-kommunikasjon | Gjøre programmet mer robust |
| Gjennomføre flere tester av programmet | Kontrollere at beregningene fungerer riktig |
| Utvide FRED-data med flere land | Inkludere flere land i analysen |
| Teste ulike vekter og normaliseringsmetoder | Undersøke hvordan resultatene påvirkes |
| Bruke Matplotlib til visualisering | Gjøre resultatene lettere å forstå |
| Eksportere gjennomsnitt og årlige observasjoner til CSV | Gi et mer detaljert grunnlag for videre analyse i Excel |

## 12. Dokumentasjonskvalitet

README beskriver prosjektets formål, programstruktur,
datakilder, beregninger, installasjon og kjøring.

Python-koden inneholder kommentarer og docstrings
som forklarer funksjonene og de viktigste delene av programmet.

Filen `requirements.txt` inneholder bibliotekene og
versjonene som brukes i prosjektet.

Prosjektet bruker Keyring til sikker lagring av API-nøkkelen
og GitHub til versjonskontroll.

Kjøreinstruksjonene er testet i det eksisterende virtuelle
miljøet, men ikke i et helt nytt miljø.

Dokumentasjonen bør oppdateres dersom det gjøres endringer
i programmet.
