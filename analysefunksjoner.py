"""Gjenbrukbare funksjoner for gruppering, beregning og rangering.

Funksjonene brukes av både World Bank- og FRED-delen av hovedprogrammet.
"""

def grupper_data(objekter):
    """Grupperer observasjoner etter land.

    Mottar en liste med objekter som har attributtet land.
    Returnerer en dictionary med landkoder som nøkler og
    lister med objekter som verdier. En tom liste gir en tom dictionary.
    """
    gruppert_data = {}

    for objekt in objekter:
        land = objekt.land

        if land not in gruppert_data:
            gruppert_data[land] = []

        gruppert_data[land].append(objekt)

    return gruppert_data


def beregn_gjennomsnitt(data, indikatorer):
    """
    Beregner gjennomsnitt for hver indikator per land.

    Mottar grupperte data per land og en liste med indikatorer.

    Ignorerer manglende verdier (None) og utelater indikatorer
    uten gyldige verdier.

    Returnerer en nestet dictionary med gjennomsnitt
    per land og indikator.
    """
    alle_gjennomsnitter = {}

    for land in data:
        gjennomsnitt = {}

        for indikator in indikatorer:
            verdier = []

            for objekt in data[land]:
                if objekt.indikator == indikator and objekt.verdi is not None:
                    verdier.append(objekt.verdi)

            if len(verdier) > 0:
                gjennomsnitt[indikator] = sum(verdier) / len(verdier)

        alle_gjennomsnitter[land] = gjennomsnitt

    return alle_gjennomsnitter

def normaliser(data, indikator):
    """
    Normaliserer indikatorverdier til scorer mellom 0 og 1.

    Mottar en nestet dictionary og en indikator.

    Bruker vanlig eller omvendt normalisering avhengig
    av indikatoren.

    Gir score 0.5 dersom minimum og maksimum er like.

    For REER brukes standardavvik i stedet for gjennomsnitt.

    Returnerer en dictionary med scorer per land,
    eller en tom dictionary dersom det ikke finnes verdier.
    """

    # For disse indikatorene skal lavere verdi gi høyere score.
    omvendt_indikatorer = [
        "FP.CPI.TOTL.ZG",
        "ungdomsledighet",
        "offentlig_gjeld",
        "reer"
    ]

    verdier = []

    for land in data:
        if indikator in data[land]:
            verdier.append(data[land][indikator])

    scorer = {}

    if len(verdier) == 0:
        return scorer

    # Felles minimum og maksimum beregnes på tvers av land.
    min_verdi = min(verdier)
    max_verdi = max(verdier)

    for land in data:
        if indikator in data[land]:
            verdi = data[land][indikator]

            if max_verdi == min_verdi:
                scorer[land] = 0.5

            elif indikator in omvendt_indikatorer:
                scorer[land] = (max_verdi - verdi) / (max_verdi - min_verdi)

            else:
                scorer[land] = (verdi - min_verdi) / (max_verdi - min_verdi)

    return scorer

def ranger_land(data, antall):
    """
    Rangerer land fra høyest til lavest score.

    Mottar en dictionary med land og scorer,
    samt antall land som skal rangeres.

    Kopierer dictionaryen for å unngå å endre originalen.

    Rangerer kun tilgjengelige land og forutsetter
    numeriske scorer større enn -1.

    Returnerer en liste med tupler (land, score),
    sortert fra høyest til lavest score.
    """
    rangert = []
    kopi_score = data.copy()

    for i in range(min(antall, len(kopi_score))):
        beste_land = None
        beste_score = -1

        for land in kopi_score:
            if kopi_score[land] > beste_score:
                beste_score = kopi_score[land]
                beste_land = land

        rangert.append((beste_land, beste_score))

        # Hindrer at samme land velges på nytt i neste runde.
        del kopi_score[beste_land]
    return rangert

def beregn_endring(gruppert_data, start_år, slutt_år, indikatorer):
    """
    Beregner endring i indikatorverdier mellom to år.

    Mottar grupperte data per land, startår, sluttår
    og en liste med indikatorer.

    Beregner endringen som sluttverdi minus startverdi.
    Dersom en av verdiene mangler, utelates indikatoren.

    Ved flere observasjoner i samme år brukes den siste
    observasjonen som gjennomgås.

    Returnerer en nestet dictionary med endringer
    per land og indikator.
    """

    alle_endringer = {}

    for land in gruppert_data:
        endringer = {}

        for indikator in indikatorer:
            start_verdi = None
            slutt_verdi = None

            for objekt in gruppert_data[land]:
                if objekt.indikator == indikator:

                    if objekt.år == str(start_år):
                        start_verdi = objekt.verdi

                    if objekt.år == str(slutt_år):
                        slutt_verdi = objekt.verdi

            if start_verdi is not None and slutt_verdi is not None:
                endringer[indikator] = slutt_verdi - start_verdi

        alle_endringer[land] = endringer
    return alle_endringer
