# Criteri del sito (un posto solo)

Questo documento è la fonte dei criteri. **Un criterio o una regola non cambia senza aggiornare qui** (data, motivo,
caso che l'ha fatta nascere) e senza un caso in `data/casi_riferimento.json`, che la prova 4
(`scripts/prova_regole.py`) ricontrolla a ogni giro. Il codice è in `scripts/regole.py`.

## Opere USA: quando un'opera è «verificata»

Un'opera USA è **verificata** quando la sua **prima uscita** (libro, rivista o registrazione) è documentata da
**due fonti indipendenti** oppure da **una scheda del Catalog of Copyright Entries (CCE)**, e **nessuna fonte indica
un'uscita precedente**.

- **Una scheda CCE basta da sola; per tutto il resto servono due fonti** (decisione di Marco, 23/11/2026): il CCE è il
  registro ufficiale del Copyright Office.
- **Indipendenti** vuol dire che una non copia l'altra. Wikidata non conta come fonte indipendente; Wikipedia vale solo
  per la fonte che cita; Open Library conta insieme alla Library of Congress; venditori, librerie e siti di riassunti
  non valgono (docs/ricerca-web.md).
- **Ogni fonte scritta a mano ha una citazione** (frase esatta e breve della pagina), controllata in automatico.

Sulla pagina della lista USA un'opera ha uno di tre stati:

| Stato | Quando |
|---|---|
| prima uscita verificata | il criterio qui sopra |
| anno dell'edizione confermato | una fonte diversa da Wikidata conferma l'anno dell'edizione, ma la prima uscita non è ancora verificata |
| da confermare | nessuna fonte oltre a Wikidata |

## Regole per le opere USA (in ordine di data)

| Data | Regola | Motivo | Caso che l'ha fatta nascere |
|---|---|---|---|
| 23/11/2026 | La prima pubblicazione documentata (rivista o editore, con data e due fonti) vale più dei cataloghi: i cataloghi confermano ma non la battono | la Library of Congress dava 1896, la prima uscita documentata era il 1897 | La laguna (Conrad), Q7745219 |
| 23/11/2026 | Una raccolta senza testi nuovi esce nell'anno dell'ultimo testo già uscito; con almeno un testo nuovo resta con nota | i quattro racconti erano già usciti in rivista nel 1921-1924 | Racconti di Odessa (Babel'), Q1775716 |
| 23/11/2026 | Se prima è uscita solo una parte (frammenti, racconto, puntate) l'opera resta con nota; se è uscita prima per intero, esce | frammenti in giornali e riviste dal 1925, libro completo nel 1931 | Altazor (Huidobro), Q5670870 |
| 23/11/2026 | L'anno del libro (Wikidata, cataloghi, bibliografie nazionali) non basta per confermare: serve la prima uscita documentata; se anche una sola fonte indica un'uscita più vecchia, si resta «da decidere» | il racconto da cui nasce il romanzo era uscito in rivista nel 1931 | The Black Swan (Sabatini), Q85806586 |
| 23/11/2026 | Wikidata non fa da seconda fonte per confermare | Wikidata spesso ripete le altre fonti: non è indipendente | (criterio della verifica) |
| 23/11/2026 | Volumi in anni diversi: primo volume nell'anno della lista e altri dopo → resta con nota, ogni volume si libera nel suo anno; volume con fonti in disaccordo → nota «da verificare» | trilogia uscita nel 1931 e nel 1932 | I sonnambuli (Broch), Q1216006 |
| 23/11/2026 | Registrazione: con la legge del 1909 conta la prima tra pubblicazione e registrazione da inedita (Copyright Office, Circular 15A), presa dal CCE | opera teatrale registrata da inedita nel 1930, pubblicata nel 1931 | Green Grow the Lilacs (Riggs), Q4190252 |
| 23/11/2026 | Per un numero di rivista conta la data © del CCE (data di pubblicazione), non la data in copertina | numero di gennaio 1931 pubblicato il 18 dicembre 1930 | Dry September (Faulkner), Q5309555 |
| 23/11/2026 | Un'opera che resta in lista con una parte uscita prima (esito «nota» della regola) ha sempre la sua nota in pagina, scritta nel registro delle opere (data/verifiche_opere.json, «usa_lista») | l'esito «nota» diventava «Verificato» senza dire che una parte era già libera | Tarzan the Invincible, Q3981235 |
| 25/11/2026 | Nelle classifiche e vetrine dei libri USA (pagine dell'anno, home, pagina Stati Uniti) solo opere **«Verificato»**: «Edizione confermata» e «Da confermare» restano nelle liste complete del radar, nei conteggi e nella ricerca (decisione di Marco; prova 5b) | in classifica comparivano opere con la sola edizione confermata | pagina 2028: 5 su 12 |
| 25/11/2026 | La nota sta nella **scheda dell'opera** (radar, `#/opera/<codice>`, letta dal registro), non nelle classifiche delle pagine dell'anno: le classifiche mostrano solo lo stato (decisione di Marco) | la nota lunga nella classifica rompeva l'impaginazione e non è informazione da classifica | Tintin in Congo, Q636870 |

## Anni di morte degli autori

| Data | Regola | Motivo | Caso |
|---|---|---|---|
| 20/11/2026 | Registro unico: l'anno di morte si decide in un posto solo (scripts/regole.py, decidi_morte) e tutte le pagine lo leggono | anni diversi fra pagine | (registro unico) |
| 20/11/2026 | Due fonti autorevoli d'accordo contro Wikidata: vale il loro anno («corretto») | Wikidata sbagliava l'anno | vedi data/morti_corrette.json |
| 23/11/2026 | La verifica a mano su fonti terze vince su tutto; in pagina: «Anno di morte controllato a mano su fonti terze:» seguito dalle fonti | la frase «fonte del paese dell'autore» non era vera per tutte | Ali-Akbar Dehkhoda, Q470931 |
| 23/11/2026 | Un autore che la regola della lista lascerebbe solo in «Tutti» entra nella lista principale se una fonte lo descrive come scrittore o poeta (data/verifiche_manuali.json, «scrittori_a_mano») | lessicografo e poeta | Ali-Akbar Dehkhoda, Q470931 |
| 23/11/2026 | Saggisti: niente regola automatica prima del 7 gennaio 2027; entra a mano solo chi Marco sceglie perché noto soprattutto come autore di libri, con anno di morte da due fonti terze e un'opera principale con la sua fonte (data/verifiche_manuali.json, «aggiunti_a_mano»; docs/saggisti-a-mano.md). La prova 9 li ricontrolla | le professioni di Wikidata sono larghe: prenderebbero Planck, von Neumann, Eliot Ness | 8 saggisti, tra cui Lucien Febvre, Q156999 |
| 23/11/2026 | Una verifica a mano non usa Wikipedia come fonte (la prova 9 lo controlla dal 23/11/2026) | Wikipedia non è una fonte terza | Nanduri Venkata Subbarao, Q6963402 |
| 23/11/2026 | Verifica a mano «discorde»: quando una fonte terza contraddice le biblioteche, l'autore resta nella lista con l'avviso «da verificare, le fonti non concordano» (regole.voce_morte, un posto solo per registro e liste) | necrologio di luglio 1957 contro GND e Library of Congress 1958 | Nanduri Venkata Subbarao, Q6963402 |
| 23/11/2026 | Una verifica a mano senza due fonti terze si toglie e l'autore torna allo stato delle fonti automatiche (la vecchia verifica resta in «verifiche_tolte», con quello che si è trovato) | le verifiche a mano del 09/11 usavano Wikipedia | Marcel Romanescu, Q20738418 |

## Già pubblici: congelato, niente riscaricamento mensile

| Data | Regola | Motivo | Caso che l'ha fatta nascere |
|---|---|---|---|
| 03/12/2026 | Già pubblici è congelato: per le opere già dentro anno, anno Duke e autori restano com'erano (storico/congela.py); ogni anno entrano solo i titoli nuovi; correzioni di opere già dentro solo a mano, con il sì di Marco (decisione di Marco) | lo Storico del 3/12 ha cambiato 213 stati su 38 opere senza un motivo vero | fiabe dei Grimm senza anno, Zezé |
| 04/12/2026 | Il giro mensile dello Storico rifà solo le visite (ordine e scaffali) e NON riscarica il catalogo da Wikidata; le opere nuove le aggiunge il giro di Capodanno dalle liste del sito; il riscaricamento completo si fa solo a mano (STORICO_COMPLETO=1), con una prova prima (decisione di Marco: «che senso ha aggiornare un catalogo storico se sappiamo che sono già di pubblico dominio?») | con il catalogo congelato il riscaricamento non cambia i contenuti, ma ogni mese rischia di romperli (1-4/12: richiesta rotta, anni persi, tempi scaduti) | docs/registro-prove.md, 04/12/2026 |

## Contenuti d'odio (nazismo, fascismo, razzismo, antisemitismo)

| Data | Regola | Motivo | Caso |
|---|---|---|---|
| 25/11/2026 | Le opere di data/storico_esclusioni.json (Mein Kampf, Il mito del XX secolo, Protocolli dei Savi di Sion, La dottrina del fascismo e altre) non compaiono mai in vetrine, scaffali, classifiche ed elenchi delle opere: né in Già pubblici, né nelle pagine paese, nel radar, nelle pagine dell'anno, nelle schede. Restano solo nella ricerca di Già pubblici. Si riconoscono per codice Wikidata e, dove le liste non hanno il codice, per titolo esatto, anche nelle traduzioni. Un posto solo: regole.opera_esclusa; applicata alle liste da scripts/applica_registro_liste.py; controllata dalla prova 5c (decisione di Marco) | lo scaffale «Le più note» della Spagna mostrava Mein Kampf, attribuito al traduttore inglese morto nel 1946 | Mein Kampf, James Vincent Murphy, Q1681235 |
| 25/11/2026 | Chi è noto soprattutto per un'opera esclusa va anche in data/fuori_classifica.json (fuori da vetrine e classifiche, resta nell'elenco completo e nella ricerca) | la sua opera principale era Mein Kampf | James Vincent Murphy |
