# RakPT – Rakennusalan näytön arviointi

Rakennusalan versio käyttäjän LogPT-sovelluksesta. Alkuvalikossa neljä osaamisalaa. Sisältö perustuu käyttäjän toimittamaan OPH-7233-2025 PDF:ään (voimaantulo 1.8.2026, PDF luotu 5.10.2026).

Sisältää 68 ammatillista tutkinnon osaa ja 2067 arviointi-/suorituskohtaa. Yhteiset tutkinnon osat (YTO), paikalliset tutkinnon osat ja muista tutkinnoista tuotavat osat eivät sisälly tähän sisältöpakettiin. Kaikki PDF:ssä nimetyt ammatilliset valinnaiset osat ovat käytettävissä kaikilla osaamisaloilla. Kivialan 30 osp vaihtoehdot on erotettu pakollisista.

Arvioinnit, muistiinpanot ja allekirjoitukset tallennetaan ainoastaan selaimen localStorageen avaimella `rakpt-arviointi-v1`. PDF luodaan laitteella. Palvelimelle ei lähetetä arviointitietoja. PWA välimuistittaa sovelluksen ja lähde-PDF:n ensimmäisen onnistuneen verkkolatauksen jälkeen. Laitteen tyhjennys tai selaintietojen poisto poistaa tallennukset. GitHub Pages -versio avautuu ilman kirjautumista.

## Tiedostot

- `docs/`: sellaisenaan julkaistava sovellus ja paikallinen jsPDF.
- `content.json`: liitteestä poimitut tutkinnon osat, koodit, vaatimukset, alaotsikot ja osoittamistavat.
- `build_content.py`: poimii sisällön `docs/perusteet.pdf`:stä (PyMuPDF).
- `adapt.py`: sovittaa LogPT-pohjan rakennusalan sovellukseksi (Pillow).
- `reference/LogPT.html`: käyttäjän alkuperäinen pohja, luettu 30.11.2026 repositoriosta rokka7854-commits/logPT.

Päivittäminen: muokkaa tarvittaessa lähde-PDF, suorita `python build_content.py` ja `python adapt.py`. Pelkät käyttöliittymämuutokset tehdään adapt.py-tiedostoon. Päivitä service workerin versionumero seuraavissa julkaisuissa.

## Tarkistukset

Kaikkien 68 osan sisältö, tyhjien kohtien puuttuminen ja vaatimusten lukumäärät on tarkistettu. Selaimessa on testattu osaamisalavalinta, arviointi, muistiinpanot, tietojen säilyminen ja PDF-lataus. Puhelimeen asentamista ja aidosti verkotonta käyttöä ei ole testattu fyysisellä laitteella.

## GitHub Pages

Julkaisutapa: Deploy from a branch, haara `main`, kansio `/docs`. Sovellus käyttää suhteellisia polkuja, joten se toimii myös repositorion alihakemistossa.
