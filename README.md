# De Creaturis Magicis

Manuale scolastico di **Cura delle Creature Magiche**, autore fittizio **Ambrose Thornwick**. Hogwarts, ambientazione 1890.

**116 pagine A4**, nello stile sfogliabile della collana. Sette annualità, quattro incontri per anno: due lezioni a settimana per due settimane. Ogni incontro comprende spiegazione, nozioni e attività con domanda e risposta ragionata.

## Percorso

| Anno | Contenuti |
| --- | --- |
| I | Osservazione; Puffola (Puffskein); Kneazle; Jobberknoll |
| II | Recinti; Snaso (Niffler); Diricawl; Mooncalf |
| III | Distanza; alimentazione; Fwooper; Ippogrifo |
| IV | Primo supporto non invasivo; Unicorno; registri e trasporto; lavoro in coppia |
| V | Fenice; tracce; tutela della rarità; ambienti adatti |
| VI | Graphorn; grandi spazi e squadra; territorio; creatura ferita |
| VII | Thestral; ricerca sul campo; piani di tutela; professione del magizoologo |

Le dodici specie hanno una lezione dedicata. Il repertorio finale contiene strumenti, diario di campo, classificazioni, quattro tavole di atlante, etica e lessico. Le tavole rimandano alle pagine delle rispettive lezioni.

## Ispirazione e verifiche

- [Manuale di Cura delle Creature Magiche, edizione 1890](https://francislake.altervista.org/NightfallRP_Cura_Creature_1890_Nomi_Corretti.php): ispirazione per l’ordine delle 28 lezioni e la selezione delle 12 specie. Testi, domande e casi del nuovo volume sono rielaborati autonomamente. Non sono ripubblicate immagini o lunghe sezioni del sito.
- PDF fornito dall’utente: *Gli Animali Fantastici e Dove Trovarli – Newt Scamander*. Riferimento per i caratteri delle specie e la classificazione; la prefazione moderna e gli avvenimenti successivi al 1890 non vengono introdotti nella narrazione. Il PDF non è ripubblicato nel repository.
- [Puffskein, enciclopedia ufficiale](https://www.harrypotter.com/fact-file/creatures/puffskein): verifica della distinzione fra Puffskein e Pygmy Puff. La voce iniziale viene normalizzata a **Puffola (Puffskein)**; la successiva varietà dei gemelli Weasley non viene retrodatata al 1890.
- [Thestrals, testo di J. K. Rowling](https://www.harrypotter.com/writing-by-jk-rowling/thestrals): verifica della percezione legata all’esperienza e comprensione della morte. Non vengono ripresi gli esempi con personaggi successivi al 1890.

Le attività sono didattiche, su tavola o sotto supervisione. Il testo distingue la conoscenza delle specie da licenze, gestione specialistica, trattamenti e insegnamenti delle altre materie. Non introduce incantesimi o abilità nuove. Il gruppo dei cavalli alati ha classificazioni variabili, che non vengono sostituite con un grado unico per ogni varietà.

## File modificabili

- `content.json`: programma, spiegazioni, nozioni, attività e risposte.
- `build-book.py`: generatore completo delle pagine SVG, dei dati e dell’indice incorporato.
- `pages/`: pagine statiche già pronte.
- `reader-theme.css`: tema verde bosco e rame.
- `reader.js`, `reader-refinements.js`, `single-page-turn.js`: lettore, ricerca, segnalibri e navigazione.

Per rigenerare: Python 3 con `reportlab`, quindi `python3 build-book.py`. La lettura online non richiede compilazione. GitHub Pages pubblica la cartella principale del ramo `main`.

Creato per NightFall da Razor. Progetto amatoriale non ufficiale.
