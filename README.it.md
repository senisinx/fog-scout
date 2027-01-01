# Fog Scout

[English](README.md) · [Deutsch](README.de.md) · **Italiano** · [Русский](README.ru.md) · [简体中文](README.zh.md) · [日本語](README.ja.md) · [한국어](README.ko.md)

Fog Scout riconosce la mappa di Dead by Daylight all'inizio della partita e mostra sopra il gioco la mappa callout corrispondente (posizioni dell'orologio 1–12). Per Windows, gratuito, senza account.

**[Scarica l'ultima versione](https://github.com/senisinx/fog-scout/releases/latest)** · [Sito web](https://fogforge.app/scout/) · [Manuale (in inglese)](docs/MANUAL.md) · [Novità](HISTORY.it.md)

> **Strumento non ufficiale creato da un fan – usalo a tuo rischio.** Fog Scout non è affiliato a Behaviour Interactive o Epic Games (Easy Anti-Cheat) e **non è approvato** da loro. **Non c'è alcuna garanzia contro avvertimenti o ban.** È fornito senza garanzie e senza responsabilità; le condizioni d'uso sono in [`LICENSE`](LICENSE) (tutti i diritti riservati, [traduzione italiana](installer/terms/terms_it.txt)). Che cosa legge e che cosa non fa: [Fair play](#fair-play).

*Questa è una traduzione fornita per comodità. In caso di differenze vale la [versione inglese](README.md).*

## Che cosa fa

- **Mappa:** appare all'inizio della partita e scompare dopo il round. I tuoi clic la attraversano e arrivano al gioco. Conosce i nomi delle mappe in 14 versioni linguistiche del gioco.
- **Overlay:** timer del round, valori di sistema, i round di oggi, musica e altro – ogni elemento si può disattivare, spostare e ridimensionare. Temperatura CPU, potenza CPU e FPS ci sono solo se è in esecuzione il programma facoltativo HWiNFO.
- **Statistiche:** i tuoi round per mappa, ruolo e killer, salvati sul tuo PC.
- **Calcolatore:** come perk, oggetti e add-on cambiano i tempi di riparazione e di cura, con suggerimenti per i posti liberi.
- **Registrare, ora anche senza OBS (novità, facoltativo):** Fog Scout registra da solo i tuoi round, non serve un altro programma. Parte e si ferma con ogni round, scrive la mappa nel nome del file e con `F8` salva gli ultimi secondi come clip. Nell'immagine c'è solo la finestra di DBD; audio del PC, Discord e microfono hanno ciascuno una traccia propria. Tagli, nascondi i nomi e condividi direttamente nell'editor delle clip. Funziona con «Schermo intero in finestra». Se preferisci OBS Studio, puoi continuare a usarlo.
- **Facoltativo:** scelta della regione dei server, collegamenti a Spotify, YouTube e a un servizio di IA.
- **Minimale o Tutto:** se vuoi, Fog Scout mostra solo la mappa, il suo nome e la durata del round; puoi aggiungere i loadout. Si cambia in qualsiasi momento in alto nella Panoramica.

Il programma parla italiano, inglese, tedesco, russo, cinese, giapponese e coreano.

Nello sviluppo di Fog Scout aiuta l'IA. Una persona ha il pieno controllo, lavora anche lei al codice e approva ogni versione.

## Installazione

1. Scarica `FogScout-Setup-<versione>.exe` dall'[ultima versione](https://github.com/senisinx/fog-scout/releases/latest). Non usare «Code» → «Download ZIP»: quella copia non si aggiorna.
2. Avvialo. Il setup non è firmato, quindi Windows SmartScreen può mostrare un avviso: «Ulteriori informazioni» → «Esegui comunque». Fallo solo con un file preso da questa pagina; prima puoi [verificare il download](SECURITY.md#check-a-download--download-prüfen). Poi Windows chiede i diritti di amministratore.
3. Accetta le condizioni d'uso. Fog Scout si avvia con una breve configurazione guidata.

Dopo l'avvio Fog Scout chiede a GitHub se c'è una nuova versione e la installa solo se accetti (Impostazioni → Generale).

## Primi passi

1. Nella configurazione guidata spunta la lingua del tuo gioco, poi scegli «Minimale» o «Tutto» e dove va la mappa.
2. In Dead by Daylight scegli la modalità di visualizzazione «Schermo intero in finestra».
3. «Prova overlay» nella pagina Overlay (con «Minimale»: Impostazioni → Mappa nel gioco) mostra subito la mappa. Poi gioca e basta.

| Hotkey | |
|---|---|
| `Ctrl+Alt+M` | mappa on/off |
| `Ctrl+Alt+V` | layout successivo della mappa |
| `Ctrl+Alt+S` | scansiona ora lo schermo |
| `Ctrl+Alt+X` | mappa sbagliata: scartala |
| `Ctrl+Alt+P` | sposta l'overlay con il mouse |
| `Ctrl+Alt+R` | ruota la mappa |
| `F8` / `F9` | con la registrazione configurata: salva una clip / avvia e ferma la registrazione |

Tutte le hotkey si vedono e si cambiano in Impostazioni → Hotkey.

## Requisiti

- Windows 10 o 11 (64 bit); Dead by Daylight da Steam, Epic Games o Microsoft Store.
- Modalità di visualizzazione «Schermo intero in finestra» (consigliata) o «Finestra».
- Qualsiasi dimensione dello schermo, meglio da 1920×1080; in una finestra piccola su uno schermo più grande l'overlay è nascosto per impostazione predefinita. Sugli schermi ultrawide la mappa va nella banda nera accanto al gioco.

## Domande frequenti

**Posso essere bannato per questo?** Nessuno può prometterti che non succeda. Non esiste un'approvazione ufficiale per gli overlay di mappe e la decisione spetta a BHVR. Se non vuoi correre questo rischio, non usare Fog Scout.

**La mappa non si vede.** Imposta DBD su «Schermo intero in finestra» e premi «Prova overlay». Ancora niente? [Segnalalo](#segnalare-un-problema).

**La mappa non viene riconosciuta.** Controlla la lingua del gioco in Impostazioni → Rilevamento, oppure scegli la mappa nella pagina Mappe.

**Dove sono i miei dati?** In `%LOCALAPPDATA%\FogScout` (con `start.bat`: nella cartella del programma). Impostazioni → Generale → «Salva tutto (ZIP) …» ne crea una copia.

**Come lo disinstallo?** Impostazioni di Windows → App. Vengono rimossi anche i blocchi dei server creati da Fog Scout. I tuoi dati restano finché non elimini la cartella indicata sopra.

## Fair play

**Che cosa non fa:** non invia input al gioco, non accede al processo del gioco né alla sua memoria e non legge né modifica i file di gioco.

**Che cosa legge dal gioco:** solo ciò che è visibile sul tuo schermo, le informazioni sulle finestre e se il puntatore del mouse è visibile. Da questo ricava il nome della mappa, la lobby, la fine del round, i Punti Sangue e il punteggio. Se lo attivi, anche i loadout dal menu di pausa con i nomi scritti accanto (solo per abbinarli) e le fasi di gancio dei sopravvissuti; entrambi sono disattivati per impostazione predefinita.

**Che cos'altro legge, a seconda delle impostazioni:** determinati tasti e pulsanti del gamepad (disattivato per impostazione predefinita), valori di sistema, il brano in riproduzione, i tuoi screenshot di DBD su Steam e un file delle partite salvato dal browser.

**Che cosa può essere considerato un vantaggio:** Fog Scout mostra una mappa statica e ciò che si è visto sul tuo schermo, niente di nascosto. Ma loadout, fasi di gancio e timer che partono da soli (tutti disattivati per impostazione predefinita) restano visibili più a lungo che nel gioco. È più probabile che siano considerati un vantaggio rispetto alla mappa.

**Che cosa dicono le regole:** Behaviour indica il software di terze parti che dà un vantaggio sleale come motivo di ban permanente ([Game Bans](https://support.deadbydaylight.com/hc/en-us/articles/45521322753428-Game-Bans)). Non ci risulta alcuna approvazione ufficiale per gli overlay di mappe, e Fog Scout non è approvato. La decisione spetta a Behaviour. Rispettare le regole del gioco è una tua responsabilità. Tornei e leghe hanno regole proprie.

**Regioni dei server:** solo se scegli delle regioni Fog Scout modifica il file hosts di Windows, un'impostazione che vale per tutto il PC. Windows chiede i diritti di amministratore; «Consenti tutte» annulla la modifica. Non conosciamo alcuna dichiarazione di BHVR su strumenti di questo tipo; l'[EULA](https://deadbydaylight.com/eula/) vieta di interferire con la connessione ai server. Anche qui: a tuo rischio.

## Privacy

Nessun server proprio, nessun account, nessuna telemetria, nessuna pubblicità. I tuoi dati restano sul tuo PC. Fog Scout va online solo per gli aggiornamenti (GitHub), per il ping nella pagina Server (Amazon) e per i collegamenti che attivi o avvii tu. Dettagli: [`PRIVACY.md`](PRIVACY.md).

Se registri le voci di altre persone, per esempio da Discord, tutti i partecipanti alla chiamata devono essere d'accordo. Ne sei responsabile tu.

## Segnalare un problema

- **Errori:** [compila il modulo](https://github.com/senisinx/fog-scout/issues/new?template=bug.yml) e incolla il testo di «Copia diagnostica» (pagina Registro).
- **Idee e feedback:** [usa questo modulo](https://github.com/senisinx/fog-scout/issues/new?template=idea.yml) oppure scrivi nelle [Discussions](https://github.com/senisinx/fog-scout/discussions). Per entrambi serve un account GitHub.
- **Senza GitHub:** scrivi a `senisin` su Discord.
- **Le immagini di debug** possono mostrare nomi di giocatori. Guardale prima di condividerle.
- **Problemi di sicurezza:** segnalali in privato, vedi [`SECURITY.md`](SECURITY.md).

## Avvio dal codice sorgente

Per sviluppatori; tutti gli altri usino il setup. Con Python da 3.12 a 3.14 e Git, clona il repository e avvia `start.bat`. Crea un proprio ambiente e segue il ramo `main`, lo stato pubblicato. Test: `python -m pytest tests`.

## Licenza

Copyright (c) 2026 senisinx. Tutti i diritti riservati. Puoi scaricare Fog Scout gratuitamente e usarlo privatamente. Per copiare, modificare, ridistribuire o pubblicare il programma o il suo codice sorgente serve un'autorizzazione scritta. I componenti di terzi hanno licenze proprie. Valgono le condizioni in [`LICENSE`](LICENSE).

Dead by Daylight è un marchio di Behaviour Interactive. Il gioco e la sua grafica appartengono a Behaviour Interactive.

## Ringraziamenti e fonti

- **Mappe callout:** di **Lethia** e **diesermerlin** ([hens333.com/callouts](https://hens333.com/callouts/)), usate con il permesso di Hens. Il permesso vale solo per Fog Scout; per qualsiasi altro uso chiedi agli autori.
- **Nomi di mappe e reami** con le traduzioni: **Luca Fontanot**, [DBD Map Overlay](https://github.com/LucaFontanot/dbd-map-overlay), Apache License 2.0, adattati.
- **I numeri del calcolatore e le immagini di perk, oggetti, add-on e offerte:** [Dead by Daylight Wiki](https://deadbydaylight.wiki.gg). Sono stati ripresi solo numeri, nessun testo (testi della wiki: CC BY-NC-SA 4.0). Le immagini sono grafica di gioco di Behaviour Interactive Inc.; tutti i diritti appartengono a loro. Non esiste una licenza libera per esse e `LICENSE` non le comprende. Sono usate senza scopo di lucro come contenuto dei fan e vengono rimosse se il titolare dei diritti lo chiede.

Tutti i componenti e le licenze: [`THIRD_PARTY.md`](THIRD_PARTY.md).
