# RakPT – Näytön arviointi

Selainpohjainen näyttöjen arviointisovellus, joka perustuu LogPT-sovellukseen. Alussa valitaan tutkinto ja sen osaamisala tai tutkintonimike. Arviointikohteet ja ammattitaidon osoittamistavat on poimittu käyttäjän toimittamista tutkinnon perusteista.

Sovellus: https://rokka7854-commits.github.io/RakPT/

| Tutkinto | Osaamisalat / tutkintonimikkeet | Ammatilliset osat | Määräys |
| --- | ---: | ---: | --- |
| Rakennusalan perustutkinto | 4 | 68 | OPH-7233-2025 |
| Talotekniikan perustutkinto | 5 | 46 | OPH-7237-2025 |
| Puhtaus- ja kiinteistöpalvelualan perustutkinto | 3 | 33 | OPH-6473-2025 |
| Sähkö- ja automaatioalan perustutkinto | 2 tutkintonimikettä | 19 | OPH-6215-2025 |
| Taideteollisuusalan perustutkinto | 11 | 41 | OPH-5187-2025 |

Yhteensä 207 tutkinnon osaa ja 6025 arviointi-/suorituskohtaa. Kaikkien mukana olevien perusteiden voimaantulo on 1.8.2026. Yhteiset tutkinnon osat (YTO), paikalliset tutkinnon osat ja muista tutkinnoista tuotavat valinnaiset kokonaisuudet eivät sisälly valikoimaan, ellei niiden koko sisältöä ole mukana kyseisessä lähde-PDF:ssä. Alkuperäiset PDF:t avautuvat sovelluksen alareunasta tutkinnon mukaan.

## Tutkintorakenteet

Pakolliset, vaihtoehtoiset ja valinnaiset osat on ryhmitelty tutkintokohtaisesti. Taideteollisuusalan valinnaiset osat riippuvat osaamisalasta. Puhtaus- ja kiinteistöpalvelualan toisen osaamisalan pakollinen osa näytetään valinnaisena enintään 20 osp:n laajuisena perusteiden mukaisesti. Sovellus on näytön arviointityökalu; se ei tarkista koko tutkinnon muodostumisen kaikkia laajuusehtoja.

## Tallennus ja PDF

Jokaisella tutkinnolla on oma keskeneräinen arviointinsa. Tutkinnon vaihtaminen säilyttää aiemman tutkinnon tiedot. Rakennusalan vanhat tallennukset säilyvät avaimessa `rakpt-arviointi-v1`; muiden tutkintojen avaimessa on tutkintokohtainen pääte. Näytön päättäminen tyhjentää vain valitun tutkinnon arvioinnin.

Arvioinnit, muistiinpanot ja allekirjoitukset tallentuvat selaimen localStorageen. PDF muodostetaan laitteella, eikä arviointitietoja lähetetä palvelimelle. Selaintietojen tyhjennys poistaa tallennukset. PDF sisältää valitun tutkinnon, osaamisalan tai tutkintonimikkeen ja lähdemääräyksen. Arvioijat vahvistavat lopulliset arvosanat; laskettu keskiarvo on tarkastelun apu.

PWA välimuistittaa sovelluksen ja viisi lähde-PDF:ää onnistuneen verkkolatauksen jälkeen. Sovellus avautuu ilman kirjautumista. Ensimmäinen lataus ja päivitys tarvitsevat verkkoyhteyden.

## Tiedostot ja rakentaminen

- `docs/`: GitHub Pagesiin julkaistava sovellus, paikallinen jsPDF ja lähde-PDF:t.
- `content.json`, `build_content.py`: alkuperäinen rakennusalan sisältö ja sen poiminta.
- `catalog.json`, `build_catalog.py`: viiden tutkinnon sisällöt ja tutkintokohtaiset rakenteet.
- `adapt.py`, `extend_catalog.py`: käyttöliittymän muodostus LogPT-pohjasta.
- `reference/LogPT.html`: alkuperäinen LogPT-pohja.
- `test_catalog.cjs`: vanhan tallennuksen, tutkintojen erillisyyden, rakenteiden ja PDF:n regressiotestit.

Python-riippuvuudet: PyMuPDF ja Pillow. Rakentaminen projektin juuresta:

```sh
python build_content.py
python build_catalog.py
python adapt.py
node test_catalog.cjs
```

Päivitä service workerin välimuistiversio seuraavissa julkaisuissa. Pages-asetukset: Deploy from a branch, `main`, `/docs`. Kaikki sovellusresurssit käyttävät suhteellisia polkuja.

## Tarkistukset

Sisältöjen lukumäärät on verrattu PDF:ien sisällysluetteloihin ja luettelokohtiin. Testit kattavat 25 valintapolkua, 207 osaa, vanhan rakennusalan tallennuksen, tutkintojen tallennusten erillisyyden ja tutkintokohtaiset PDF:t. Selaimessa on testattu uudet tutkintovalinnat, osaamisalakohtaiset valinnat, haku, arviointi ja tietojen säilyminen tutkintoa vaihdettaessa sekä sivua ladattaessa uudelleen. Puhelimeen asentamista ja aidosti verkotonta käyttöä ei ole testattu fyysisellä laitteella.
