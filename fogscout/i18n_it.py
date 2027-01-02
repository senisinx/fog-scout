"""Italian texts (1.47): the German text of the code is the key, as in i18n_en.EN – a text missing here
shows in English (i18n.table). Made from the English texts; tests/test_i18n.py checks keys and placeholders."""
T = {
    'Alle Regionen dieses Kontinents auswählen oder abwählen': 'Seleziona o deseleziona tutte le regioni di questo continente',
    'wird erlaubt': 'sarà consentita',
    'wird gesperrt': 'sarà bloccata',
    'erlaubt': 'consentita',
    'Fog Scout läuft bereits, reagiert aber nicht (oder ist gerade beim Beenden).\n\nKurz warten und nochmal starten. Hilft das nicht: im Task-Manager unter „Details“ „{exe}“ (Fog Scout) beenden.':
        'Fog Scout è già in esecuzione ma non risponde (o si sta chiudendo).\n\nAttendi un momento e avvialo di nuovo. Se non basta: termina «{exe}» (Fog Scout) in Gestione attività alla voce «Dettagli».',
    'Fog Scout konnte nicht neu gestartet werden: Die alte Kopie läuft noch im Hintergrund.\n\nIm Task-Manager unter „Details“ „{exe}“ (Fog Scout) beenden und das Programm neu starten.':
        'Fog Scout non è riuscito a riavviarsi: la vecchia copia è ancora in esecuzione in background.\n\nTermina «{exe}» (Fog Scout) in Gestione attività alla voce «Dettagli» e avvia di nuovo il programma.',
    'Start fehlgeschlagen:':
        'Avvio non riuscito:',
    'Fog Scout wurde bisher über start.bat genutzt:\n{folder}\n\nEinstellungen, Runden, Match-Daten, Sicherungen und eigene Kartenbilder in die installierte Version übernehmen? Der alte Ordner bleibt unverändert.':
        'Finora Fog Scout veniva usato tramite start.bat:\n{folder}\n\nTrasferire impostazioni, round, dati partita, backup e immagini mappa personali nella versione installata? La vecchia cartella resta invariata.',
    'Übernahme fehlgeschlagen: {error}':
        'Trasferimento non riuscito: {error}',
    'Kein Windows: Fenstersuche, Hotkeys und Click-Through sind nur unter Windows aktiv.':
        'Non è Windows: ricerca finestra, hotkey e clic passanti funzionano solo su Windows.',
    'Bereit. {n} Maps geladen, Spielsprachen: {langs}.':
        'Pronto. {n} mappe caricate, lingue di gioco: {langs}.',
    'Bildschirm {w}×{h} ohne schwarze Balken neben dem Spielbild: Systemwerte, „Heute“ und Musik im Spiel sind ausgeschaltet (sie lägen sonst auf dem Spielbild) – einschalten auf der Seite Overlay.':
        "Schermo {w}×{h} senza barre nere accanto all'immagine di gioco: valori di sistema, «oggi» e musica nel gioco sono disattivati (finirebbero sull'immagine di gioco) – attivali nella pagina Overlay.",
    'Automatisch (Windows-Sprache)':
        'Automatica (lingua di Windows)',
    'Erkennung':
        'Rilevamento',
    'Overlay':
        'Overlay',
    'System':
        'Sistema',
    'Fehler':
        'Errore',
    'automatisch':
        'automatico',
    'oben links':
        'in alto a sinistra',
    'oben rechts':
        'in alto a destra',
    'unten links':
        'in basso a sinistra',
    'unten rechts':
        'in basso a destra',
    'eigene Position':
        'posizione personalizzata',
    'Karte ein/aus':
        'Mappa on/off',
    'Layout-Variante':
        'Variante layout',
    'Bildschirm scannen':
        'Scansiona schermo',
    'Vorherige Map':
        'Mappa precedente',
    'Nächste Map':
        'Mappa successiva',
    'Grösser':
        'Più grande',
    'Kleiner':
        'Più piccola',
    'Mit Maus verschieben':
        'Sposta col mouse',
    'Noch keine Map':
        'Ancora nessuna mappa',
    'Karte ausblenden':
        'Nascondi mappa',
    'Karte einblenden':
        'Mostra mappa',
    'Scannen':
        'Scansiona',
    'Overlay testen':
        'Prova overlay',
    'Test beenden':
        'Termina prova',
    'Bild hinzufügen …':
        'Aggiungi immagine …',
    'Zuordnen …':
        'Assegna …',
    'Server':
        'Server',
    'Einstellungen':
        'Impostazioni',
    'Layout {n} von {total}':
        'Layout {n} di {total}',
    '(unsicher)':
        '(incerto)',
    'manuell gewählt':
        'scelta a mano',
    'per Scan gefunden':
        'trovata con la scansione',
    'Letzte Runde: {time}':
        'Ultimo round: {time}',
    'Unbekannte Map gelesen: „{text}“':
        'Letta mappa sconosciuta: «{text}»',
    'Im Menü – Karte pausiert ({map})':
        'In un menu – mappa in pausa ({map})',
    'Runde vorbei – wartet auf das nächste Match':
        'Round finito – in attesa della prossima partita',
    'Karte ausgeblendet ({map})':
        'Mappa nascosta ({map})',
    'Wartet auf DBD':
        'In attesa di DBD',
    'DBD läuft – automatische Erkennung ist aus (Map von Hand wählen)':
        'DBD è in esecuzione – rilevamento automatico disattivato (scegli la mappa a mano)',
    'Wartet auf das nächste Match':
        'In attesa della prossima partita',
    'Simulation – wartet auf das Map-Banner':
        'Simulazione – in attesa del banner della mappa',
    'Im Match: {map}':
        'In partita: {map}',
    'Karte eingeblendet':
        'Mappa mostrata',
    'Kartenbild hinzufügen …':
        'Aggiungi immagine mappa …',
    'eigenes Bild für eine Map (Hintergrund wird entfernt)':
        "un'immagine personale per una mappa (lo sfondo viene rimosso)",
    'Eigene Bilder':
        'Immagini personali',
    'Position':
        'Posizione',
    'Zurücksetzen':
        'Ripristina',
    'Horizontal':
        'Orizzontale',
    'Vertikal':
        'Verticale',
    'Fertig':
        'Fatto',
    '0 % = links/oben, 100 % = rechts/unten':
        '0 % = sinistra/alto, 100 % = destra/basso',
    'Karte im schwarzen Rand halten':
        'Tieni la mappa nella barra nera',
    'Darstellung':
        'Aspetto',
    'Grösse':
        'Dimensione',
    'Karte im Overlay eingeblendet.':
        "Mappa mostrata nell'overlay.",
    'Karte im Overlay aus – es werden nur Timer, Ort und Ping angezeigt.':
        "Mappa nell'overlay disattivata – vengono mostrati solo timer, posizione e ping.",
    'nichts anzuzeigen':
        'niente da mostrare',
    'Für diese Map zurücksetzen':
        'Ripristina per questa mappa',
    'eigene Grösse {n} % (Hotkeys/Strg+Mausrad)':
        'dimensione propria {n} % (hotkey/Ctrl+rotellina)',
    'gedreht um {deg}°':
        'ruotata di {deg}°',
    'Killer':
        'Killer',
    'Survivor':
        'Sopravvissuto',
    'Rolle':
        'Ruolo',
    'Rolle: {role}':
        'Ruolo: {role}',
    'Alle Rollen':
        'Tutti i ruoli',
    'Custom Game':
        'Partita personalizzata',
    'Custom Games':
        'Partite personalizzate',
    'Farming':
        'Farming',
    'Stil':
        'Stile',
    'Original':
        'Originale',
    'Dunkel':
        'Scuro',
    'Die Karten mit lila Boden, wie sie mitgeliefert werden – gilt auch im Spiel.':
        'Le mappe con il pavimento viola, così come sono – vale anche nel gioco.',
    'Klassisch':
        'Classico',
    'Glas-Karten':
        'Schede in vetro',
    'Chips & Icons':
        'Chip e icone',
    'Minimal Line':
        'Linea minimale',
    'SYSTEM':
        'SISTEMA',
    'Farming an/aus':
        'Farming attivo/disattivato',
    'Farming-Runden':
        'Round di farming',
    'Runden ohne Crossplay als Farming zählen':
        'Conta i round senza cross-play come farming',
    'Alle Runden auf':
        'Tutti i round on',
    'Farming-Runden zählen in der Statistik mit, „Farming ausblenden“ hält sie heraus. Fog Scout erkennt sie an ausgeschaltetem Crossplay oder an der gewählten Region. Einzelne Runden änderst du unter „Letzte Runden“.':
        'I round di farming contano nelle statistiche, «Nascondi farming» li esclude. Fog Scout li riconosce dal crossplay disattivato o dalla regione scelta. I singoli round si cambiano in «Ultimi round».',
    '{map} ({when}) zählt jetzt als Farming-Runde.':
        '{map} ({when}) ora conta come round di farming.',
    '{map} ({when}) zählt wieder als normale Runde.':
        '{map} ({when}) conta di nuovo come round normale.',
    'Hinweis: Runden auf {region} zählen laut Einstellung weiter als Farming.':
        "Nota: i round su {region} contano comunque come farming per via dell'impostazione.",
    'Crossplay war aus – die Runde zählt als Farming-Runde.':
        'Il cross-play era disattivato – il round conta come round di farming.',
    'Crossplay war aus, die Lobby sah aus wie ein Custom Game – die Runde zählt als Farming-Runde, sobald die Stats-Seite sie als öffentliches Match zeigt.':
        'Il cross-play era disattivato e la lobby sembrava una partita personalizzata – il round conta come round di farming non appena la pagina delle statistiche lo mostra come partita pubblica.',
    '{off} von {n} Blicken mit Kreuz':
        '{off} di {n} controlli con la croce',
    'letzter Blick':
        'ultimo controllo',
    'Crossplay ist aus ({looks}) – die nächste Runde zählt als Farming-Runde.':
        'Il cross-play è disattivato ({looks}) – il prossimo round conta come round di farming.',
    'Crossplay ist an ({looks}) – keine Farming-Runde.':
        'Il cross-play è attivo ({looks}) – nessun round di farming.',
    'Als Custom Game erkannt – die Runde zählt nicht als Farming (unter „Letzte Runden“ mit „Farming an/aus“ korrigierbar).':
        'Riconosciuta come partita personalizzata – il round non conta come farming (correggilo in «Ultimi round» con «Farming on/off»).',
    'Keine Lobby zur Runde ({why}) – sie zählt nicht als Farming.':
        'Nessuna lobby per questo round ({why}) – non conta come farming.',
    'Lobby zu alt':
        'lobby troppo vecchia',
    'Lobby nicht gesehen':
        'lobby non vista',
    'Diese Runde als Farming-Runde zählen bzw. wieder als normale Runde – Farming-Runden zählen überall mit, bis „Farming ausblenden“ sie heraushält; der Reiter „Farming“ listet sie immer. Runden auf der Farming-Region (Einstellungen → Match-Daten) bleiben Farming.':
        'Conta questo round come round di farming o di nuovo come round normale – i round di farming contano ovunque finché «Nascondi farming» non li esclude; la scheda «Farming» li elenca sempre. I round nella regione di farming (Impostazioni → Dati partita) restano farming.',
    'Farming ausblenden':
        'Nascondi farming',
    'An: Farming-Runden (Crossplay aus, Farming-Region, Farming-Gegner) bleiben aus Statistik, Aufnahmen und Clips draussen – ein Schalter für alle drei. Aus: sie zählen wie jede andere Runde. Der Reiter Statistik → Farming zeigt sie immer.':
        'On: i round di farming (cross-play disattivato, regione di farming, partner di farming) restano fuori da statistiche, registrazioni e clip – un solo interruttore per tutti e tre. Off: contano come qualsiasi altro round. La scheda Statistiche → Farming li mostra sempre.',
    'Zeigt die Lobby die Weltkugel mit rotem Kreuz (Crossplay aus), zählt die nächste Runde als Farming-Runde.':
        'Se la lobby mostra il globo con la croce rossa (cross-play disattivato), il prossimo round conta come round di farming.',
    'Custom Game – keine Wartezeit.':
        'Partita personalizzata – nessun tempo di attesa.',
    'Suche läuft: {time}':
        'Ricerca: {time}',
    'Suche nach einem Match gestartet.':
        'Ricerca di una partita avviata.',
    'Lobby verlassen – sie zählt für keine Runde.':
        'Lobby abbandonata – non conta per nessun round.',
    'Suche abgebrochen.':
        'Ricerca annullata.',
    'Lobby gefunden nach {time}{role}.':
        'Lobby trovata dopo {time}{role}.',
    'Lobby gefunden{role}.':
        'Lobby trovata{role}.',
    'Lobby nur kurz gesehen – Rolle und Crossplay von dort, ohne Wartezeit.':
        'Lobby vista solo brevemente – ruolo e cross-play da lì, nessun tempo di attesa.',
    'Wartezeit {time}':
        'atteso {time}',
    '{n}× Aussetzer':
        '{n}× interruzioni',
    'Survivor-Liste im Match: gespielt als {role} (nicht wie in der Lobby gelesen).':
        'Lista dei sopravvissuti in partita: giocato come {role} (non come letto nella lobby).',
    'Ergebnisbildschirm (zweiter Blick): gespielt als {role}.':
        'Schermata dei risultati (secondo controllo): giocato come {role}.',
    'Ergebnisbildschirm: gespielt als {role}.':
        'Schermata dei risultati: giocato come {role}.',
    'Wartezeit':
        'Tempo di attesa',
    'Regionen':
        'Regioni',
    'Markierte Runde:':
        'Round selezionato:',
    'Benachrichtigungen':
        'Notifiche',
    'Runde auf {map} nicht gezählt: ihr Ende wurde nicht erkannt.':
        'Round su {map} non contato: la sua fine non è stata rilevata.',
    'Runde gespeichert, die vorher nicht geschrieben werden konnte.':
        'Salvato un round che prima non era stato possibile scrivere.',
    'Zu lang für {mb} MB: höchstens {limit} s passen, dieser Clip hat {seconds} s – kürzer schneiden oder ein grösseres Ziel wählen.':
        'Troppo lungo per {mb} MB: ci stanno al massimo {limit} s, questa clip dura {seconds} s – accorciala o scegli un obiettivo più grande.',
    'Die Datei wurde trotz zweitem Versuch grösser als {mb} MB und wurde nicht gespeichert – kürzer schneiden oder ein grösseres Ziel wählen.':
        'Anche al secondo tentativo il file è risultato più grande di {mb} MB e non è stato salvato – accorcia la clip o scegli un obiettivo più grande.',
    '⚠ zu lang für {mb} MB (höchstens {limit} s)':
        '⚠ troppo lungo per {mb} MB (al massimo {limit} s)',
    'Alle Einstellungen durch die aus der Datei ersetzen – auch deine Notizen je Map und Killer, Favoriten und Schnitt-Vorlagen? Eine Kopie der jetzigen Einstellungen kommt vorher nach {folder}. Das Programm startet danach neu.':
        'Sostituire tutte le impostazioni con quelle del file – anche le tue note per mappa e killer, i preferiti e i modelli di montaggio? Prima una copia delle impostazioni attuali va in {folder}. Il programma si riavvia dopo.',
    'Die Einstellungen konnten nicht gesichert werden – nichts importiert ({error}).':
        'Non è stato possibile salvare una copia delle impostazioni – nulla importato ({error}).',
    'Einstellungen vor dem Import gesichert: {name}':
        'Impostazioni salvate prima dell\'importazione: {name}',
    'settings.json ist von einem anderen Programm gesperrt – diese Sitzung läuft mit Standardwerten und speichert nichts, die Datei bleibt unverändert. Nach dem Ende der Sperre Fog Scout neu starten.':
        'settings.json è bloccato da un altro programma – questa sessione usa i valori predefiniti e non salva nulla, il file resta invariato. Riavvia Fog Scout quando il blocco è finito.',
    'Einstellungen gesperrt':
        'Impostazioni bloccate',
    'Ein Projektstand von {when} wurde beim Speichern unterbrochen und nicht geöffnet. Der Stand davor liegt in den Sicherungen.':
        'Il salvataggio di uno stato del progetto del {when} è stato interrotto e non è stato aperto. Lo stato precedente è nei backup.',
    'Inzwischen liegt dort eine Projektdatei – nichts wiederhergestellt.':
        'Nel frattempo lì c\'è un file di progetto – nulla ripristinato.',
    'Einstellungen exportieren …':
        'Esporta impostazioni …',
    'Einstellungen importieren …':
        'Importa impostazioni …',
    'Einstellungen exportieren':
        'Esporta impostazioni',
    'Einstellungen importieren':
        'Importa impostazioni',
    'Export fehlgeschlagen: {error}':
        'Esportazione non riuscita: {error}',
    'Einstellungen gesichert: {path}':
        'Impostazioni salvate: {path}',
    'Das ist keine Einstellungsdatei von Fog Scout ({error}).':
        'Questo non è un file di impostazioni di Fog Scout ({error}).',
    'Die Schnitt-Vorlagen aus der Datei liessen sich nicht prüfen – die bisherigen bleiben.':
        'Non è stato possibile controllare i modelli di montaggio del file – restano quelli attuali.',
    'Einstellungen importiert aus {path}.':
        'Impostazioni importate da {path}.',
    'Bitte das Programm jetzt neu starten.':
        'Riavvia ora il programma.',
    'Speichert alle Einstellungen in eine Datei: Hotkeys, Grösse und Drehung pro Map, eigene Map-Zuordnungen, Overlay, Regionen … Die Statistik (rounds.jsonl) gehört nicht dazu.':
        'Salva tutte le impostazioni in un file: hotkey, dimensione e rotazione per mappa, assegnazioni personali delle mappe, overlay, regioni … Le statistiche (rounds.jsonl) non ne fanno parte.',
    'Lädt eine exportierte Einstellungsdatei und startet das Programm neu. Fehlende Werte (ältere Sicherung) bekommen ihren Standard.':
        'Carica un file di impostazioni esportato e riavvia il programma. I valori mancanti (backup più vecchio) ricevono il loro valore predefinito.',
    'Ton und Meldung, wenn eine Lobby gefunden wurde':
        'Suono e notifica quando è stata trovata una lobby',
    'Erinnern, wenn der Lobby-Countdown abläuft und READY noch nicht gedrückt ist':
        'Avvisami quando il conto alla rovescia della lobby sta per scadere e READY non è ancora premuto',
    'Nur wenn DBD nicht das aktive Fenster ist':
        'Solo quando DBD non è la finestra attiva',
    'Ohne Dead by Daylight kommen die Meldungen von Windows. Läuft das Spiel, zeigt Fog Scout ein eigenes Fenster unten rechts – Windows blendet seine beim Spielen aus.':
        'Senza Dead by Daylight le notifiche arrivano da Windows. Mentre il gioco è in esecuzione, Fog Scout mostra una propria finestra in basso a destra – Windows nasconde le sue durante il gioco.',
    'Meldung testen':
        'Prova notifica',
    'Zeigt die Meldung und spielt den Ton – so siehst du, wo sie erscheint.':
        'Mostra la notifica e riproduce il suono – così vedi dove compare.',
    'Lobby gefunden':
        'Lobby trovata',
    'nach {time}':
        'dopo {time}',
    'READY drücken.':
        'Premi READY.',
    'Lobby startet gleich':
        'La lobby inizia a breve',
    'Noch {n} s – READY ist noch nicht gedrückt.':
        'Mancano {n} s – READY non è ancora premuto.',
    'Lobby-Countdown läuft ab, READY ist noch nicht gedrückt.':
        'Il conto alla rovescia della lobby sta per scadere, READY non è premuto.',
    'Ø Ping':
        'Ping medio',
    'Spielt einen Hinweiston und zeigt eine Windows-Meldung, sobald DBD eine Lobby gefunden hat – praktisch, wenn du während der Suche etwas anderes machst.':
        'Riproduce un suono e mostra una notifica di Windows appena DBD ha trovato una lobby – utile se fai altro durante la ricerca.',
    'Noch einmal melden, wenn der Countdown der Lobby unter 15 s fällt und du READY nicht gedrückt hast.':
        'Avvisa di nuovo quando il conto alla rovescia della lobby scende sotto i 15 s e non hai premuto READY.',
    'Keine Meldung, solange DBD im Vordergrund ist – dann siehst du die Lobby ja selbst.':
        'Nessuna notifica mentre DBD è in primo piano – in quel caso vedi la lobby da solo.',
    'Bilanz der Sitzung zeigen, wenn DBD beendet wurde':
        'Mostra i numeri della sessione quando DBD viene chiuso',
    'Etwa 15 s nachdem DBD geschlossen wurde: eine Meldung mit den Runden der Sitzung, der Spielzeit und – mit Match-Daten – Ø Kills, Entkommen und Bloodpoints. Steht auch im Log.':
        'Circa 15 s dopo la chiusura di DBD: una notifica con i round della sessione, il tempo di gioco e – con i dati partita – Ø uccisioni, fughe e Punti Sangue. Anche nel log.',
    'Sitzung beendet':
        'Sessione finita',
    '1 Runde':
        '1 round',
    '{bp} BP':
        '{bp} BP',
    'Melden, wenn eine Runde keine Blutpunkte gebracht hat (Cap erreicht)':
        'Avvisa quando un round non ha portato Punti Sangue (limite raggiunto)',
    'Fog Scout liest in der Lobby den Blutpunkte-Stand oben rechts. Ist er nach einer gezählten Runde derselbe wie davor, ist das Cap erreicht (normal 5 Millionen, nach Tome-Belohnungen auch mehr) – die Punkte der Runde sind verfallen. Ton und Meldung kommen auch, wenn DBD im Vordergrund ist; Custom Games zählen nicht.':
        'Fog Scout legge il saldo dei Punti Sangue in alto a destra nella lobby. Se dopo un round contato è uguale a prima, il limite è raggiunto (di norma 5 milioni, di più dopo le ricompense dei Tomi) – i punti del round vanno persi. Suono e notifica arrivano anche mentre DBD è in primo piano; le partite personalizzate non contano.',
    'Blutpunkte unverändert: {bp} vor und nach der Runde – das Cap ist erreicht, die Punkte dieser Runde sind verfallen.':
        'Punti Sangue invariati: {bp} prima e dopo il round – il limite è raggiunto, i punti di questo round sono persi.',
    'Blutpunkte-Cap erreicht':
        'Limite di Punti Sangue raggiunto',
    '{bp} BP vor und nach der Runde – im Blutnetz ausgeben, sonst bringt auch die nächste Runde nichts.':
        '{bp} BP prima e dopo il round – spendili nella Rete Sanguinaria, altrimenti anche il prossimo round non porterà nulla.',
    'Blutpunkte: +{gain} in dieser Runde, Stand {bp}.':
        'Punti Sangue: +{gain} in questo round, saldo {bp}.',
    'Blutpunkte: Stand {bp} nach der Runde, vorher {before}.':
        'Punti Sangue: saldo {bp} dopo il round, {before} prima.',
    'BP-Stand':
        'Saldo BP',
    'Aussetzer':
        'Blocchi',
    'Alles sichern (ZIP) …':
        'Salva tutto (ZIP) …',
    'Aus Sicherung wiederherstellen (ZIP) …':
        'Ripristina da backup (ZIP) …',
    'Aus Sicherung wiederherstellen':
        'Ripristina da backup',
    'Führt eine Sicherung von „Alles sichern“ mit den jetzigen Daten zusammen: Runden, Match-Daten, Kartenbilder und Banner, die fehlen, kommen dazu – Vorhandenes bleibt, wie es ist. Zeigt vorher, was dazukommt. Die Einstellungen der Sicherung nur auf eigene Rückfrage.':
        "Unisce un backup di «Salva tutto» con i dati che hai ora: round, dati partita, immagini mappa e banner mancanti vengono aggiunti – ciò che c'è già resta com'è. Prima mostra cosa verrebbe aggiunto. Le impostazioni del backup solo con una domanda a parte.",
    'Während einer Runde nicht möglich – nach dem Rundenende noch einmal.':
        'Non possibile durante un round – riprova quando è finito.',
    'Das ist keine Sicherung von Fog Scout ({error}).':
        'Questo non è un backup di Fog Scout ({error}).',
    '{rounds} Runden, {lost} nicht gezählte Runden, {matches} Matches, {files} Bilder/Banner':
        '{rounds} round, {lost} round non contati, {matches} partite, {files} immagini/banner',
    'fehlende Angaben zu {n} Matches':
        'dati mancanti di {n} partite',
    'Alles aus der Sicherung ist schon da – nichts hinzuzufügen.':
        "Tutto ciò che è nel backup c'è già – niente da aggiungere.",
    'Aus der Sicherung hinzufügen: {what}. Schon vorhanden (bleibt, wie es ist): {known}. Vorher kommt eine Kopie der Runden und Match-Daten nach backup/.':
        "Aggiungi dal backup: {what}. Già presente (resta com'è): {known}. Prima viene salvata una copia dei round e dei dati partita in backup/.",
    'Zusammenführen':
        'Unisci',
    'Wiederherstellen fehlgeschlagen: {error}':
        'Ripristino non riuscito: {error}',
    'Aus der Sicherung hinzugefügt: {what}.':
        'Aggiunto dal backup: {what}.',
    'Einstellungen der Sicherung nicht lesbar: {error}':
        'Impossibile leggere le impostazioni del backup: {error}',
    'Die Sicherung enthält auch Einstellungen – übernehmen ersetzt die aktuellen.':
        'Il backup contiene anche impostazioni – prenderle sostituisce quelle attuali.',
    'Installation prüfen':
        'Verifica installazione',
    'Prüft, ob alle Teile des Programms da sind und laufen.':
        'Controlla che tutte le parti del programma siano presenti e funzionino.',
    'Alles in Ordnung – {n} Prüfungen bestanden.':
        'Tutto a posto – {n} controlli superati.',
    'Fehler gefunden – Einzelheiten im Log.':
        'Problemi trovati – dettagli nel log.',
    'Keine weiteren Einzelheiten.':
        'Nessun altro dettaglio.',
    '{n}× nennt die Stats-Seite kein Ergebnis – das zählt nicht.':
        '{n}× la pagina delle statistiche non indica alcun risultato – non viene contato.',
    'Installation wird geprüft …':
        "Verifica dell'installazione …",
    'Installation prüfen – Fehler: {line}':
        'Verifica installazione – errore: {line}',
    '{n} von {total} Prüfungen fehlgeschlagen – Einzelheiten im Log. Eine Neuinstallation (Setup erneut ausführen) behebt fehlende Dateien meist.':
        '{n} di {total} controlli non superati – dettagli nel log. Reinstallare (eseguire di nuovo il setup) di solito ripristina i file mancanti.',
    'Alle {n} Prüfungen bestanden: {names}.':
        'Tutti i {n} controlli superati: {names}.',
    'Installation prüfen: {text}':
        'Verifica installazione: {text}',
    'Prüft, ob alles da ist und läuft: Programmdateien, Kartenbilder, Bibliotheken, alle Module, Telemetrie aus, Texterkennung, ffmpeg, Qt – derselbe Selbsttest wie bei jedem Build. Läuft als eigener Prozess, Ergebnis im Log.':
        'Controlla che tutto sia presente e funzioni: file del programma, immagini mappa, librerie, ogni modulo, telemetria disattivata, riconoscimento del testo, ffmpeg, Qt – lo stesso autocontrollo di ogni build. Gira come processo a sé, risultato nel log.',
    'Alles sichern':
        'Salva tutto',
    'Gesichert: {n} Dateien in {path}':
        'Salvati: {n} file in {path}',
    'Sichern fehlgeschlagen: {error}':
        'Backup non riuscito: {error}',
    'Packt Runden, Match-Daten, die Einstellungen (ohne Passwörter und PC-eigene Werte), eigene Kartenbilder und den Banner-Korpus in eine ZIP-Datei – zum Aufbewahren oder für einen anderen PC. Aufnahmen und Logs bleiben draussen.':
        'Mette round, dati partita, impostazioni (senza password e valori propri di questo PC), immagini mappa personali e il corpus dei banner in un unico file ZIP – da conservare o per un altro PC. Registrazioni e log restano fuori.',
    'Spielmodus':
        'Modalità di gioco',
    'Eigener Charakter':
        'Personaggio proprio',
    'Herkunft':
        'Origine',
    'nur Match-Daten':
        'solo dati partita',
    'Eigene Perks':
        'Perk propri',
    'JSON (für eigene Auswertungen)':
        'JSON (per analisi personali)',
    'Eine Liste mit einem Objekt je Runde, die Spaltentitel als Schlüssel – für eigene Auswertungen (Python, Tabellen, jq).':
        'Un elenco con un oggetto per round, i titoli delle colonne come chiavi – per analisi personali (Python, fogli di calcolo, jq).',
    'Rolle für {map} ({when}) auf {role} geändert.':
        'Ruolo per {map} ({when}) cambiato in {role}.',
    'Rolle konnte nicht gespeichert werden: {error}':
        'Impossibile salvare il ruolo: {error}',
    'Diese Runde als Killer-Runde zählen (falls die Erkennung falsch lag).':
        'Conta questo round come round da Killer (se il rilevamento era sbagliato).',
    'Diese Runde als Survivor-Runde zählen (falls die Erkennung falsch lag).':
        'Conta questo round come round da Sopravvissuto (se il rilevamento era sbagliato).',
    'Diese Runde als Custom Game zählen – sie fliesst dann nicht in die Wartezeit ein.':
        'Conta questo round come partita personalizzata – viene quindi escluso dal tempo di attesa.',
    'Noch keine Wartezeiten in dieser Auswahl.':
        'Ancora nessun tempo di attesa in questa selezione.',
    'nach Wochentag':
        'per giorno della settimana',
    'nach Uhrzeit':
        'per ora del giorno',
    'nach Region':
        'per regione',
    'Wann/Wo':
        'Quando/dove',
    'Ø Wartezeit':
        'Attesa media',
    'Kürzeste':
        'Più breve',
    'Warten':
        'Attesa',
    'Uhr':
        'h',
    'Montag':
        'Lunedì',
    'Dienstag':
        'Martedì',
    'Mittwoch':
        'Mercoledì',
    'Donnerstag':
        'Giovedì',
    'Freitag':
        'Venerdì',
    'Samstag':
        'Sabato',
    'Sonntag':
        'Domenica',
    'Gemessen von „CANCEL“ (Suche läuft) bis zur gefundenen Lobby – nur wenn das Programm die Suche gesehen hat. Custom Games haben keine Wartezeit.':
        'Misurato da «CANCEL» (ricerca) fino alla lobby trovata – solo se il programma ha visto la ricerca. Le partite personalizzate non hanno tempo di attesa.',
    'Map-Namen oben einfügen (wie bei den mitgelieferten Karten)':
        'Metti il nome della mappa in alto (come nelle mappe incluse)',
    'Das Bild hat oben schon einen Namen – es wird keiner hinzugefügt.':
        "L'immagine ha già un nome in alto – non ne viene aggiunto un altro.",
    'Schreibt den Map-Namen weiss mit Schatten über die Karte, im Stil der mitgelieferten Karten. Hat das Bild oben schon einen Namen, passiert nichts. Beim Drehen bleibt der Name aufrecht.':
        "Scrive il nome della mappa in bianco con un'ombra sopra la mappa, nello stile delle mappe incluse. Se l'immagine ha già un nome in alto, non succede nulla. Il nome resta dritto quando la mappa viene ruotata.",
    'Drehen':
        'Ruota',
    'Karte drehen':
        'Ruota mappa',
    'Etage wechseln':
        'Cambia piano',
    'Beide Etagen':
        'Entrambi i piani',
    'Etage {n} von {total}':
        'Piano {n} di {total}',
    'Diese Map hat nur eine Etage.':
        'Questa mappa ha un solo piano.',
    'Wechselt die Anzeige bei Karten mit Etagen (Midwich): beide untereinander → unten → oben → beide. Gilt bis zur nächsten Map.':
        "Cambia ciò che mostrano le mappe con piani (Midwich): entrambi uno sotto l'altro → inferiore → superiore → entrambi. Vale fino alla prossima mappa.",
    'Etagen untereinander zeigen':
        "Mostra i piani uno sotto l'altro",
    'An: Karten mit Etagen (Midwich) zeigen alle Etagen untereinander, oben über unten – jede so gross wie eine normale Karte, soweit der Platz reicht. Aus: Sie starten mit der unteren Etage. Der Knopf „Etage“ oder der Hotkey schaltet jederzeit um.':
        "On: le mappe con piani (Midwich) mostrano tutti i piani uno sotto l'altro, il superiore sopra l'inferiore – ognuno grande come una mappa normale, per quanto lo spazio lo consente. Off: iniziano con il piano inferiore. Il pulsante «Piano» o l'hotkey cambia in qualsiasi momento.",
    '{map} um {deg}° gedreht.':
        '{map} ruotata di {deg}°.',
    'Drehung für {map} entfernt.':
        'Rotazione per {map} rimossa.',
    'Dreht die angezeigte Karte um 90° im Uhrzeigersinn (für jede Map gemerkt). Der Map-Name darüber bleibt aufrecht, die Zahlen in der Karte drehen sich mit.':
        'Ruota la mappa mostrata di 90° in senso orario (memorizzato per ogni mappa). Il nome della mappa sopra resta dritto, i numeri dentro la mappa ruotano con essa.',
    'Eigene Grösse für {map} entfernt – es gilt wieder der Schieberegler.':
        'Dimensione propria per {map} rimossa – vale di nuovo il cursore.',
    'Entfernt eigene Grösse und Drehung der angezeigten Map – danach gilt wieder der Schieberegler für alle Maps.':
        'Rimuove la dimensione propria e la rotazione della mappa mostrata – vale di nuovo il cursore per tutte le mappe.',
    'Deckkraft':
        'Opacità',
    'Nur zeigen, wenn DBD das aktive Fenster ist':
        'Mostra solo mentre DBD è la finestra attiva',
    'Map-Namen über der Karte anzeigen':
        'Mostra il nome della mappa sopra la mappa',
    'Rundentimer unter der Karte anzeigen':
        'Mostra il timer del round sotto la mappa',
    'Transparenter Rand um die Karte':
        'Bordo trasparente intorno alla mappa',
    'Map beim Match-Start automatisch erkennen':
        "Rileva la mappa automaticamente all'inizio di una partita",
    'Overlay ausblenden, sobald ich nicht mehr in der Runde bin':
        "Nascondi l'overlay appena sono fuori dal round",
    'erkennt Ergebnisbildschirm, Lobby/Menüs, Ladebildschirm und geschlossenes DBD':
        'rileva schermata dei risultati, lobby/menu, schermata di caricamento e chiusura di DBD',
    'Overlay pausieren, solange ein DBD-Menü offen ist':
        "Metti in pausa l'overlay mentre è aperto un menu di DBD",
    'erkannt am sichtbaren Mauszeiger (ESC-Menü, Ergebnisbildschirm, Lobby)':
        'rilevato dal puntatore del mouse visibile (menu ESC, schermata dei risultati, lobby)',
    'Spielsprache (Map-Namen)':
        'Lingua di gioco (nomi delle mappe)',
    'Erweitert':
        'Avanzate',
    'Erweitert (Fehlersuche)':
        'Avanzate (risoluzione problemi)',
    'Technik':
        'Tecnico',
    'Punkte der Score Events oben rechts zählen': 'Conta i punti degli eventi di punteggio in alto a destra',
    'im Match bis zu 4 Blicke pro Sekunde auf die Ecke; die Punkte je Kategorie kommen zur Runde': "in partita fino a 4 sguardi al secondo sull'angolo; i punti per categoria vengono salvati con la partita",
    'Liest im Match die Score Events oben rechts (Name, Punkte, Kategorie am Symbol, Füllstand des Rings) und zählt jede einmal – die Punkte je Kategorie stehen danach bei der Runde.': "In partita legge gli eventi di punteggio in alto a destra (nome, punti, categoria dall'icona, riempimento dell'anello) e conta ciascuno una volta – i punti per categoria restano poi con la partita.",
    'Punkte dieser Runde (gezählt, oben rechts): {points}': 'Punti di questa partita (contati, in alto a destra): {points}',
    'Auch erkennen, wenn andere Fenster über DBD liegen':
        'Rileva anche quando altre finestre coprono DBD',
    'Fensteraufnahme wie bei OBS, nur solange DBD im Hintergrund ist':
        'cattura finestra come OBS, solo mentre DBD è in background',
    'Scans/Sek.':
        'Scansioni/s',
    'Rundenende-Erkennung: {state}':
        'Rilevamento fine round: {state}',
    'Debug-Bilder speichern':
        'Salva immagini di debug',
    'Banner jeder Erkennung für „Erkennung prüfen“ sammeln':
        'Conserva il banner di ogni rilevamento per «Verifica rilevamento»',
    '{n} Banner gesammelt':
        '{n} banner conservati',
    '1 Banner gesammelt':
        '1 banner conservato',
    'letzte Prüfung: {hits} von {total} erkannt':
        'ultima verifica: {hits} di {total} riconosciuti',
    'Erkennung prüfen':
        'Verifica rilevamento',
    'Korpus exportieren …':
        'Esporta corpus …',
    'Korpus exportieren':
        'Esporta corpus',
    'Korpus-Ordner öffnen':
        'Apri cartella corpus',
    'Noch keine Banner gesammelt – sie kommen mit jeder erkannten Map.':
        'Ancora nessun banner conservato – arrivano con ogni mappa rilevata.',
    'Erkennung prüfen: {n} Banner werden neu gelesen …':
        'Verifica rilevamento: rilettura di {n} banner …',
    'Erkennung prüfen fehlgeschlagen: {error}':
        'Verifica rilevamento non riuscita: {error}',
    '{hits} von {total} Bannern wieder erkannt ({seconds} s).':
        '{hits} di {total} banner riconosciuti di nuovo ({seconds} s).',
    '{n} nicht lesbar.':
        '{n} illeggibili.',
    'Erkennung prüfen: {text}':
        'Verifica rilevamento: {text}',
    'Erkennung prüfen – {stamp}: erwartet {want}, gelesen „{read}“ → {got}':
        'Verifica rilevamento – {stamp}: previsto {want}, letto «{read}» → {got}',
    'Die Treffer, die fehlen, stehen im Log.':
        'I banner non riconosciuti sono nel log.',
    'Korpus exportiert: {n} Dateien nach {path}':
        'Corpus esportato: {n} file in {path}',
    'Korpus exportieren fehlgeschlagen: {error}':
        'Esportazione del corpus non riuscita: {error}',
    'Speichert bei jeder erkannten Map den Ausschnitt um die Banner-Linie (Name und Realm) im Datenordner unter corpus/, höchstens 300 Stück – die Grundlage für „Erkennung prüfen“. Der Ausschnitt kann den linken HUD-Rand mit Spielernamen zeigen; er bleibt auf diesem PC.':
        "Conserva, per ogni mappa rilevata, la parte intorno alla linea del banner (nome e Realm) nella cartella dati sotto corpus/, al massimo 300 – la base di «Verifica rilevamento». La parte può mostrare il bordo sinistro dell'HUD con nomi dei giocatori; resta su questo PC.",
    'Liest alle gesammelten Banner mit der Erkennung neu und zählt, wie viele wieder die gespeicherte Map ergeben – nach einem Update oder einer geänderten Spielsprache. Läuft im Hintergrund, Ergebnis im Log.':
        'Rilegge tutti i banner conservati con il rilevamento e conta quanti restituiscono di nuovo la mappa salvata – dopo un aggiornamento o un cambio di lingua di gioco. Gira in background, risultato nel log.',
    'Packt alle gesammelten Banner mit ihren Angaben in eine ZIP-Datei – z. B. um sie für die Tests des Projekts weiterzugeben. Vorher die Bilder ansehen: sie können Spielernamen zeigen.':
        'Mette tutti i banner conservati con i loro dettagli in un file ZIP – ad es. per darli ai test del progetto. Guarda prima le immagini: possono mostrare nomi dei giocatori.',
    'Öffnet den Ordner corpus/ im Datenordner.':
        'Apre la cartella corpus/ nella cartella dati.',
    'Bildschirm jetzt scannen':
        'Scansiona lo schermo ora',
    'Diagnose kopieren':
        'Copia diagnostica',
    'Serverregionen':
        'Regioni server',
    'Haken: Hier sucht DBD gerade. Schloss: gesperrt. Umrandet: deine Auswahl. Sie gilt, sobald du sie anwendest und DBD neu startest.':
        'Segno di spunta: DBD sta cercando qui. Lucchetto: bloccata. Bordata: la tua scelta. Vale appena la applichi e riavvii DBD.',
    'Region':
        'Regione',
    'Ping messen':
        'Misura ping',
    'Auswahl anwenden':
        'Applica selezione',
    'Alles freigeben':
        'Consenti tutte',
    'Mit einem VPN kannst du trotzdem woanders landen. BHVR hat solche Programme weder erlaubt noch verboten – du entscheidest selbst.':
        'Con una VPN puoi comunque finire altrove. BHVR non ha né consentito né vietato programmi come questo – decidi tu.',
    'Warte auf Windows (Administratorrechte) …':
        'In attesa di Windows (diritti di amministratore) …',
    'Aus':
        'Disattivato',
    'DBD läuft mit {w}×{h}, kleiner als 1920×1080: Lobby-Knopf und Killername werden unsicherer gelesen, die Map kaum. Wenn möglich das Fenster grösser ziehen.':
        'DBD gira a {w}×{h}, meno di 1920×1080: il pulsante della lobby e il nome del Killer vengono letti con meno sicurezza, la mappa quasi come sempre. Se possibile, ingrandisci la finestra.',
    'DBD-Fenster ist schmaler als 16:9 ({w}×{h}): diese Form ist ungetestet, Map- und Rundenende-Erkennung können danebenliegen. Am sichersten: 16:9 oder breiter.':
        'La finestra di DBD è più stretta di 16:9 ({w}×{h}): questa forma non è testata, il rilevamento di mappa e fine round potrebbe sbagliare. Più sicuro: 16:9 o più largo.',
    'hosts-Datei nicht lesbar: {error}':
        'File hosts non leggibile: {error}',
    'DBD sucht zurzeit nur hier: {regions}.':
        'Al momento DBD cerca solo qui: {regions}.',
    'DBD sucht zurzeit überall ausser hier: {regions}.':
        'Al momento DBD cerca ovunque tranne qui: {regions}.',
    '(keine)':
        '(nessuna)',
    'Keine eigene Auswahl aktiv, aber andere Einträge sperren Regionen.':
        'Nessuna selezione propria attiva, ma altre voci bloccano delle regioni.',
    'Keine Region gesperrt – DBD wählt selbst.':
        'Nessuna regione bloccata – DBD sceglie da solo.',
    'anderen Programmen':
        'altri programmi',
    ' Es gibt {n} Einträge von {who} für DBD-Server (werden beim Anwenden ersetzt).':
        " Ci sono {n} voci di {who} per i server di DBD (sostituite all'applicazione).",
    'Serverregionen: {text}':
        'Regioni server: {text}',
    'Messe Ping zu den Serverregionen …':
        'Misurazione del ping verso le regioni server …',
    'Ping fehlgeschlagen: {error}':
        'Ping non riuscito: {error}',
    'Keine Region hat geantwortet (Internet/Firewall/VPN?).':
        'Nessuna regione ha risposto (internet/firewall/VPN?).',
    'Bitte mindestens eine Region auswählen.':
        'Seleziona almeno una regione.',
    '{n} vorhandene Einträge anderer Programme (z. B. Make Your Choice) für DBD-Server werden dabei entfernt.':
        '{n} voci esistenti di altri programmi (ad es. Make Your Choice) per i server di DBD verranno rimosse.',
    'Danach DBD neu starten, damit es wirkt.':
        'Poi riavvia DBD perché abbia effetto.',
    'Serverregionen anwenden':
        'Applica regioni server',
    'Nur noch {names} erlaubt':
        'Consentite solo {names}',
    'Es ist nichts gesperrt.':
        'Nulla è bloccato.',
    'Alle Sperren für DBD-Serverregionen aus der hosts-Datei entfernen (auch die von Make Your Choice)?':
        'Rimuovere dal file hosts tutti i blocchi delle regioni server di DBD (compresi quelli di Make Your Choice)?',
    'Alle Sperren für DBD-Serverregionen aus der hosts-Datei entfernen?':
        'Rimuovere dal file hosts tutti i blocchi delle regioni server di DBD?',
    'Serverregionen freigeben':
        'Consenti regioni server',
    'Alle Regionen freigegeben':
        'Tutte le regioni consentite',
    'Serverregionen: {text}. DBD neu starten, damit es wirkt.':
        'Regioni server: {text}. Riavvia DBD perché abbia effetto.',
    'Übernommen. DBD jetzt neu starten.':
        'Applicato. Riavvia DBD ora.',
    'Keine Änderung nötig.':
        'Nessuna modifica necessaria.',
    'unbekannter Fehler':
        'errore sconosciuto',
    'Firewall-Regeln von Make Your Choice („Enforced“) gefunden – sie sperren Regionen unabhängig von der hosts-Datei. In Make Your Choice „Revert to Default“ drücken.':
        'Trovate regole firewall di Make Your Choice («Enforced») – bloccano le regioni indipendentemente dal file hosts. Premi «Revert to Default» in Make Your Choice.',
    'Achtung: Firewall-Regeln von Make Your Choice aktiv (siehe Log).':
        'Attenzione: sono attive regole firewall di Make Your Choice (vedi log).',
    'Europa':
        'Europa',
    'Amerika':
        'Americhe',
    'Asien':
        'Asia',
    'Ozeanien':
        'Oceania',
    'frei':
        'consentita',
    'gesperrt':
        'bloccata',
    'gesperrt (fremd)':
        'bloccata (altro programma)',
    'umgeleitet (fremd)':
        'reindirizzata (altro programma)',
    'Frankfurt':
        'Francoforte',
    'Irland':
        'Irlanda',
    'London':
        'Londra',
    'USA Ost (N. Virginia)':
        'US Est (N. Virginia)',
    'USA Ost (Ohio)':
        'US Est (Ohio)',
    'USA West (N. Kalifornien)':
        'US Ovest (N. California)',
    'USA West (Oregon)':
        'US Ovest (Oregon)',
    'Kanada (Zentral)':
        'Canada (Centrale)',
    'Südamerika (São Paulo)':
        'Sud America (San Paolo)',
    'Tokio':
        'Tokyo',
    'Seoul':
        'Seul',
    'Mumbai':
        'Mumbai',
    'Singapur':
        'Singapore',
    'Hongkong':
        'Hong Kong',
    'Sydney':
        'Sydney',
    'Name nicht auflösbar':
        'nome non risolvibile',
    'Start mit Administratorrechten fehlgeschlagen (Fehler {code}).':
        'Avvio con diritti di amministratore non riuscito (errore {code}).',
    'Abgebrochen (keine Administratorrechte erteilt).':
        'Annullato (diritti di amministratore non concessi).',
    'Fehler: {error}':
        'Errore: {error}',
    'Statistik':
        'Statistiche',
    'Log':
        'Registro',
    'Maps':
        'Mappe',
    'Map':
        'Mappa',
    'Runden':
        'Round',
    'Ø Dauer':
        'Durata media',
    'Letzte Runden':
        'Ultimi round',
    'Gesamter Zeitraum':
        'Sempre',
    'Heute':
        'Oggi',
    'Diese Woche':
        'Questa settimana',
    'Dieser Monat':
        'Questo mese',
    'Dieses Jahr':
        "Quest'anno",
    'Alle Regionen':
        'Tutte le regioni',
    'Alle Killer':
        'Tutti i Killer',
    'Häufigste Map':
        'Mappa più frequente',
    'Der markierte Name (Skin oder neuer Killer) zählt ab jetzt als der gewählte Killer – auch in allen bisherigen Runden.':
        "Il nome selezionato (skin o nuovo Killer) conta d'ora in poi come il Killer scelto – anche in tutti i round passati.",
    'Entfernt alle eigenen Killer-Zuordnungen; die Namen erscheinen wieder so, wie sie gelesen wurden.':
        'Rimuove tutte le assegnazioni personali dei Killer; i nomi compaiono di nuovo come sono stati letti.',
    'Zuordnen':
        'Assegna',
    'Warte auf Map':
        'In attesa della mappa',
    'Solange DBD läuft und keine Karte eingeblendet ist, zeigt das Overlay eine kleine Karte: „Warte auf Map“, darunter Suche/Lobby (z. B. „Suche läuft: 02:13 · Nurse“) oder die letzte Runde. Gilt nicht, wenn du die Karte selbst ausgeblendet hast.':
        "Mentre DBD è in esecuzione e nessuna mappa è mostrata, l'overlay mostra una piccola scheda: «In attesa della mappa», sotto la ricerca/lobby (ad es. «Ricerca: 02:13 · Nurse») o l'ultimo round. Non quando hai nascosto tu la mappa.",
    'Ohne Karte: „Warte auf Map“ und Lobby-Status anzeigen':
        'Senza mappa: mostra «In attesa della mappa» e lo stato della lobby',
    'Killer der Runde:':
        'Killer del round:',
    'Killer setzen':
        'Imposta Killer',
    'Notiz zum Killer:':
        'Nota sul Killer:',
    'Um diese Tageszeit ({span} Uhr) am schnellsten: {region} – Wartezeit {wait} (Median), {n} Runden':
        "Più veloce a quest'ora ({span} h): {region} – attesa {wait} (mediana), {n} round",
    'Ø {ping} ms':
        'Ø {ping} ms',
    'danach {region} ({wait})':
        'poi {region} ({wait})',
    'Notiz speichern':
        'Salva nota',
    'Notiz zu {killer} gespeichert.':
        'Nota su {killer} salvata.',
    'Notiz zu {killer} gelöscht.':
        'Nota su {killer} rimossa.',
    'Eigene Notiz zum markierten Killer, z. B. „Lithe, nicht vaulten“. Erscheint im Spiel unter der Map-Notiz, sobald dieser Killer in der Runde ist (eigener Killer oder, als Survivor, der aus der Lobby). Leer speichern löscht sie.':
        'La tua nota sul Killer selezionato, ad es. «agile, non scavalcare». Mostrata nel gioco sotto la nota della mappa appena questo Killer è nel round (il tuo Killer o, da Sopravvissuto, quello della lobby). Salvarla vuota la rimuove.',
    'Killer konnte nicht gespeichert werden: {error}':
        'Impossibile salvare il Killer: {error}',
    'Killer für {map} ({when}) auf {killer} gesetzt.':
        'Killer per {map} ({when}) impostato su {killer}.',
    'Map der Runde:':
        'Mappa del round:',
    'Setzt die Map nur für die markierten Runden – wenn das Banner falsch gelesen wurde. Statistik, eigener Rekord und die Verknüpfung mit den Match-Daten folgen; die Aufnahme behält ihren Namen.':
        'Imposta la mappa solo per i round selezionati – quando il banner è stato letto male. Statistiche, record personale e collegamento ai dati partita si adeguano; la registrazione mantiene il suo nome.',
    'Map setzen':
        'Imposta mappa',
    'Map konnte nicht gespeichert werden: {error}':
        'Impossibile salvare la mappa: {error}',
    'Map der Runde vom {when} auf {map} gesetzt.':
        'Mappa del round del {when} impostata su {map}.',
    'Setzt den Killer nur für die markierte Runde und zählt sie als Killer-Runde – z. B. wenn sie fälschlich als Survivor gezählt wurde oder der Name falsch gelesen wurde.':
        'Imposta il Killer solo per il round selezionato e lo conta come round da Killer – ad es. se è stato contato per errore come Sopravvissuto o il nome è stato letto male.',
    'Zuordnungen löschen':
        'Elimina assegnazioni',
    '„{name}“ zählt jetzt als {killer}.':
        '«{name}» ora conta come {killer}.',
    'Alle eigenen Killer-Zuordnungen löschen?':
        'Eliminare tutte le assegnazioni personali dei Killer?',
    'Killer-Zuordnungen gelöscht.':
        'Assegnazioni dei Killer eliminate.',
    'ohne Region':
        'nessuna regione',
    'Anteil':
        'Quota',
    'Wann':
        'Quando',
    'Dauer':
        'Durata',
    'Alle Runden löschen …':
        'Elimina tutti i round …',
    'Runde löschen':
        'Elimina round',
    'Ø {kills} Kills · {n} Runden':
        'Ø {kills} uccisioni · {n} round',
    'Killer: Ø {kills} Kills, {four}× 4K ({n})':
        'Killer: Ø {kills} uccisioni, {four}× 4K ({n})',
    'Survivor: {share} entkommen ({n})':
        'Sopravvissuto: {share} fughe ({n})',
    '{share} entkommen · {n} Runden':
        '{share} fughe · {n} round',
    'Eigene Bilanz unter dem Timer':
        'Record personale sotto il timer',
    'Eigene Notiz unter dem Timer':
        'Nota personale sotto il timer',
    'Zeigt deine eigene Notiz zur Map unter dem Rundentimer – geschrieben auf der Seite Maps (Map anklicken oder Rechtsklick → „Notiz bearbeiten …“), höchstens vier Zeilen.':
        'Mostra la tua nota sulla mappa sotto il timer del round – scritta nella pagina Mappe (clic su una mappa o clic destro → «Modifica nota …»), al massimo quattro righe.',
    'Deine Notiz zu dieser Map – wird beim Tippen gespeichert und im Spiel unter dem Timer gezeigt (höchstens vier Zeilen). Leer = keine Notiz.':
        'La tua nota su questa mappa – salvata mentre scrivi e mostrata nel gioco sotto il timer (al massimo quattro righe). Vuota = nessuna nota.',
    'Eigene Notiz (im Spiel unter dem Timer)':
        'Nota personale (nel gioco sotto il timer)',
    'z. B. Shack links vom Main, Gen im Keller …':
        'ad es. capanno a sinistra del main, generatore nel seminterrato …',
    'Notiz bearbeiten …':
        'Modifica nota …',
    'Map-Stile':
        'Stili mappa',
    'Alle auf einmal':
        'Tutti insieme',
    'Kartenstile für {map} werden im Hintergrund erstellt.':
        'Gli stili mappa di {map} vengono creati in background.',
    'Kartenstil {style} für {map} wird im Hintergrund erstellt.':
        'Lo stile mappa {style} di {map} viene creato in background.',
    'Eigene Notiz':
        'Nota personale',
    'Eigene Notiz: {note}':
        'Nota personale: {note}',
    'Zeigt unter dem Rundentimer, wie es dir auf dieser Map bisher ging: als Killer Ø Kills, als Survivor den Anteil Escapes – aus den Runden mit Daten der Stats-Seite, ab 3 Runden.':
        'Mostra sotto il timer del round come ti è andata finora su questa mappa: media uccisioni da Killer, quota di fughe da Sopravvissuto – dai round con dati della pagina statistiche, a partire da 3 round.',
    'Entfernt die markierte Runde aus der Statistik – z. B. eine Map, die mitten im Match falsch erkannt wurde. Fragt vorher nach.':
        'Rimuove il round selezionato dalle statistiche – ad es. una mappa letta male a metà partita. Prima chiede conferma.',
    'Runde {what} aus der Statistik löschen?':
        'Eliminare il round {what} dalle statistiche?',
    'Runde konnte nicht gelöscht werden: {error}':
        'Impossibile eliminare il round: {error}',
    'Nichts gelöscht: Diese Runden haben sich seit der Frage geändert. Bitte noch einmal auswählen.':
        'Nulla è stato eliminato: nel frattempo questi round sono cambiati. Selezionali di nuovo.',
    'Runde gelöscht: {map} ({when}).':
        'Round eliminato: {map} ({when}).',
    'Noch keine Runden gespeichert.':
        'Ancora nessun round salvato.',
    'Alle Runden löschen':
        'Elimina tutti i round',
    'Alle gespeicherten Runden löschen? Vorher wird eine Kopie in {folder}/ angelegt.':
        'Eliminare tutti i round salvati? Prima viene salvata una copia in {folder}/.',
    'Es sind keine Runden gespeichert.':
        'Nessun round salvato.',
    'Die Kopie in {folder}/ konnte nicht angelegt werden – die Runden bleiben gespeichert.':
        'Non è stato possibile creare la copia in {folder}/ – i round restano salvati.',
    '1 Änderung wartet noch: anwenden und DBD neu starten.':
        '1 modifica in attesa: applicala e riavvia DBD.',
    '{n} Änderungen warten noch: anwenden und DBD neu starten.':
        '{n} modifiche in attesa: applicale e riavvia DBD.',
    'Öffnet die markierten Runden bzw. Clips nacheinander im grossen Editor – als eine Montage (mehrere markieren: Strg- oder Umschalt-Klick).':
        "Apre i round o le clip selezionati uno dopo l'altro nel grande editor – come un montaggio (selezionane più di uno: Ctrl o Shift+clic).",
    'Ursache: {cause}':
        'Causa: {cause}',
    'Keine Region ausgewählt – für „Auswahl anwenden“ mindestens eine auswählen.':
        'Nessuna regione selezionata – selezionane almeno una per «Applica selezione».',
    'Anwenden':
        'Applica',
    'Freigeben':
        'Sblocca',
    'Importieren':
        'Importa',
    'Markieren':
        'Segna',
    "Runde läuft noch":
        "Partita ancora in corso",
    "Beendest du Fog Scout jetzt, wird diese Runde nicht fertig erfasst. Eine laufende Aufnahme endet hier und bleibt erhalten.":
        "Se esci ora da Fog Scout, questa partita non viene registrata fino alla fine. Una registrazione in corso termina qui e viene conservata.",
    "Weiterlaufen lassen":
        "Continua",
    'Trotzdem beenden':
        'Esci comunque',
    'Rundenverlauf gelöscht.':
        'Cronologia dei round eliminata.',
    'Löscht alle gespeicherten Runden (Datei rounds.jsonl) – nach einer Rückfrage, vorher kommt eine Kopie in den Ordner backup.':
        'Elimina tutti i round salvati (file rounds.jsonl) – dopo una conferma; prima viene salvata una copia nella cartella di backup.',
    'Leeren':
        'Svuota',
    'Log-Datei öffnen':
        'Apri file di log',
    'Sprache und Darstellung':
        'Lingua e aspetto',
    'Wirkt nach dem nächsten Start des Programms.':
        'Ha effetto al prossimo avvio del programma.',
    'Sprache geändert – wirkt nach dem nächsten Start des Programms.':
        'Lingua cambiata – ha effetto al prossimo avvio del programma.',
    'Dark Mode':
        'Modalità scura',
    'Hotkeys':
        'Hotkey',
    'Standard':
        'Predefiniti',
    'Zum Ändern anklicken und die neue Tastenkombination drücken.':
        'Fai clic per cambiare, poi premi la nuova combinazione di tasti.',
    'Start und Infobereich':
        'Avvio e area di notifica',
    'Beim Minimieren in den Infobereich':
        "Riduci a icona nell'area di notifica",
    'Mit Windows starten':
        'Avvia con Windows',
    'Updates':
        'Aggiornamenti',
    'Beim Start Updates installieren':
        "Installa aggiornamenti all'avvio",
    'nur über start.bat bzw. die Desktop-Verknüpfung; eigene Änderungen werden nie überschrieben':
        'solo tramite start.bat o il collegamento sul desktop; le tue modifiche non vengono mai sovrascritte',
    'Eigene Map-Zuordnungen':
        'Assegnazioni mappa personali',
    'Jetzt nach Updates suchen':
        'Cerca aggiornamenti ora',
    'Aktualisieren und neu starten':
        'Aggiorna e riavvia',
    'Suche nach Updates …':
        'Ricerca aggiornamenti …',
    "Bei neuem Update":
        "Quando c'è un aggiornamento",
    "Pop-up zeigen":
        "Mostra un pop-up",
    "Automatisch installieren":
        "Installa automaticamente",
    "Nicht suchen":
        "Non cercare",
    "Update verfügbar":
        "Aggiornamento disponibile",
    "Fog Scout {version} ist da – zum Installieren das Fenster öffnen.":
        "È arrivato Fog Scout {version} – apri la finestra per installarlo.",
    "Fog Scout {version} (Build {build}) ist da. Jetzt laden und installieren? Das Programm schliesst sich danach und startet neu.":
        "È arrivato Fog Scout {version} (build {build}). Scaricarlo e installarlo ora? Poi il programma si chiude e si riavvia.",
    "Die automatische Installation dieses Updates ist nicht durchgelaufen.":
        "L'installazione automatica di questo aggiornamento non è stata completata.",
    "Update auf Fog Scout {version}":
        "Aggiornamento a Fog Scout {version}",
    "Download":
        "Scaricamento",
    "Prüfung":
        "Verifica",
    "Installation":
        "Installazione",
    "Wird heruntergeladen":
        "Scaricamento in corso",
    "Bereit zum Installieren":
        "Pronto per l'installazione",
    "Wird installiert":
        "Installazione in corso",
    "Warten auf deine Zustimmung":
        "In attesa del tuo consenso",
    "Update unterbrochen":
        "Aggiornamento interrotto",
    "Erneut versuchen":
        "Riprova",
    "Minimieren":
        "Riduci a icona",
    "{got} von {total} MB":
        "{got} di {total} MB",
    "noch etwa {n} s":
        "ancora circa {n} s",
    "noch etwa {n} min":
        "ancora circa {n} min",
    "Windows fragt, ob das Setup Änderungen vornehmen darf. Mit „Ja“ geht es weiter.":
        "Windows chiede se il programma di installazione può apportare modifiche. Con «Sì» si continua.",
    "Windows fragt nach Administratorrechten …": "Windows chiede i diritti di amministratore …",
    "Fog Scout schliesst sich gleich. Danach zeigt das Setup den Fortschritt und startet Fog Scout neu.":
        "Fog Scout si chiude tra poco. Poi il programma di installazione mostra l'avanzamento e riavvia Fog Scout.",
    "Installiert wird, sobald DBD, Aufnahmen und Editoren geschlossen sind.":
        "L'installazione parte appena DBD, le registrazioni e gli editor sono chiusi.",
    "Später":
        "Più tardi",
    'Update-Prüfung fehlgeschlagen: {error}':
        'Ricerca aggiornamenti non riuscita: {error}',
    'Kein Update – Version {version} (Build {build}) ist aktuell.':
        'Nessun aggiornamento – la versione {version} (build {build}) è aggiornata.',
    'Update verfügbar: {old} → {new} (Build {build}).':
        'Aggiornamento disponibile: {old} → {new} (build {build}).',
    'Lade Update …':
        "Download dell'aggiornamento …",
    'GitHub antwortet gerade nicht (HTTP {code}) – bitte in einigen Minuten erneut versuchen.':
        'GitHub al momento non risponde (HTTP {code}) – riprova tra qualche minuto.',
    'Keine Antwort von GitHub (Zeitüberschreitung/Verbindung) – bitte später erneut versuchen.':
        'Nessuna risposta da GitHub (timeout/connessione) – riprova più tardi.',
    'GitHub antwortet nicht – neuer Versuch {n} von {total} …':
        'GitHub non risponde – tentativo {n} di {total} …',
    'Lade Update … {pct} %':
        "Download dell'aggiornamento … {pct} %",
    'Update nicht geladen: {error}':
        'Aggiornamento non scaricato: {error}',
    'Update {version} (Build {build}) geladen und geprüft.':
        'Aggiornamento {version} (build {build}) scaricato e verificato.',
    'Update installieren':
        'Installa aggiornamento',
    'Fog Scout {version} (Build {build}) ist geladen und per SHA-256 geprüft. Jetzt installieren? Das Programm schliesst sich und startet danach neu.':
        'Fog Scout {version} (build {build}) è scaricato e verificato con SHA-256. Installarlo ora? Il programma si chiude e poi si riavvia.',
    'Installieren':
        'Installa',
    'Programm schliesst sich und installiert das Update …':
        "Il programma si chiude e installa l'aggiornamento …",
    'Das Update wurde nicht gestartet: Die Setup-Datei hat sich seit dem Download verändert oder fehlt. Bitte das Update noch einmal laden.':
        "L'aggiornamento non è stato avviato: il file di setup è cambiato dopo il download o manca. Scarica di nuovo l'aggiornamento.",
    'Das Update wurde nicht gestartet: Die Setup-Datei liess sich nicht sicher bereitstellen ({error}). Bitte das Update noch einmal laden.':
        "L'aggiornamento non è stato avviato: non è stato possibile collocare il file di setup in modo sicuro ({error}). Scarica di nuovo l'aggiornamento.",
    'Das Setup konnte nicht gestartet werden (Abfrage nach Administratorrechten abgebrochen?). Erneut versuchen oder das Setup selbst starten:\n{path}':
        'Impossibile avviare il setup (richiesta di amministratore annullata?). Riprova o avvia tu il setup:\n{path}',
    'Neustart nicht möglich: {error}':
        'Riavvio non possibile: {error}',
    'Nur unter Windows: bitte das Programm über start.bat neu starten.':
        'Solo Windows: riavvia il programma tramite start.bat.',
    'Programm startet neu und installiert das Update …':
        "Il programma si riavvia e installa l'aggiornamento …",
    'Fragt GitHub, ob es eine neue Version gibt (nur bei diesem Klick). Installiert wird erst mit „Aktualisieren und neu starten“.':
        "Chiede a GitHub se c'è una nuova versione (solo con questo clic). Viene installata solo con «Aggiorna e riavvia».",
    'Beendet das Programm und startet es über start.bat neu – dabei wird das Update installiert. Die installierte Version lädt das Setup, prüft es per SHA-256 und fragt vor dem Installieren.':
        "Chiude il programma e lo riavvia tramite start.bat – che installa l'aggiornamento. La versione installata scarica il setup, lo verifica con SHA-256 e chiede prima di installare.",
    'Alle löschen':
        'Elimina tutto',
    'Datenordner öffnen':
        'Apri cartella dati',
    'Karten-Ordner öffnen':
        'Apri cartella mappe',
    'liest vom Spiel nur Bildschirmpixel und Fensterinfos, sendet keine Eingaben ans Spiel.':
        'del gioco legge solo i pixel dello schermo e le informazioni sulle finestre, non invia alcun input al gioco.',
    'Inoffizielles Fan-Tool, nicht von Behaviour Interactive genehmigt – Nutzung auf eigene Gefahr (siehe LICENSE).':
        'Strumento non ufficiale creato da un fan, non approvato da Behaviour Interactive – usalo a tuo rischio (vedi LICENSE).',
    'Kartenbilder: Lethia und diesermerlin (hens333.com/callouts, mit Erlaubnis von Hens) · Map-Namen: Luca Fontanot (DBD Map Overlay).':
        'Immagini mappa: Lethia e diesermerlin (hens333.com/callouts, con il permesso di Hens) · nomi mappa: Luca Fontanot (DBD Map Overlay).',
    'Keine. Unbekannte Map-Namen lassen sich nach dem Match im Hauptfenster zuordnen.':
        'Nessuna. I nomi di mappa sconosciuti possono essere assegnati nella finestra principale dopo la partita.',
    'Eigene Zuordnungen':
        'Assegnazioni personali',
    'Alle eigenen Map-Zuordnungen löschen?':
        'Eliminare tutte le assegnazioni mappa personali?',
    'Eigene Map-Zuordnungen gelöscht.':
        'Assegnazioni mappa personali eliminate.',
    'Spielsprachen: {langs}':
        'Lingue di gioco: {langs}',
    'Wird eingerichtet …':
        'Configurazione …',
    'Startet ab jetzt mit Windows im Infobereich.':
        "D'ora in poi si avvia con Windows nell'area di notifica.",
    'Startet nicht mehr mit Windows.':
        'Non si avvia più con Windows.',
    'Startet ab jetzt mit Windows im Infobereich (abschaltbar unter Einstellungen → Allgemein).':
        "D'ora in poi si avvia con Windows nell'area di notifica (disattivabile in Impostazioni → Generale).",
    'Autostart mit Windows fehlgeschlagen: {error}':
        "Impossibile configurare l'avvio con Windows: {error}",
    'Fehlgeschlagen: {error}':
        'Non riuscito: {error}',
    'Nur unter Windows.':
        'Solo Windows.',
    'Einrichtung der Verknüpfung fehlgeschlagen: {error}':
        'Creazione del collegamento non riuscita: {error}',
    'Verknüpfung erstellt: {path}':
        'Collegamento creato: {path}',
    'Aufgabe konnte nicht angelegt werden: {error}':
        "Impossibile creare l'attività pianificata: {error}",
    'Verknüpfung konnte nicht angelegt werden: {error}':
        'Impossibile creare il collegamento: {error}',
    'Symbol im Infobereich nicht verfügbar ({error}) – Minimieren wie gewohnt.':
        "Icona nell'area di notifica non disponibile ({error}) – la riduzione a icona funziona come al solito.",
    'Öffnen nur unter Windows: {path}':
        "L'apertura funziona solo su Windows: {path}",
    'Kann {path} nicht öffnen: {error}':
        'Impossibile aprire {path}: {error}',
    'Fenster öffnen':
        'Apri finestra',
    'Beenden':
        'Esci',
    'Hotkey: {keys}':
        'Hotkey: {keys}',
    'Hotkey {keys} ({action}) nicht verfügbar: {why}.':
        'Hotkey {keys} ({action}) non disponibile: {why}.',
    '{n} Hotkey(s) nicht verfügbar – siehe Log.':
        '{n} hotkey non disponibili – vedi log.',
    '– aus –':
        '– disattivato –',
    'Tasten drücken …':
        'Premi i tasti …',
    'Neue Kombination drücken – Esc bricht ab, Entf schaltet den Hotkey aus.':
        "Premi la nuova combinazione – Esc annulla, Canc disattiva l'hotkey.",
    '{keys} ist schon „{action}“ – andere wählen.':
        "{keys} è già «{action}» – scegline un'altra.",
    'aus':
        'disattivato',
    'an':
        'attivo',
    'Hotkey {action}: {keys}.':
        'Hotkey {action}: {keys}.',
    'Standard-Hotkeys wiederhergestellt.':
        'Hotkey predefiniti ripristinati.',
    'Strg':
        'Ctrl',
    'Taste „{key}“ geht nicht als Hotkey':
        'Il tasto «{key}» non può essere usato come hotkey',
    'Bitte mit Strg und/oder Alt kombinieren':
        'Combinalo con Ctrl e/o Alt',
    'schon von einem anderen Programm belegt':
        'già usato da un altro programma',
    'keine gültige Tastenkombination':
        'combinazione di tasti non valida',
    'Für „{map}“ gibt es kein Bild.':
        "Non c'è un'immagine per «{map}».",
    'Bild konnte nicht geladen werden: {path} ({error})':
        "Impossibile caricare l'immagine: {path} ({error})",
    'Map gewählt: {map}':
        'Mappa scelta: {map}',
    'Noch keine Map gewählt.':
        'Ancora nessuna mappa scelta.',
    'Overlay eingeblendet.':
        'Overlay mostrato.',
    'Overlay ausgeblendet.':
        'Overlay nascosto.',
    '„{map}“ hat nur ein Layout.':
        '«{map}» ha un solo layout.',
    'Layout manuell gewechselt':
        'layout cambiato a mano',
    'Scanne den Bildschirm nach Map- oder Realm-Namen …':
        'Scansione dello schermo alla ricerca di nomi di mappe o Realm …',
    'Testanzeige':
        'visualizzazione di prova',
    'Test: Overlay 10 s lang an seiner normalen Position, mit Systemwerten, „Heute“ und Musik (Beispielwerte, wenn nichts anliegt) – nochmal drücken beendet den Test.':
        "Prova: overlay per 10 s nella sua posizione normale, con valori di sistema, «Oggi» e musica (valori di esempio se non c'è nulla) – premi di nuovo per terminare la prova.",
    'Links':
        'Sinistra',
    'Mittig':
        'Centrato',
    'Rechts':
        'Destra',
    'Im Balken':
        'Nella barra',
    'Abstand':
        'Distanza',
    'Zeile CPU (Temperatur, Last)':
        'Riga CPU (temperatura, carico)',
    'Zeile GPU (Temperatur, Last)':
        'Riga GPU (temperatura, carico)',
    'Zeile Hotspot / GPU-Speicher (HWiNFO)':
        'Riga hot spot / memoria GPU (HWiNFO)',
    'Zeile VRAM':
        'Riga VRAM',
    'Zeile RAM':
        'Riga RAM',
    'Zeile in den Systemwerten an/aus. Die Warnungen „CPU/GPU DROSSELT“ erscheinen immer.':
        'Riga dei valori di sistema on/off. Gli avvisi «CPU/GPU RALLENTATA» compaiono sempre.',
    'Zeile in den Systemwerten an/aus – Hotspot und Memory Junction kommen nur mit HWiNFO.':
        'Riga dei valori di sistema on/off – hot spot e memory junction arrivano solo con HWiNFO.',
    'Zeile in den Systemwerten an/aus.':
        'Riga dei valori di sistema on/off.',
    'Test beendet.':
        'Prova terminata.',
    'Diagnose in die Zwischenablage kopiert (auch als diagnose.txt gespeichert).':
        'Diagnostica copiata negli appunti (salvata anche come diagnose.txt).',
    'Alle Elemente mit der Maus ziehen (im Spiel oder in der Vorschau): Karte, Infos, Systemwerte, Heute, Eingaben, Musik. Rechtsklick auf ein Element = Menü (Ausblenden, Position zurücksetzen, Sperren), Strg+Mausrad = Grösse. Danach „Fertig“ oder Hotkey.':
        "Trascina ogni elemento col mouse (nel gioco o nell'anteprima): mappa, info, valori di sistema, oggi, input, musica. Clic destro su un elemento = menu (nascondi, ripristina posizione, blocca), Ctrl+rotellina = dimensione. Poi «Fatto» o l'hotkey.",
    '{name} wieder an seinem üblichen Platz.':
        '{name} di nuovo al suo posto abituale.',
    'Karte':
        'Mappa',
    'Systemwerte':
        'Valori di sistema',
    'Musik':
        'Musica',
    'Eingaben':
        'Input',
    'Verschieben aktiv – ziehen (rastet ein, Alt = frei), Pfeiltasten = fein, Ecke/Strg+Mausrad = Grösse, Rechtsklick = Menü':
        'Spostamento attivo – trascina (si aggancia, Alt = libero), frecce = di precisione, angolo/Ctrl+rotellina = dimensione, clic destro = menu',
    'Position zurücksetzen':
        'Ripristina posizione',
    'Rückgängig':
        'Annulla modifica',
    'Karte darf grösser als der Balken werden':
        'La mappa può diventare più grande della barra',
    'Alle Maps gleich gross':
        'Tutte le mappe della stessa dimensione',
    'Jede Karte passt in dasselbe Quadrat: die längere Seite ist so gross wie der Grössen-Regler, auch bei breiten Karten. Grössenänderungen (Regler, Hotkeys, Strg+Mausrad) gelten dann für alle Maps statt nur für die angezeigte; eigene Grössen einzelner Maps ruhen. Wird je Fenstergrösse gemerkt.':
        'Ogni mappa entra nello stesso quadrato: il lato più lungo è grande quanto indica il cursore della dimensione, anche per le mappe larghe. Le modifiche della dimensione (cursore, tasti di scelta rapida, Ctrl+rotellina) valgono allora per tutte le mappe invece che solo per quella mostrata; le dimensioni proprie delle singole mappe restano sospese. Memorizzato per dimensione della finestra.',
    'Realm und Map-Name im Kopf der Karte':
        "Reame e nome della mappa nell'intestazione della scheda",
    'Aus: Die Karte zeigt weder Realm noch Map-Name – nur das Kartenbild und die Zeilen. Im klassischen Stil wird der ins Kartenbild gezeichnete Name abgeschnitten.':
        "Off: la scheda non mostra né reame né nome della mappa – solo l'immagine della mappa e le righe. Nello stile classico il nome disegnato nell'immagine della mappa viene tagliato.",
    'alle Maps':
        'tutte le mappe',
    'Karte füllt den Balken aus':
        'La mappa riempie la barra',
    'Erlaubt jede Kartengrösse: Ist die Karte breiter als der schwarze Balken, bleibt sie an dessen Aussenrand und ragt ins Spielbild. Aus: Die Karte wird nie breiter als der Balken (auf 3440×1440 etwa 31 % der Bildhöhe).':
        "Consente qualsiasi dimensione della mappa: se la mappa è più larga della barra nera, resta sul bordo esterno della barra e sconfina nell'immagine di gioco. Off: la mappa non è mai più larga della barra (circa il 31 % dell'altezza su 3440×1440).",
    'Die Karte wird so gross, dass sie den schwarzen Balken von links bis rechts ausfüllt (bis auf den Abstand zum Rand); der Grössen-Regler gilt dann nicht. Eine hohe Karte stoppt an der Bildhöhe.':
        "La mappa cresce finché non riempie la barra nera da sinistra a destra (tranne la distanza dal bordo); in quel caso il cursore della dimensione non si applica. Una mappa alta si ferma all'altezza dell'immagine.",
    'Nimmt die letzte Änderung an Position oder Grösse zurück (Karte, Systemwerte, Musik) – auch mit Strg+Z auf dieser Seite. Ein ganzes Ziehen zählt als ein Schritt.':
        "Annulla l'ultima modifica di posizione o dimensione (mappa, valori di sistema, musica) – anche con Ctrl+Z in questa pagina. Un intero trascinamento conta come un passo.",
    'Merkt Position und Grösse aller Elemente getrennt für jede Grösse des DBD-Fensters (z. B. Vollbild 3440×1440 und ein kleineres Fenster) und lädt sie automatisch, sobald DBD in dieser Grösse läuft.':
        'Memorizza posizione e dimensione di ogni elemento separatamente per ogni dimensione della finestra di DBD (ad es. schermo intero 3440×1440 e una finestra più piccola) e le carica da solo appena DBD gira a quella dimensione.',
    'Nichts rückgängig zu machen.':
        'Niente da annullare.',
    'Position/Grösse rückgängig gemacht.':
        'Posizione/dimensione annullata.',
    'Position und Grösse je DBD-Fenstergrösse merken':
        'Memorizza posizione e dimensione per dimensione della finestra di DBD',
    'DBD-Fenster {size}: Layout für diese Grösse geladen.':
        'Finestra di DBD {size}: caricato il layout di questa dimensione.',
    'DBD-Fenster {size}: neue Grösse – Layout wird ab jetzt dafür gemerkt.':
        "Finestra di DBD {size}: nuova dimensione – d'ora in poi il layout viene memorizzato per essa.",
    'Position zurückgesetzt (automatisch).':
        'Posizione ripristinata (automatica).',
    'keine Map':
        'nessuna mappa',
    'ausgeblendet':
        'nascosto',
    'Menü offen':
        'menu aperto',
    'aktives Fenster ist {window}':
        'la finestra attiva è {window}',
    'DBD-Fenster {w}×{h}':
        'Finestra di DBD {w}×{h}',
    'Bildschirm':
        'schermo',
    'Overlay sichtbar bei {pos} über {src}.':
        'Overlay visibile in {pos} su {src}.',
    'Overlay pausiert: {reason}.':
        'Overlay in pausa: {reason}.',
    '{text} – Details in fogscout.log':
        '{text} – dettagli in fogscout.log',
    '{text} ({n}× seit {since}) – Details in fogscout.log':
        '{text} ({n}× dal {since}) – dettagli in fogscout.log',
    'Erkennung neu gestartet ({n}/{total})':
        'Rilevamento riavviato ({n}/{total})',
    'Map-Banner gefunden, lese …':
        'Banner della mappa trovato, lettura …',
    'automatisch erkannt ({p})':
        'rilevata automaticamente ({p})',
    'Layout {n} ({p})':
        'Layout {n} ({p})',
    'Rundentimer gestartet.':
        'Timer del round avviato.',
    'Rundentimer gestoppt: {time}.':
        'Timer del round fermato: {time}.',
    'Erkannt: {map} – gelesen „{name}“ / „{realm}“':
        'Rilevata: {map} – letto «{name}» / «{realm}»',
    'Layout unsicher – falls falsch: Layout-Knopf oder {keys}.':
        'Layout incerto – se sbagliato: pulsante layout o {keys}.',
    'Mitten in der Runde „{name}“ / „{realm}“ gelesen (am ehesten {map}) – ignoriert: Map-Banner gibt es nur am Rundenstart, und die Lesung war nicht eindeutig.':
        "Letto «{name}» / «{realm}» a metà round (più vicina: {map}) – ignorato: i banner delle mappe compaiono solo all'inizio di un round e la lettura non era chiara.",
    'Banner gesehen, aber keine bekannte Map: „{text}“. Map manuell wählen oder mit „Zuordnen …“ dauerhaft zuordnen.':
        'Banner visto, ma nessuna mappa nota: «{text}». Scegli la mappa a mano o assegnala in modo permanente con «Assegna …».',
    'Runde vorbei ({reason}) – Overlay ausgeblendet.':
        'Round finito ({reason}) – overlay nascosto.',
    'Runde vorbei ({reason}).':
        'Round finito ({reason}).',
    'Menü offen – Overlay pausiert.':
        'Menu aperto – overlay in pausa.',
    'Zurück im Spiel – Overlay wieder sichtbar.':
        'Di nuovo in gioco – overlay di nuovo visibile.',
    'Die Erkennung ist abgestürzt – Details in fogscout.log':
        'Il rilevamento si è bloccato – dettagli in fogscout.log',
    'Die Erkennung ist abgestürzt:':
        'Il rilevamento si è bloccato:',
    'Die Erkennung ist abgestürzt – bitte Fog Scout neu starten.':
        'Il rilevamento si è bloccato – riavvia Fog Scout.',
    'Nichts gefunden':
        'Nessun risultato',
    'Runde gilt jetzt für {map} (vorher {old}).':
        'Il round ora conta per {map} (prima: {old}).',
    'settings.json war nicht lesbar ({error}) – Standardwerte geladen. Bis zum Neustart wird nichts gespeichert.':
        'Impossibile leggere settings.json ({error}) – caricati i valori predefiniti. Nulla viene salvato fino al riavvio.',
    'settings.json war nicht lesbar ({error}) – Standardwerte geladen, die alte Datei liegt als settings.json.broken daneben.':
        'Impossibile leggere settings.json ({error}) – caricati i valori predefiniti, il vecchio file è stato conservato come settings.json.broken.',
    'Scan fehlgeschlagen: {error}':
        'Scansione non riuscita: {error}',
    'per Scan gefunden: „{text}“':
        'trovata con la scansione: «{text}»',
    'Scan ({s} s): {map}':
        'Scansione ({s} s): {map}',
    'Realm „{realm}“ hat nur diese Map':
        'Il Realm «{realm}» ha solo questa mappa',
    'Scan: Realm „{realm}“ gefunden – bitte Map in der Liste wählen.':
        "Scansione: trovato il Realm «{realm}» – scegli la mappa nell'elenco.",
    'Scan ({s} s): kein Map- oder Realm-Name auf dem Bildschirm.':
        'Scansione ({s} s): nessun nome di mappa o Realm sullo schermo.',
    'Ergebnisbildschirm':
        'schermata dei risultati',
    'Lobby/Menü':
        'lobby/menu',
    'Ladebildschirm':
        'schermata di caricamento',
    'Clip wird geladen …':
        'Caricamento clip …',
    'Vorschaubild und Zeitleiste kommen aus der Aufnahme.':
        'Immagine di anteprima e timeline vengono lette dalla registrazione.',
    '{n} von {total} Bildern':
        '{n} di {total} immagini',
    'Lädt länger als erwartet – das Fenster ist trotzdem bedienbar.':
        'Ci vuole più del previsto – la finestra funziona comunque.',
    'DBD wurde geschlossen':
        'DBD è stato chiuso',
    'Menü/Lobby (Mauszeiger lange sichtbar)':
        'menu/lobby (puntatore del mouse visibile a lungo)',
    'keine Map angezeigt':
        'nessuna mappa mostrata',
    'Runde vorbei ({reason})':
        'round finito ({reason})',
    'wartet, bis du im Match bist (Map manuell gewählt)':
        'in attesa che tu sia in partita (mappa scelta a mano)',
    'Menü offen – Overlay pausiert':
        'menu aperto – overlay in pausa',
    'im Match':
        'in partita',
    'Ausblenden nach der Runde aus':
        'nascondi dopo il round disattivato',
    'Mauszeiger-Hinweis aus':
        'indizio del puntatore del mouse disattivato',
    'Mauszeiger-Hinweis ab dem nächsten Map-Banner':
        'indizio del puntatore del mouse dal prossimo banner della mappa',
    'Mauszeiger: –':
        'puntatore del mouse: –',
    'Mauszeiger sichtbar':
        'puntatore del mouse visibile',
    'Mauszeiger verborgen':
        'puntatore del mouse nascosto',
    'Runde vorbei – wartet auf die nächste Map':
        'round finito – in attesa della prossima mappa',
    'Automatische Erkennung ist aus':
        'Il rilevamento automatico è disattivato',
    'DBD ist minimiert':
        'DBD è ridotto a icona',
    'DBD gefunden ({w}×{h}) – warte auf Map-Banner':
        'DBD trovato ({w}×{h}) – in attesa del banner della mappa',
    'DBD nicht gefunden – Erkennung startet, sobald DBD läuft':
        'DBD non trovato – il rilevamento parte quando DBD è avviato',
    'Bildschirmaufnahme fehlgeschlagen: {error}':
        'Cattura schermo non riuscita: {error}',
    'Aufnahme ist schwarz – DBD im Modus „Fenster-Vollbild“ betreiben':
        'La cattura è nera – avvia DBD in modalità «Schermo intero in finestra»',
    'Fensteraufnahme nicht möglich, nutze Bildschirmaufnahme ({error})':
        'Cattura finestra non possibile, uso la cattura schermo ({error})',
    'DBD im Hintergrund – Fensteraufnahme aktiv: die Map wird auch erkannt, wenn andere Fenster darüber liegen.':
        'DBD in background – cattura finestra attiva: la mappa viene rilevata anche quando altre finestre la coprono.',
    'Rundenende-Erkennung für die gewählte Map ist jetzt aktiv.':
        'Il rilevamento di fine round per la mappa scelta è ora attivo.',
    'Mauszeiger war beim Map-Banner sichtbar – Menü-Erkennung per Mauszeiger ist für diese Runde aus.':
        'Il puntatore del mouse era visibile al banner della mappa – il rilevamento del menu tramite puntatore è disattivato per questo round.',
    'Map zuordnen':
        'Assegna mappa',
    'Gelesen: „{text}“':
        'Letto: «{text}»',
    'Welche Map war das? Der Name wird künftig automatisch erkannt.':
        "Che mappa era? D'ora in poi il nome verrà riconosciuto automaticamente.",
    'Bitte eine Map auswählen.':
        'Scegli una mappa.',
    'Abbrechen':
        'Annulla',
    '„{text}“ wird jetzt als {map} erkannt (eigene Zuordnung).':
        '«{text}» ora viene riconosciuto come {map} (assegnazione personale).',
    'zugeordnet: „{text}“':
        'assegnato: «{text}»',
    'Der gelesene Text ist zu kurz.':
        'Il testo letto è troppo corto.',
    'Unbekannte Map.':
        'Mappa sconosciuta.',
    '„{text}“ ist schon der Name von {map}.':
        '«{text}» è già il nome di {map}.',
    'Kartenbild hinzufügen':
        'Aggiungi immagine mappa',
    'eigenes Bild':
        'immagine personale',
    'Kartenbild gespeichert: {path}':
        'Immagine mappa salvata: {path}',
    'Eigenes Kartenbild für {map} gespeichert: {path}':
        'Immagine mappa personale per {map} salvata: {path}',
    'wird ab jetzt automatisch erkannt.':
        "d'ora in poi viene rilevata automaticamente.",
    'Eigenes Kartenbild für {map} gelöscht – das mitgelieferte gilt wieder.':
        'Immagine mappa personale per {map} eliminata – si usa di nuovo quella inclusa.',
    'Bitte den Namen der Map eingeben.':
        'Inserisci il nome della mappa.',
    '„{name}“ gibt es schon ({map}) – dann „Bild einer vorhandenen Map ersetzen“ wählen.':
        "«{name}» esiste già ({map}) – scegli invece «Sostituisci l'immagine di una mappa esistente».",
    'Noch kein Bild gewählt (PNG, JPG, WebP, GIF)':
        'Ancora nessuna immagine scelta (PNG, JPG, WebP, GIF)',
    'Für welche Map?':
        'Per quale mappa?',
    'Ergebnis':
        'Risultato',
    'Eigenes Bild löschen':
        'Elimina immagine personale',
    'Speichern':
        'Salva',
    'Bilder':
        'Immagini',
    'Kartenbild wählen':
        'Scegli immagine mappa',
    'Für diese Map lässt sich kein Bild speichern.':
        "Per questa mappa non è possibile salvare un'immagine.",
    'Erst ein Bild wählen.':
        "Scegli prima un'immagine.",
    'Das ist kein lesbares Bild: {error}':
        "Questa non è un'immagine leggibile: {error}",
    'Bild konnte nicht verarbeitet werden: {error}':
        "Impossibile elaborare l'immagine: {error}",
    'Speichern fehlgeschlagen: {error}':
        'Salvataggio non riuscito: {error}',
    'Eigenes Bild für „{map}“ löschen?':
        'Eliminare la tua immagine per «{map}»?',
    'Löschen fehlgeschlagen: {error}':
        'Eliminazione non riuscita: {error}',
    'Bild wählen …':
        'Scegli immagine …',
    'Bild einer vorhandenen Map ersetzen':
        "Sostituisci l'immagine di una mappa esistente",
    'Neue Map (fehlt im Programm)':
        'Nuova mappa (mancante nel programma)',
    'Name':
        'Nome',
    'Name so, wie er im Map-Banner steht – dann wird die Map automatisch erkannt.':
        'Nome come appare nel banner della mappa – così la mappa viene rilevata automaticamente.',
    'Hintergrund entfernen (Dunkelblau und Graulila der Community-Karten) und Rand abschneiden':
        'Rimuovi lo sfondo (blu scuro e viola grigio delle mappe della community) e taglia il bordo',
    'Ordner öffnen':
        'Apri cartella',
    'Animiertes GIF: wird unverändert übernommen.':
        'GIF animata: usata senza modifiche.',
    'Wird gestartet …':
        'Avvio …',
    'Version {version}':
        'Versione {version}',
    'Lade Maps …':
        'Caricamento mappe …',
    'Bereite Overlay vor …':
        "Preparazione dell'overlay …",
    'Baue Oberfläche …':
        "Creazione dell'interfaccia …",
    'Starte Erkennung …':
        'Avvio del rilevamento …',
    'Öffne Fenster …':
        'Apertura della finestra …',
    'Fog Scout ist bereit.':
        'Fog Scout è pronto.',
    'Automatische Erkennung':
        'Rilevamento automatico',
    'Aufnahmen mit OBS':
        'Registrazioni con OBS',
    'Lobby-Meldung':
        'Notifica lobby',
    'Systemwerte im Spiel':
        'Valori di sistema in gioco',
    '„Heute“ im Spiel':
        '«Oggi» in gioco',
    'Musik im Spiel':
        'Musica in gioco',
    'Spotify „Als nächstes“':
        'Spotify «Prossimi brani»',
    'YouTube-Upload':
        'Caricamento su YouTube',
    '{name} eingeschaltet.':
        '{name} attivato.',
    '{name} ausgeschaltet.':
        '{name} disattivato.',
    'Erkennt die Map beim Match-Start am Banner und blendet die Karte ein. Aus: nur noch von Hand (Scannen, Map wählen). Dasselbe Häkchen steht unter Einstellungen → Erkennung.':
        "Legge la mappa dal banner all'inizio della partita e mostra la mappa. Off: solo a mano (scansione, scelta mappa). La stessa casella è in Impostazioni → Rilevamento.",
    'OBS nimmt jede Runde auf: Start beim Map-Banner, Stopp beim Rundenende. Aus: keine neue Aufnahme und keine F8-Clips – eine laufende Aufnahme endet normal mit der Runde. Alles Weitere unter Einstellungen → Aufnahmen.':
        'OBS registra ogni round: avvio al banner della mappa, stop alla fine del round. Off: nessuna nuova registrazione e nessuna clip F8 – una registrazione in corso termina col round come al solito. Tutto il resto in Impostazioni → Registrazioni.',
    'Ton und Hinweisfenster, sobald DBD eine Lobby gefunden hat. Die Erinnerung beim Countdown und „nur wenn DBD nicht vorne ist“ bleiben unter Einstellungen → Meldungen.':
        'Suono e finestra di notifica appena DBD ha trovato una lobby. Il promemoria del conto alla rovescia e «solo quando DBD non è in primo piano» restano in Impostazioni → Notifiche.',
    'Die Karte mit CPU-/GPU-Temperatur, Last und Speicher im schwarzen Balken. Einschalten bringt sie an die Position, an der sie zuletzt stand; Position und Zeilen unter Overlay → Systemwerte.':
        "La scheda con temperatura, carico e memoria di CPU/GPU nella barra nera. Attivandola torna dove si trovava l'ultima volta; posizione e righe in Overlay → Valori di sistema.",
    'Die Karte „Heute“ im Spiel: Runden, Spielzeit, Ø Kills/Entkommen, Uhrzeit. Position unter Overlay → Heute.':
        'La scheda «Oggi» in gioco: round, tempo di gioco, Ø uccisioni/fughe, orologio. Posizione in Overlay → Oggi.',
    'Die Musikkarte „Läuft gerade“ im Spiel (Titel, Interpret, Cover aus der Windows-Mediensteuerung). Position und Aussehen unter Overlay → Musik.':
        'La scheda musicale «In riproduzione» in gioco (titolo, artista, copertina dai controlli multimediali di Windows). Posizione e aspetto in Overlay → Musica.',
    'Die Liste „Als nächstes“ aus Spotify in der Musikkarte. Client-ID und Anmeldung unter Einstellungen → Verbindungen → Spotify.':
        "L'elenco «Prossimi brani» di Spotify sulla scheda musicale. Client ID e accesso in Impostazioni → Connessioni → Spotify.",
    'Neue Clips (F8, Editor) gehen von selbst auf YouTube. Aus: nichts Neues wird eingereiht – was schon in der Warteschlange steht, lädt fertig; Runden lädst du weiter per Rechtsklick hoch. Einstellungen → Verbindungen → YouTube.':
        'Le nuove clip (F8, editor) vanno su YouTube da sole. Off: nulla di nuovo viene messo in coda – ciò che è già in coda viene completato; i round si caricano comunque col clic destro. Impostazioni → Connessioni → YouTube.',
    'Werkzeuge für die Fehlersuche ein- oder ausklappen: Live-Zustand der Rundenende-Erkennung, Debug-Bilder, Bildschirm scannen.':
        'Mostra o nascondi gli strumenti di risoluzione problemi: stato in tempo reale del rilevamento di fine round, immagini di debug, scansione dello schermo.',
    'Klicken und die neue Tastenkombination drücken: Strg/Alt + Taste, oder eine Taste allein (F1–F12, Numpad, Pause, Rollen, Einfg, Pos1, Ende, Bild↑/↓ – die gilt nur, solange DBD vorne ist). Esc bricht ab, Entf schaltet den Hotkey aus.':
        "Fai clic e premi la nuova combinazione di tasti: Ctrl/Alt + tasto, oppure un singolo tasto (F1–F12, tastierino numerico, Pausa, Bloc Scorr, Ins, Home, Fine, PagSu/PagGiù – funziona solo mentre DBD è in primo piano). Esc annulla, Canc disattiva l'hotkey.",
    'Bild↑':
        'PagSu',
    'Bild↓':
        'PagGiù',
    'Einfg':
        'Ins',
    'Pos1':
        'Home',
    'Ende':
        'Fine',
    'Rollen':
        'Bloc Scorr',
    'Gilt nur, solange DBD im Vordergrund ist – DBD selbst bekommt {keys} dann nicht mehr (in DBD nicht belegt?).':
        'Funziona solo mentre DBD è in primo piano – DBD stesso non riceve più {keys} (non assegnato in DBD?).',
    'Map-Namen in dieser Spielsprache erkennen. Nur die Sprachen anhaken, in denen du spielst – weniger Sprachen, weniger Verwechslungen.':
        'Riconosci i nomi delle mappe in questa lingua di gioco. Spunta solo le lingue in cui giochi – meno lingue, meno confusioni.',
    'Meldungen der Art „{category}“ im Log anzeigen.':
        'Mostra i messaggi «{category}» nel log.',
    'Karte ausblenden (die automatische Erkennung läuft weiter).':
        'Nascondi la mappa (il rilevamento automatico continua).',
    'Karte wieder einblenden.':
        'Mostra di nuovo la mappa.',
    'Die Erkennung war beim Layout nicht sicher – stimmt es nicht, hier weiterschalten.':
        'Il rilevamento non era sicuro del layout – se è sbagliato, cambia qui.',
    'Wechselt zum nächsten Layout dieser Map (z. B. Coal Tower ↔ Coal Tower II). Die Layouts ab II gibt es seit Patch 8.6.0 nur noch in Custom Games.':
        'Passa al layout successivo di questa mappa (ad es. Coal Tower ↔ Coal Tower II). Dalla patch 8.6.0 i layout dal II in poi esistono solo nelle partite personalizzate.',
    'Test sofort beenden.':
        'Termina ora la prova.',
    'Zeigt 10 s lang alles, was das Overlay im Match zeigt – Karte, Systemwerte, „Heute“ und Musik (Beispielwerte, wenn nichts anliegt) – an den eingestellten Stellen, auch ohne DBD. Nochmal drücken beendet den Test.':
        "Mostra per 10 s tutto ciò che l'overlay mostra in partita – mappa, valori di sistema, «Oggi» e musica (valori di esempio se non c'è nulla) – nelle loro posizioni, anche senza DBD. Premi di nuovo per terminare la prova.",
    'Verschieben beenden.':
        'Smetti di spostare.',
    'Sucht sofort auf dem ganzen Bildschirm nach einem Map- oder Realm-Namen – falls die automatische Erkennung das Banner verpasst hat.':
        'Cerca subito un nome di mappa o Realm su tutto lo schermo – nel caso il rilevamento automatico abbia perso il banner.',
    'Eigenes Kartenbild für diese unbekannte Map anlegen – Name und Realm sind schon eingetragen, der Hintergrund wird automatisch entfernt.':
        'Crea la tua immagine per questa mappa sconosciuta – nome e Realm sono già compilati, lo sfondo viene rimosso automaticamente.',
    'Der gelesene Name gehört zu einer vorhandenen Map (z. B. anders geschrieben)? Einmal zuordnen – danach wird er automatisch erkannt.':
        'Il nome letto appartiene a una mappa esistente (ad es. scritto diversamente)? Assegnalo una volta – poi verrà riconosciuto automaticamente.',
    'Hinweis ausblenden.':
        'Nascondi questo avviso.',
    'Eigenes Bild für eine Map wählen: vorhandenes Bild ersetzen oder neue Map anlegen. Rand und Hintergrund werden automatisch entfernt.':
        "Scegli un'immagine personale per una mappa: sostituisci un'immagine esistente o crea una nuova mappa. Bordo e sfondo vengono rimossi automaticamente.",
    'Position wieder auf „automatisch“ stellen (auf Ultrawide im linken schwarzen Rand).':
        'Riporta la posizione su «automatico» (su ultrawide nella barra nera sinistra).',
    'Auf breiten Monitoren bleibt die Karte im schwarzen Balken, in dem sie liegt, und wird bei Bedarf verkleinert. Mitten über dem Spiel platziert gilt keine Begrenzung. Ohne schwarze Balken neben dem Spielbild (16:9, z. B. 1920×1080) sind die Balken-Optionen ausgegraut.':
        "Sui monitor larghi la mappa resta dentro la barra nera in cui si trova e se serve viene rimpicciolita. Posizionata sopra il centro del gioco non c'è limite. Senza barre nere accanto all'immagine di gioco (16:9, ad es. 1920×1080) le opzioni della barra sono disattivate.",
    'Karte ausblenden, solange ein anderes Fenster (Browser, Discord …) im Vordergrund ist.':
        "Nascondi la mappa mentre un'altra finestra (browser, Discord …) è in primo piano.",
    'Zusätzliche Namenszeile über der Karte – die meisten Kartenbilder tragen den Namen schon selbst.':
        'Riga extra con il nome sopra la mappa – la maggior parte delle immagini mappa mostra già il nome.',
    'Zeit seit dem Einblenden der Karte, gross unter der Karte.':
        'Tempo trascorso da quando è comparsa la mappa, grande sotto la mappa.',
    'Aus: Karte liegt auf einem dunklen Rechteck – besser lesbar über hellen Spielszenen.':
        'Off: la mappa poggia su un rettangolo scuro – più leggibile sopra scene di gioco chiare.',
    'Liest das Map-Banner am Match-Anfang und blendet die passende Karte ein. Aus: Map nur von Hand wählen.':
        "Legge il banner della mappa all'inizio di una partita e mostra la mappa corrispondente. Off: scegli la mappa solo a mano.",
    'Blendet die Karte nach der Runde aus (Ergebnisbildschirm, Lobby, Ladebildschirm, DBD beendet).':
        'Nasconde la mappa dopo il round (schermata dei risultati, lobby, schermata di caricamento, DBD chiuso).',
    'Karte verschwindet, solange der Mauszeiger im Spiel sichtbar ist (ESC-Menü), und kommt danach wieder.':
        'La mappa scompare mentre il puntatore del mouse è visibile nel gioco (menu ESC) e poi ritorna.',
    'Fensteraufnahme wie bei OBS: erkennt das Banner auch, wenn DBD verdeckt ist. Nur solange DBD im Hintergrund ist.':
        'Cattura finestra come OBS: rileva il banner anche quando DBD è coperto. Solo mentre DBD è in background.',
    'Speichert gelesene Banner und verkleinerte Bilder der Runde im Ordner debug/ – nur zur Fehlersuche, kostet Speicherplatz.':
        'Salva i banner letti e piccole immagini del round nella cartella debug/ – solo per la risoluzione problemi, occupa spazio su disco.',
    'Sucht sofort auf dem ganzen Bildschirm nach einem Map- oder Realm-Namen.':
        'Cerca subito un nome di mappa o Realm su tutto lo schermo.',
    'Kopiert technische Infos (Fenster, Overlay, letzte Rundenende-Prüfungen) in die Zwischenablage – zum Weitergeben bei Problemen.':
        'Copia informazioni tecniche (finestra, overlay, ultimi controlli di fine round) negli appunti – da inoltrare quando qualcosa non va.',
    'Misst den Ping zu allen AWS-Regionen (UDP-Beacon von Amazon GameLift).':
        'Misura il ping verso tutte le regioni AWS (beacon UDP di Amazon GameLift).',
    'Nur die ausgewählten Regionen erlauben – trägt die übrigen in die Windows-hosts-Datei ein (fragt nach Administratorrechten).':
        'Consenti solo le regioni selezionate – aggiunge le altre al file hosts di Windows (chiede i diritti di amministratore).',
    'Entfernt die Einträge des Programms aus der hosts-Datei – alle Regionen wieder erlaubt.':
        'Rimuove le voci del programma dal file hosts – di nuovo tutte le regioni consentite.',
    'Log-Anzeige leeren (die Log-Datei bleibt).':
        'Svuota la vista del log (il file di log resta).',
    'Öffnet fogscout.log mit allen Details.':
        'Apre fogscout.log con tutti i dettagli.',
    'Dunkle oder helle Darstellung des Steuerfensters.':
        'Aspetto scuro o chiaro della finestra di controllo.',
    'Alle Hotkeys auf die Voreinstellung zurücksetzen.':
        'Ripristina tutti gli hotkey ai valori predefiniti.',
    'Minimieren versteckt das Fenster im Infobereich; Doppelklick auf das Symbol holt es zurück.':
        "Riducendo a icona la finestra va nell'area di notifica; doppio clic sull'icona per riportarla.",
    'Holt beim Start über die Verknüpfung den neuen Stand von GitHub. Eigene Änderungen werden nie überschrieben.':
        'Scarica la versione più recente da GitHub quando viene avviato tramite il collegamento. Le tue modifiche non vengono mai sovrascritte.',
    'Alle eigenen Map-Zuordnungen löschen (die Namen werden dann wieder als unbekannt gemeldet).':
        'Elimina tutte le assegnazioni mappa personali (i nomi vengono di nuovo segnalati come sconosciuti).',
    'Öffnet den Ordner mit den mitgelieferten Kartenbildern.':
        'Apre la cartella con le immagini mappa incluse.',
    'PNG, JPG, WebP oder GIF auswählen – zum Beispiel ein Original mit Hintergrund.':
        'Scegli un PNG, JPG, WebP o GIF – ad esempio un originale con sfondo.',
    'Dein Bild ersetzt das mitgelieferte Bild dieser Map (bzw. dieses Layouts). Löschen stellt das Original wieder her.':
        "La tua immagine sostituisce quella inclusa di questa mappa (o di questo layout). Eliminandola torna l'originale.",
    'Legt eine neue Map an. Sie wird erkannt, wenn der Name so geschrieben ist wie im Map-Banner.':
        'Crea una nuova mappa. Viene rilevata se il nome è scritto come nel banner della mappa.',
    'Öffnet den Ordner user_maps mit deinen eigenen Kartenbildern.':
        'Apre la cartella user_maps con le tue immagini mappa.',
    'Löscht dein Bild für die gewählte Map – danach gilt wieder das mitgelieferte.':
        'Elimina la tua immagine per la mappa scelta – si usa di nuovo quella inclusa.',
    'Bild umwandeln und speichern; die Karte wird sofort angezeigt.':
        "Converti e salva l'immagine; la mappa viene mostrata subito.",
    'Schliessen, ohne etwas zu ändern.':
        'Chiudi senza modificare nulla.',
    'Macht Dunkelblau (#282a42) und Graulila (#535781) der Community-Karten transparent, schneidet den gleichfarbigen Rand ab und bringt das Bild auf 1280 px Höhe.':
        "Rende trasparenti il blu scuro (#282a42) e il viola grigio (#535781) delle mappe della community, taglia il bordo dello stesso colore e porta l'immagine a 1280 px di altezza.",
    '? unsicher – {keys} = falsch':
        '? incerto – {keys} = sbagliata',
    'Falsch erkannt':
        'Mappa sbagliata',
    'Stimmt':
        'Corretta',
    'Unsicher erkannt: {map} (gelesen „{name}“)':
        'Rilevamento incerto: {map} (letto «{name}»)',
    'Unsicher erkannt: {map} – gelesen „{name}“, Passung {fit}. Falls falsch: {keys} oder „Falsch erkannt“.':
        'Rilevamento incerto: {map} – letto «{name}», corrispondenza {fit}. Se sbagliata: {keys} o «Mappa sbagliata».',
    '{map} bestätigt.':
        '{map} confermata.',
    'Nichts zu verwerfen: keine automatisch erkannte Map eingeblendet.':
        'Niente da scartare: nessuna mappa rilevata automaticamente è mostrata.',
    'Verworfen: {map} – die Runde wird nicht gezählt.':
        'Scartata: {map} – il round non viene contato.',
    'Die erkannte Map stimmt nicht: Karte ausblenden, Timer zurücksetzen, die Runde wird nicht gezählt. Geht auch im Spiel mit dem Hotkey (Standard Strg+Alt+X).':
        "La mappa rilevata è sbagliata: nasconde la mappa, azzera il timer, il round non viene contato. Funziona anche in gioco con l'hotkey (predefinito Ctrl+Alt+X).",
    'Die Map stimmt – Hinweis „unsicher“ ausblenden.':
        "La mappa è giusta – nascondi l'avviso «incerto».",
    'als falsch verworfen':
        'scartata come sbagliata',
    'Ping {ms} ms':
        'ping {ms} ms',
    'Ø Kills':
        'Ø uccisioni',
    '4K':
        '4K',
    'Entkommen':
        'Fuggiti',
    'entkommen':
        'fuggito',
    'tot':
        'morto',
    'aufgegeben':
        'abbandonato',
    'verlassen':
        'uscito',
    'Stats-Seite öffnen, wenn DBD beendet wird':
        'Apri la pagina statistiche quando DBD viene chiuso',
    'Stats-Seite öffnen':
        'Apri pagina statistiche',
    '⚠ Unbekannter Status auf der Stats-Seite: {list} – zählt nicht. Bitte melden („Diagnose kopieren“).':
        '⚠ Stato sconosciuto nella pagina statistiche: {list} – non contato. Segnalalo («Copia diagnostica»).',
    '⚠ Lücke: zwischen {start} und {end} fehlen vielleicht Matches – die Seite zeigt nur die letzten 30. Seite öfter öffnen.':
        '⚠ Lacuna: potrebbero mancare partite tra {start} e {end} – la pagina mostra solo le ultime 30. Apri la pagina più spesso.',
    '⚠ {n}× andere Map als erkannt, zuletzt {when}: erkannt {ours}, laut Seite {theirs}.':
        "⚠ {n}× una mappa diversa da quella rilevata, l'ultima {when}: rilevata {ours}, la pagina dice {theirs}.",
    "⚠ Das Userscript ist veraltet (Version {old}, aktuell {new}) – unter „Im Browser einrichten“ auf „Skript installieren“ klicken und in Tampermonkey bestätigen.":
        "⚠ L'userscript è obsoleto (versione {old}, attuale {new}) – in «Configura nel browser» fai clic su «Installa script» e conferma in Tampermonkey.",
    'Stats-Seite konnte nicht geöffnet werden: {error}':
        'Impossibile aprire la pagina statistiche: {error}',
    'DBD beendet – Stats-Seite geöffnet; das Userscript speichert die Matches.':
        "DBD chiuso – pagina statistiche aperta; l'userscript salva le partite.",
    'Userscript nicht gefunden: {error}':
        'Userscript non trovato: {error}',
    'Userscript in die Zwischenablage kopiert. In Tampermonkey: „Neues Skript erstellen“ → alles ersetzen (Strg+A, Strg+V) → Speichern. Danach stats.deadbydaylight.com öffnen und anmelden.':
        'Userscript copiato negli appunti. In Tampermonkey: «Crea un nuovo script» → sostituisci tutto (Ctrl+A, Ctrl+V) → Salva. Poi apri stats.deadbydaylight.com e accedi.',
    'Offizielle Match-Daten: {n} Matches gelesen, {new} neu – Datei gelöscht.':
        'Dati partita ufficiali: {n} partite lette, {new} nuove – file eliminato.',
    'Offizielle Match-Daten: zwischen {start} und {end} fehlen vielleicht Matches (die Seite zeigt nur die letzten 30).':
        'Dati partita ufficiali: potrebbero mancare partite tra {start} e {end} (la pagina mostra solo le ultime 30).',
    '{name} gelesen, aber nicht gelöscht: {error}':
        '{name} letto, ma non eliminato: {error}',
    '{name} ist keine Match-Datei von Fog Scout – bleibt liegen.':
        "{name} non è un file partite di Fog Scout – lasciato com'è.",
    'Unbekannter Status auf der Stats-Seite: „{status}“ – zählt nicht für Kills/Escapes. Bitte melden.':
        'Stato sconosciuto nella pagina statistiche: «{status}» – non contato per uccisioni/fughe. Segnalalo.',
    'Schliesst du DBD nach mindestens einer Runde, öffnet das Programm stats.deadbydaylight.com im Browser. Das Userscript speichert dann die letzten 30 Matches, das Programm liest sie ein und löscht die Datei. Nie während DBD läuft.':
        "Quando chiudi DBD dopo almeno un round, il programma apre stats.deadbydaylight.com nel browser. L'userscript salva allora le ultime 30 partite; il programma le legge ed elimina il file. Mai mentre DBD è in esecuzione.",
    'Kopiert das Userscript in die Zwischenablage. In Tampermonkey „Neues Skript erstellen“, alles ersetzen und speichern. Es liest nur die Match-Liste, die die Seite selbst lädt – keine Konto- oder Login-Daten – und schickt nichts irgendwohin.':
        "Copia l'userscript negli appunti. In Tampermonkey «Crea un nuovo script», sostituisci tutto e salva. Legge solo l'elenco delle partite che la pagina carica da sé – nessun dato di account o di accesso – e non invia nulla da nessuna parte.",
    'Öffnet stats.deadbydaylight.com jetzt. Mit installiertem Userscript kommen die Matches gleich danach an.':
        "Apre ora stats.deadbydaylight.com. Con l'userscript installato le partite arrivano subito dopo.",
    'Vom Programm erkannt: {seen} von {n} ({share})':
        'Rilevati dal programma: {seen} di {n} ({share})',
    'Nicht erkannt (oder das Programm lief nicht): {list}':
        'Non rilevati (o il programma non era in esecuzione): {list}',
    'Rundenende erkannt: Median {off} gegenüber dem Ende laut Seite ({n} Runden; + = später)':
        'Fine round rilevata: mediana {off} rispetto alla fine sulla pagina ({n} round; + = più tardi)',
    '{n} Mio.':
        '{n}M',
    'Ø BP':
        'Ø BP',
    '{n} × Match überschneidet sich mit einer Runde – nur die Runde zählt.':
        '{n} × una partita si sovrappone a un round: conta solo il round.',
    '✓ {n} × Rundenende nicht erkannt, aber mit der Dauer laut Stats-Seite gezählt.':
        '✓ {n} × fine round non rilevata, ma contata con la durata dalla pagina statistiche.',
    'Runden vom Map-Banner bis zum Rundenende (ab 1 min), nur lokal gespeichert. Kills, Escapes und Bloodpoints laut stats.deadbydaylight.com, sobald eine Runde dort zugeordnet ist.':
        'Round dal banner della mappa alla fine del round (da 1 min), salvati solo in locale. Uccisioni, fughe e Punti Sangue da stats.deadbydaylight.com appena un round è collegato a una partita lì.',
    '{n}× Abandon':
        '{n}× abbandoni',
    'Ein Skin oder neuer Killer steht unter seinem eigenen Namen? Zeile markieren, Killer wählen, „Zuordnen“ – gilt auch rückwirkend.':
        'Un outfit o un nuovo Killer compare con un nome proprio? Seleziona la riga, scegli il Killer, «Assegna» – vale anche per i round passati.',
    'Abgleich mit der Stats-Seite':
        'Confronta con la pagina statistiche',
    'Noch keine offiziellen Daten.':
        'Ancora nessun dato ufficiale.',
    'sofort':
        'immediato',
    'HWiNFO läuft nicht: CPU-Temperatur, CPU-Leistung und FPS fehlen.':
        'HWiNFO non è in esecuzione: mancano temperatura CPU, potenza CPU e FPS.',
    'Systemwerte: HWiNFO läuft nicht – CPU-Temperatur, CPU-Leistung und FPS fehlen in dieser Runde.':
        'Valori di sistema: HWiNFO non è in esecuzione – in questo round mancano temperatura CPU, potenza CPU e FPS.',
    'Vorwoche {value}':
        'settimana scorsa {value}',
    '{n} Pkt.':
        '{n} pt',
    'Montag bis jetzt gegenüber der Vorwoche (Mo–So); Custom und Farming zählen nicht.':
        'Da lunedì a ora rispetto alla settimana precedente (lun–dom); partite personalizzate e farming non contano.',
    'Sicherung: {files} nach {folder}/ kopiert (die letzten {n} Stände bleiben).':
        'Backup: {files} copiati in {folder}/ (vengono conservate le ultime {n} copie).',
    '{n} Dateien, zuletzt {day}':
        '{n} file, ultimo {day}',
    '1 Datei, zuletzt {day}':
        '1 file, ultimo {day}',
    'behalten (nie aufgeräumt)':
        'conservata (mai ripulita)',
    'wartet auf den YouTube-Upload':
        'in attesa del caricamento su YouTube',
    'auf YouTube':
        'su YouTube',
    'Karte im Spiel':
        'Mappa nel gioco',
    'OBS läuft nicht, oder sein WebSocket-Server ist aus':
        'OBS non è in esecuzione o il suo server WebSocket è disattivato',
    'OBS antwortet nicht':
        'OBS non risponde',
    'OBS hat die Verbindung getrennt':
        'OBS ha chiuso la connessione',
    'noch keine':
        'ancora nessuno',
    'Tägliche Kopie von rounds.jsonl und official.jsonl nach {folder}/ (nur bei Änderungen, die letzten {n} Stände je Datei; vor „Alle Runden löschen“ eine zusätzliche): {state}':
        'Copia giornaliera di rounds.jsonl e official.jsonl in {folder}/ (solo se ci sono modifiche, le ultime {n} copie per file; una in più prima di «Elimina tutti i round»): {state}',
    'Verstanden':
        'Ho capito',
    'Offizielle Match-Daten':
        'Dati partita ufficiali',
    "1. Tampermonkey im Browser installieren (Chrome/Edge: in den Details der Erweiterung „Allow User Scripts“ einschalten).\n2. „Skript installieren“ klicken und in Tampermonkey bestätigen. Oder „Skript kopieren“ und dort als neues Skript einfügen und speichern.\n3. Auf stats.deadbydaylight.com anmelden.\nBeim Öffnen der Seite kommen neue Matches von selbst dazu (die letzten 30).":
        "1. Installa Tampermonkey nel browser (Chrome/Edge: attiva «Allow User Scripts» nei dettagli dell'estensione).\n2. Fai clic su «Installa script» e conferma in Tampermonkey. Oppure «Copia script», incollalo lì come nuovo script e salva.\n3. Accedi a stats.deadbydaylight.com.\nQuando la pagina si apre, i nuovi match si aggiungono da soli (gli ultimi 30).",
    'Alle Matches neu speichern':
        'Salva di nuovo tutte le partite',
    'Öffnet die Stats-Seite so, dass das Userscript ihre letzten 30 Matches noch einmal speichert, auch wenn keines neu ist – nach einer Neuinstallation oder wenn die Datei verloren ging.':
        "Apre la pagina statistiche in modo che l'userscript salvi ancora una volta le sue ultime 30 partite anche se nessuna è nuova – dopo una nuova installazione o se il file è andato perso.",
    "Die Stats-Seite öffnet sich im Browser. Das Userscript (ab Version {n}) speichert ihre letzten 30 Matches noch einmal, auch wenn keines neu ist; das Programm übernimmt sie gleich – bekannte zählen nur einmal. Kommt keine Datei: in der Console des Browsers (F12) steht, ob das Skript läuft. Ältere Userscripts: vorher auf „Skript installieren“ klicken.":
        "La pagina statistiche si apre nel browser. L'userscript (versione {n} o più recente) salva ancora una volta le sue ultime 30 partite anche se nessuna è nuova; il programma le prende subito – quelle già note contano una volta sola. Se non arriva nessun file: la console del browser (F12) dice se lo script è in esecuzione. Userscript più vecchi: prima fai clic su «Installa script».",
    'Verlauf':
        'Andamento',
    'Nur Runden, die einem Match auf der Stats-Seite zugeordnet sind. Die Maus über einer Säule zeigt Wert und Anzahl der Runden.':
        'Solo round collegati a una partita sulla pagina statistiche. Passa il mouse su una colonna per il suo valore e il numero di round.',
    'Killer – Ø Kills {per}':
        'Killer – Ø uccisioni {per}',
    'Survivor – entkommen {per}':
        'Sopravvissuto – fughe {per}',
    'pro Stunde':
        "all'ora",
    'pro Tag':
        'al giorno',
    'pro Woche':
        'a settimana',
    'KW {n}':
        'S{n}',
    '{when}: Ø {kills} Kills · {n} Runden':
        '{when}: Ø {kills} uccisioni · {n} round',
    '{when}: {share} entkommen · {n} Runden':
        '{when}: {share} fughe · {n} round',
    'Keine Killer-Runden mit offiziellen Daten in dieser Auswahl.':
        'Nessun round da Killer con dati ufficiali in questa selezione.',
    'Keine Survivor-Runden mit offiziellen Daten in dieser Auswahl.':
        'Nessun round da Sopravvissuto con dati ufficiali in questa selezione.',
    'Ø {kills} Kills':
        'Ø {kills} uccisioni',
    '{share} entkommen':
        '{share} fughe',
    'Meldung, wenn Match-Daten eingelesen und gelöscht wurden':
        'Avvisa quando i dati partita sono stati letti ed eliminati',
    'Zeigt unten rechts kurz, wie viele Matches gelesen wurden und dass die Datei gelöscht ist – nicht, solange DBD im Vordergrund ist. Im Log steht es immer.':
        'Mostra brevemente in basso a destra quante partite sono state lette e che il file è stato eliminato – non mentre DBD è in primo piano. Il log lo riporta sempre.',
    '{n} Matches gelesen, davon {new} neu. Die Datei wurde gelöscht.':
        '{n} partite lette, di cui {new} nuove. Il file è stato eliminato.',
    '{name} wurde gelesen, konnte aber nicht gelöscht werden – Details im Log.':
        '{name} è stato letto ma non è stato possibile eliminarlo – dettagli nel log.',
    'Links oben (über der Karte)':
        'In alto a sinistra (sopra la mappa)',
    'Rechts oben':
        'In alto a destra',
    'GPU: {name}':
        'GPU: {name}',
    'GPU: keine NVIDIA-Karte gefunden':
        'GPU: nessuna scheda NVIDIA trovata',
    'CPU-Temperatur: aus HWiNFO':
        'Temperatura CPU: da HWiNFO',
    'Systemwerte (CPU/GPU-Temperatur, Auslastung, VRAM, RAM)':
        'Valori di sistema (temperatura CPU/GPU, carico, VRAM, RAM)',
    'nach Map':
        'per mappa',
    'nach Killer':
        'per Killer',
    'GPU Ø °C':
        'GPU Ø °C',
    'GPU max':
        'GPU max',
    'CPU Ø °C':
        'CPU Ø °C',
    'CPU max':
        'CPU max',
    'GPU Ø Last':
        'GPU Ø carico',
    'Ø Watt':
        'Ø watt',
    'Noch keine Systemwerte in dieser Auswahl (Tab Overlay → Systemwerte einschalten).':
        'Ancora nessun valore di sistema in questa selezione (scheda Overlay → attiva i valori di sistema).',
    'GPU DROSSELT (TEMP.)':
        'GPU RALLENTATA (TEMP.)',
    'GPU DROSSELT (HW)':
        'GPU RALLENTATA (HW)',
    'Hotspot max {v} °C':
        'hot spot max {v} °C',
    'Hotspot max':
        'Hot spot max',
    'GPU-Temperatur – Ø {per}':
        'Temperatura GPU – media {per}',
    'Noch keine GPU-Temperaturen in dieser Auswahl.':
        'Ancora nessuna temperatura GPU in questa selezione.',
    '{when}: Ø {avg} °C · max {max} °C · {n} Runden':
        '{when}: Ø {avg} °C · max {max} °C · {n} round',
    'Nur Runden, in denen die Systemwerte-Anzeige an war. „Gedrosselt“: Sekunden, in denen die GPU wegen Hitze oder Hardware langsamer lief (nur NVIDIA). „–“: nicht erfasst – CPU-Temperatur und FPS brauchen HWiNFO.':
        'Solo round con la visualizzazione dei valori di sistema attiva. Limitazione: secondi in cui la GPU è andata più lenta per calore o hardware (solo NVIDIA). «–»: non registrato – temperatura CPU e FPS richiedono HWiNFO.',
    'Eigene Position (mit der Maus verschieben)':
        'Posizione personalizzata (trascina col mouse)',
    'SYSTEMWERTE':
        'VALORI DI SISTEMA',
    'Direkt über der Karte (wandert mit)':
        'Subito sopra la mappa (si sposta con essa)',
    'Schriftgrösse':
        'Dimensione carattere',
    'Übersicht':
        'Panoramica',
    'Aktuelle Map':
        'Mappa attuale',
    'Rundenzeit':
        'Durata round',
    'läuft':
        'in corso',
    'letzte Runde':
        'ultimo round',
    '4K: {n} von {total}':
        '4K: {n} di {total}',
    '{n} Survivor-Runden':
        '{n} round da Sopravvissuto',
    '{n} normal':
        '{n} normali',
    '{n} Farming-Runden · Ø {bp} BP':
        '{n} round di farming · Ø {bp} BP',
    'Spielzeit heute: {time}':
        'Giocato oggi: {time}',
    'Systemwerte sind aus (Tab Overlay → Systemwerte).':
        'I valori di sistema sono disattivati (scheda Overlay → Valori di sistema).',
    'Systemwerte gibt es nur unter Windows.':
        'I valori di sistema sono disponibili solo su Windows.',
    'Erscheinen, sobald DBD läuft.':
        'Compaiono appena DBD è in esecuzione.',
    'OK':
        'OK',
    '4 Kills · leer = weniger als {n} Runden':
        '4 uccisioni · vuoto = meno di {n} round',
    'Killer × Map – Ø Kills laut Stats-Seite':
        'Killer × mappa – Ø uccisioni dalla pagina statistiche',
    'Maps – am häufigsten gespielt':
        'Mappe – le più giocate',
    'Median {time}':
        'mediana {time}',
    'Noch keine Killer-Runde mit Ergebnis von der Stats-Seite.':
        'Ancora nessun round da Killer con un risultato dalla pagina statistiche.',
    '{map} · {killer}: Ø {kills} Kills ({n} Runden)':
        '{map} · {killer}: Ø {kills} uccisioni ({n} round)',
    '{n} Matches':
        '{n} partite',
    '{time} gespielt':
        '{time} giocati',
    'Ø Bloodpoints':
        'Ø Punti Sangue',
    'Ø Rundendauer':
        'Ø durata round',
    'Anzeigen':
        'Mostra',
    'Kartenbild nicht lesbar: {error}':
        'Immagine mappa non leggibile: {error}',
    'Keine Map gewählt':
        'Nessuna mappa selezionata',
    'Blendet die gewählte Map jetzt als Overlay ein – die Erkennung übernimmt beim nächsten Match wieder.':
        "Mostra ora la mappa selezionata nell'overlay – alla prossima partita il rilevamento riprende il controllo.",
    'Ziehen, um den Kasten zu verschieben':
        'Trascina per spostare questo riquadro',
    'Anordnung zurücksetzen':
        'Ripristina disposizione',
    'Die Kästen der Seiten lassen sich am Griff rechts im Titel verschieben.':
        'I riquadri delle pagine si possono spostare con la maniglia a destra del titolo.',
    'Stellt die Kästen auf allen Seiten, die Reiter-Reihen (Statistik, Overlay) und die Navigation links wieder in die ursprüngliche Reihenfolge.':
        "Riporta nell'ordine originale i riquadri di tutte le pagine, le righe di schede (Statistiche, Overlay) e la navigazione a sinistra.",
    'Das Programm liest beim Match-Start den Map-Namen aus dem Bild. Hake die Sprache an, in der du Dead by Daylight spielst (mehrere gehen).':
        "Il programma legge il nome della mappa dall'immagine all'inizio di una partita. Spunta la lingua in cui giochi a Dead by Daylight (anche più di una).",
    'Die Karte erscheint beim Match-Start von selbst und verschwindet nach der Runde. „automatisch“ legt sie in den schwarzen Rand neben dem Spielbild (Ultrawide) bzw. neben das DBD-Fenster.':
        "La mappa compare da sola all'inizio di una partita e sparisce dopo il round. «automatico» la mette nel bordo nero accanto all'immagine di gioco (ultrawide) o accanto alla finestra di DBD.",
    'Die wichtigsten Tasten – zum Ändern draufklicken und die neue Kombination drücken. Alle Tasten findest du später unter Einstellungen.':
        'I tasti più importanti – fai clic su uno per cambiarlo, poi premi la nuova combinazione. Tutti i tasti sono poi in Impostazioni.',
    'Einrichtung starten':
        'Avvia configurazione',
    'Öffnet noch einmal die Einrichtung vom ersten Start: Spielsprache, Overlay-Position und die wichtigsten Tasten.':
        "Riapre la configurazione del primo avvio: lingua di gioco, posizione dell'overlay e i tasti più importanti.",
    'Suchen (Strg+F)':
        'Cerca (Ctrl+F)',
    'Strg+F':
        'Ctrl+F',
    'Suchen: Einstellung, Seite, Map, Aktion, Runde …':
        'Cerca: impostazione, pagina, mappa, azione, round …',
    'Pfeiltasten wählen · Enter öffnen · Strg+Enter im Spiel bzw. die Aufnahme · Esc schliesst':
        'Frecce scelgono · Invio apre · Ctrl+Invio nel gioco o nella registrazione · Esc chiude',
    'Aktionen':
        'Azioni',
    'Seiten':
        'Pagine',
    'Vorschlag von {ki}':
        'Suggerito da {ki}',
    'Enter':
        'Invio',
    'Strg+Enter':
        'Ctrl+Invio',
    '{ki} fragen: „{q}“':
        'Chiedi a {ki}: «{q}»',
    'Schickt nur die Frage und die Namen der Einstellungen an {ki}':
        'Invia a {ki} solo la domanda e i nomi delle impostazioni',
    '{ki} denkt nach …':
        '{ki} sta pensando …',
    '{ki} hat nichts Passendes gefunden.':
        '{ki} non ha trovato nulla di adatto.',
    '{ki} hat die Frage abgelehnt.':
        '{ki} ha rifiutato la domanda.',
    '{ki}: Die Antwort wurde abgeschnitten – die Frage enger stellen und noch einmal versuchen.':
        '{ki}: la risposta è stata troncata – fai una domanda più precisa e riprova.',
    '{ki} ist gerade überlastet – in ein paar Minuten noch einmal versuchen.':
        '{ki} è sovraccarico in questo momento – riprova tra qualche minuto.',
    '{ki} hat die Anfrage nicht angenommen – zu gross oder vom gewählten Modell nicht unterstützt.':
        '{ki} non ha accettato la richiesta – troppo grande o non supportata dal modello scelto.',
    'Annahmen':
        'Ipotesi',
    'Anzahl':
        'Numero',
    'Anzahl = {what}':
        'Numero = {what}',
    'Der Killer nimmt dem Generator {lost} Ladungen (Regressions-Ereignisse: {events}).':
        'Il killer toglie {lost} cariche al generatore (eventi di regressione: {events}).',
    'Diminishing Returns anwenden':
        'Applica i rendimenti decrescenti',
    'Ein Generator, Survivor 1 allein':
        'Un generatore, sopravvissuto 1 da solo',
    'Ein Generator, {n} Survivor':
        'Un generatore, {n} sopravvissuti',
    'Fünf Generatoren, alle zusammen':
        'Cinque generatori, tutti insieme',
    'Fünf Generatoren, jeder allein':
        'Cinque generatori, ognuno da solo',
    'Killer kommt bei':
        'Il killer arriva al',
    'Mit Diminishing Returns: {on} · ohne: {off} (ein Generator, alle, ohne Killer).':
        'Con rendimenti decrescenti: {on} · senza: {off} (un generatore, tutti, senza killer).',
    'Rechner':
        'Calcolatore',
    'Situation':
        'Situazione',
    'Survivor {n}':
        'Sopravvissuto {n}',
    'S{n}: {v} c/s':
        'S{n}: {v} c/s',
    'Ein verfehlter Skill Check kostet (Anteil am Generator): {odds}':
        'Una prova di abilità fallita costa (quota del generatore): {odds}',
    'Ein Great Skill Check bringt (Anteil am Generator, im Mittel): {odds}':
        'Una prova di abilità ottima dà (quota del generatore, in media): {odds}',
    'Jeder erfolgreiche Skill Check bringt zusätzlich (Anteil am Generator, im Mittel): {odds}':
        'Ogni prova di abilità riuscita dà in più (quota del generatore, in media): {odds}',
    'Skill-Check-Chance je Sekunde (mit den gewählten Perks): {odds}':
        'Probabilità di una prova di abilità al secondo (con le competenze scelte): {odds}',
    'Tempo am Generator (Ladungen pro Sekunde, Grundwert 1): {speeds}':
        'Velocità al generatore (cariche al secondo, base 1): {speeds}',
    'Werte aus dem Dead by Daylight Wiki (deadbydaylight.wiki.gg, Stand {date}), nach jedem Patch zu prüfen. Nicht berechnet: {names}.':
        'Valori dal Dead by Daylight Wiki (deadbydaylight.wiki.gg, al {date}), da verificare dopo ogni patch. Non calcolati: {names}.',
    'mit Killer':
        'con killer',
    'ohne Killer':
        'senza killer',
    'verletzte, sterbende oder aufgehängte Survivor':
        'sopravvissuti feriti, morenti o appesi',
    'Tokens (Haken an anderen als der Obsession)':
        "gettoni (ganci su sopravvissuti diversi dall'ossessione)",
    'neu entzündete Totems':
        'totem riaccesi',
    '1 = die Survivor sind im Terrorradius':
        '1 = i sopravvissuti sono nel raggio di terrore',
    'Kicks mit aktivem Perk (20 % statt 5 %)':
        'calci con il perk attivo (20 % invece di 5 %)',
    'Haken, die diesen Generator treffen':
        'ganci che colpiscono questo generatore',
    'Downs per Basisangriff in 32 m um diesen Generator':
        'atterramenti con attacco base entro 32 m da questo generatore',
    'Downs, während dieser Generator markiert ist':
        'atterramenti mentre questo generatore è segnato',
    'Einsätze auf diesen Generator':
        'usi su questo generatore',
    'Tokens beim ersten Kick':
        'gettoni al primo calcio',
    'so oft wird dieser Generator blockiert':
        'quante volte questo generatore viene bloccato',
    'erste Haken (1–3)':
        'primi ganci (1–3)',
    '1 = dieser Generator ist am Start blockiert':
        "1 = questo generatore è bloccato all'inizio",
    'An (wie im Spiel seit Patch 9.6.0): von mehreren Tempo-Boni zählt der grösste voll, der zweite halb, der dritte zu einem Viertel, der vierte zu einem Achtel. Aus: alle Boni zählen voll – zum Vergleich.':
        'Attivo (come nel gioco dalla patch 9.6.0): tra più bonus di velocità il maggiore conta per intero, il secondo per metà, il terzo per un quarto, il quarto per un ottavo. Disattivo: tutti i bonus contano per intero – per confronto.',
    'Eingerechnet: {what}.':
        'Incluso: {what}.',
    'Kicks und die Anzahl je Killer-Perk gelten für jeden Generator einzeln.':
        'I calci e il numero per ogni perk del killer valgono per ciascun generatore.',
    '+{p} % Tempo':
        '+{p} % di velocità',
    '+{p} % Tempo, wenn mindestens ein weiterer Survivor mitrepariert':
        '+{p} % di velocità se almeno un altro sopravvissuto ripara insieme',
    '+{p} % Tempo je weiterem Survivor am Generator (höchstens {max} %), für alle dort':
        '+{p} % di velocità per ogni altro sopravvissuto al generatore (massimo {max} %), per tutti i presenti',
    '+{p} % Tempo für alle am Generator; er regressiert halb so schnell':
        '+{p} % di velocità per tutti al generatore; regredisce a metà velocità',
    '+{p} % Tempo für alle, {s} s lang nach einem gemeinsam fertigen Generator':
        '+{p} % di velocità per tutti per {s} s dopo un generatore completato insieme',
    'jeder Great Skill Check in Folge bringt {p} % mehr Bonus (bis {n} Tokens)':
        'ogni prova di abilità ottima consecutiva dà il {p} % di bonus in più (fino a {n} gettoni)',
    'Skill Checks kommen öfter: +{p} Prozentpunkte Chance je Sekunde':
        'le prove di abilità arrivano più spesso: +{p} punti percentuali di probabilità al secondo',
    'Skill Checks kommen für alle am Generator öfter: +{p} Prozentpunkte Chance je Sekunde':
        'le prove di abilità arrivano più spesso per tutti al generatore: +{p} punti percentuali di probabilità al secondo',
    'Skill Checks der Survivor kommen öfter: +{p} Prozentpunkte Chance je Sekunde':
        'le prove di abilità dei sopravvissuti arrivano più spesso: +{p} punti percentuali di probabilità al secondo',
    'ein verfehlter Skill Check kostet die Survivor {p} % Fortschritt mehr':
        'una prova di abilità fallita costa ai sopravvissuti il {p} % di progresso in più',
    'ein verfehlter Skill Check kostet {p} % Fortschritt mehr':
        'una prova di abilità fallita costa il {p} % di progresso in più',
    'jeder erfolgreiche Skill Check der anderen bringt im Mittel +{p} % Fortschritt (W20)':
        'ogni prova di abilità riuscita degli altri dà in media +{p} % di progresso (d20)',
    'ein verfehlter Skill Check kostet {p} % weniger Fortschritt':
        'una prova di abilità fallita costa il {p} % di progresso in meno',
    '+{p} Prozentpunkte Skill-Check-Chance je Token':
        '+{p} punti percentuali di probabilità di prova di abilità per gettone',
    'jeder Generator braucht {v} Ladungen weniger':
        'ogni generatore richiede {v} cariche in meno',
    'ein Generator braucht {v} Ladungen weniger':
        'un generatore richiede {v} cariche in meno',
    '−{p} % Tempo je Anzahl (höchstens {max} %)':
        '−{p} % di velocità per unità (massimo {max} %)',
    '−{first} % Tempo beim ersten, −{p} % je weiterem (höchstens {max} %)':
        '−{first} % di velocità per il primo, −{p} % per ogni successivo (massimo {max} %)',
    'ein Kick nimmt {total} % statt {base} %':
        'un calcio toglie il {total} % invece del {base} %',
    'ein Kick nimmt {p} % mehr; die Regression steigt in {s} s von {a} % auf {b} %':
        'un calcio toglie il {p} % in più; la regressione sale dal {a} % al {b} % in {s} s',
    'Regression mit {p} % für {s} s nach dem Kick':
        'regressione al {p} % per {s} s dopo il calcio',
    'Regression mit {p} %, solange niemand repariert':
        'regressione al {p} % finché nessuno ripara',
    'nimmt dem Generator sofort {p} %':
        'toglie subito il {p} % al generatore',
    'der erste Kick nimmt {p} % mehr je Token und blockiert {s} s je Token':
        'il primo calcio toglie il {p} % in più per gettone e blocca per {s} s per gettone',
    'blockiert den Generator {s} s':
        'blocca il generatore per {s} s',
    '{p} % bei {n}':
        '{p} % con {n}',
    '+{p} % Tempo, bis {n} Ladungen übertragen sind':
        '+{p} % di velocità finché non sono trasferite {n} cariche',
    'Noch kein Perk gewählt.':
        'Nessun perk scelto.',
    'Was die gewählten Perks tun':
        'Cosa fanno i perk scelti',
    'Rechner zurücksetzen':
        'Reimposta calcolatore',
    'Leert alle Builds und setzt die Annahmen auf die Startwerte.':
        'Svuota tutte le build e riporta le ipotesi ai valori iniziali.',
    'Runden vom Map-Banner bis zum Rundenende (ab 1 min), nur lokal gespeichert.':
        'Partite dal banner della mappa alla fine (da 1 min), salvate solo in locale.',
    ' für Survivor {n}':
        ' per il sopravvissuto {n}',
    'Andere heilen':
        'Curare gli altri',
    'Aufheben und Ablegen':
        'Raccogliere e lasciare',
    'Aufhängen':
        'Appendere al gancio',
    'Aufschlüsselung':
        'Dettaglio',
    'Ausgangstor öffnen':
        "Aprire il cancello d'uscita",
    'Bedingung':
        'Condizione',
    'Befreien':
        'Liberare dal gancio',
    'Bester nächster Perk':
        'Miglior perk successivo',
    'Bewegung (Haste, Hindered)':
        'Movimento (Haste, Hindered)',
    'Build A':
        'Build A',
    'Build A ist gemerkt: die Spalten „Build A“ und „Unterschied“ zeigen ihn neben dem, was jetzt gewählt ist (− = jetzt schneller bzw. kürzer).':
        'La build A è memorizzata: le colonne «Build A» e «Differenza» la mostrano accanto alla scelta attuale (− = ora più veloce o più breve).',
    'Ducken':
        'Accovacciato',
    'Ein Generator braucht 90 Ladungen, ein Survivor schafft 1 pro Sekunde; jeder weitere am selben Generator kostet alle 15 % Tempo.':
        'Un generatore richiede 90 cariche, un sopravvissuto ne aggiunge 1 al secondo; ogni altro sullo stesso generatore costa a tutti il 15 % di velocità.',
    'Erholen am Boden (bis 95 %)':
        'Recupero a terra (fino al 95 %)',
    'Fenster, langsam':
        'Finestra, lento',
    'Fenster, mittel':
        'Finestra, medio',
    'Fenster, schnell':
        'Finestra, veloce',
    'Fenster-Vault':
        'Scavalcare una finestra',
    'Gehen':
        'Camminando',
    'Generator beschädigen':
        'Danneggiare un generatore',
    'Geschwindigkeit in m/s. Für Haste zusammen mit Hindered nennt das Wiki keine eigene Formel – gerechnet wird wie bei Aktionen (Annahme).':
        'Velocità in m/s. Per Haste insieme a Hindered la wiki non indica una formula propria: si calcola come per le azioni (ipotesi).',
    'Grundwert':
        'Valore base',
    'Haken (Befreien, Sabotieren)':
        'Ganci (liberare, sabotare)',
    'Haken sabotieren':
        'Sabotare un gancio',
    'Heilen und Erholen':
        'Cura e recupero',
    'Hex-Totem segnen':
        'Benedire un totem Hex',
    'Item':
        'Oggetto',
    'Killer mit 3,85 m/s':
        'Killer a 3,85 m/s',
    'Killer mit 4,4 m/s':
        'Killer a 4,4 m/s',
    'Killer mit 4,6 m/s':
        'Killer a 4,6 m/s',
    'Killer: Aktionen':
        'Killer: azioni',
    'Killer: Bewegung':
        'Killer: movimento',
    'Killer: Erholung nach Angriffen':
        'Killer: recupero dopo gli attacchi',
    'Kriechen':
        'Strisciando',
    'Tokens des Perks':
        'gettoni del perk',
    'Mit Diminishing Returns: {on} · ohne: {off} ({what}).':
        'Con rendimenti decrescenti: {on} · senza: {off} ({what}).',
    'Nach einem Fehlschlag':
        'Dopo un attacco mancato',
    'Nach einem Treffer':
        'Dopo un colpo a segno',
    'Nennwert':
        'Valore nominale',
    'Noch kein Perk gewählt, der in diesem Bereich wirkt.':
        'Nessun perk scelto che agisca in questo ambito.',
    'Palette oder Wand zerstören':
        'Distruggere un bancale o una parete',
    'Palette, langsam':
        'Bancale, lento',
    'Palette, schnell':
        'Bancale, veloce',
    'Perk-Bilder: eigene Bilder (PNG oder WebP, benannt wie der Perk) im Ordner „{folder}“ des Datenordners erscheinen nach dem nächsten Start in den Auswahllisten.':
        'Immagini dei perk: le proprie immagini (PNG o WebP, con il nome del perk) nella cartella «{folder}» della cartella dati compaiono negli elenchi dopo il prossimo avvio.',
    'Perks kombinieren und ausrechnen, was sie nach Diminishing Returns bringen':
        'Combina i perk e calcola quanto rendono dopo i rendimenti decrescenti',
    'Quelle':
        'Fonte',
    'Rennen':
        'Correndo',
    'Reparieren (Generatoren)':
        'Riparazione (generatori)',
    'Sich selbst heilen (Med-Kit)':
        'Curarsi da soli (kit medico)',
    'Spind durchsuchen':
        'Controllare un armadietto',
    'Sterbende aufheben':
        'Rialzare un sopravvissuto morente',
    'Survivor im Team':
        'Sopravvissuti nella squadra',
    'Tempo {p} %':
        'velocità {p} %',
    'Tore mit Strom':
        'cancelli alimentati',
    'Totem reinigen':
        'Purificare un totem',
    'Totem segnen':
        'Benedire un totem',
    'Totems, Truhen, Tore':
        'Totem, forzieri, cancelli',
    'Tragen':
        'Trasportando',
    'Truhe öffnen':
        'Aprire un forziere',
    'Unterschied':
        'Differenza',
    'Vaults (Fenster, Paletten)':
        'Scavalcamenti (finestre, bancali)',
    'Vergisst Build A; die Tabelle zeigt wieder nur die jetzige Auswahl.':
        'Dimentica la build A; la tabella mostra di nuovo solo la scelta attuale.',
    'Vergleich beenden':
        'Termina confronto',
    'Von mehreren Boni (oder Mali) auf dasselbe zählt der grösste voll, der zweite zur Hälfte, der dritte zu 25 %, der vierte zu 12,5 %, jeder weitere zu 5 % (seit Patch 9.6.0). Boni werden addiert, Mali multipliziert.':
        'Di più bonus (o malus) sulla stessa cosa il maggiore conta per intero, il secondo per metà, il terzo per il 25 %, il quarto per il 12,5 %, ogni altro per il 5 % (dalla patch 9.6.0). I bonus si sommano, i malus si moltiplicano.',
    'Zeit je Aktion; ohne Grundwert im Wiki steht nur das Tempo da.':
        'Tempo per azione; senza un valore base nella wiki è indicata solo la velocità.',
    'alle':
        'tutti',
    'die Hälfte':
        'la metà',
    'ein Generator, alle zusammen: {a} → {b}':
        'un generatore, tutti insieme: {a} → {b}',
    'eine':
        'uno',
    'gesund':
        'in salute',
    'höchstens {p}':
        'al massimo {p}',
    'im Boon-Bereich':
        "nell'area del Boon",
    'im Terrorradius':
        'nel raggio di terrore',
    'in Reichweite':
        'nel raggio',
    'mit der Obsession':
        "con l'Ossessione",
    'nach Auslösung':
        "dopo l'attivazione",
    'nach einer Befreiung':
        'dopo una liberazione',
    'solange das Hex-Totem steht':
        'finché il totem Hex è in piedi',
    'verletzt':
        'ferito',
    'wirkt mit':
        'agisce con',
    'zu {k}. am Generator: ×{c}':
        'in {k} al generatore: ×{c}',
    'zählt zu':
        'conta per',
    '{n} Hakenstufen':
        '{n} fasi di gancio',
    '{n} Survivor am Leben':
        '{n} sopravvissuti in vita',
    '{n} verletzt, sterbend oder am Haken':
        '{n} feriti, morenti o al gancio',
    '{n} Tokens':
        '{n} gettoni',
    '{side}: kein freier Platz im Build.':
        '{side}: nessuno spazio libero nella build.',
    '{side}: kein weiterer Perk ändert hier etwas.':
        '{side}: nessun altro perk cambia qualcosa qui.',
    '{s} s lang':
        'per {s} s',
    'Tempo (relativ)':
        'Velocità relativa',
    '+{n} Ladungen im Werkzeugkasten':
        '+{n} cariche nella cassetta degli attrezzi',
    '+{p} % Tempo mit dem Werkzeugkasten (Add-on: zählt voll)':
        '+{p} % di velocità con la cassetta degli attrezzi (accessorio: conta per intero)',
    'Add-on: 100 %':
        'accessorio: 100 %',
    'Add-ons':
        'Accessori',
    'Bedingte Perks zählen als aktiv (z. B. Resilience = verletzt, Hope = Tore mit Strom); die Bedingung steht in der Aufschlüsselung. Ein Werkzeugkasten wirkt beim Reparieren und Sabotieren, ein Med-Kit beim Heilen; Add-ons zählen voll (keine Diminishing Returns).':
        'I perk condizionali contano come attivi (es. Resilience = ferito, Hope = cancelli alimentati); la condizione è indicata nel dettaglio. Una cassetta degli attrezzi agisce riparando e sabotando, un kit medico curando; gli accessori contano per intero (nessun rendimento decrescente).',
    'Grundgeschwindigkeit':
        'Velocità base',
    'keine regulären Skill Checks, solange der Werkzeugkasten läuft':
        'nessuna prova di abilità normale finché dura la cassetta degli attrezzi',
    '+ {n} weitere':
        '+ altri {n}',
    'Update gesperrt: OBS nimmt gerade auf – der Neustart würde die Aufnahme beenden. Aufnahme stoppen, dann noch einmal auf „Aktualisieren und neu starten“ klicken.':
        'Aggiornamento bloccato: OBS sta registrando – il riavvio interromperebbe la registrazione. Ferma la registrazione, poi fai di nuovo clic su «Aggiorna e riavvia».',
    'Ohne berechenbare Wirkung: {names}.':
        'Senza un effetto calcolabile: {names}.',
    '1 = die Survivor leiden nach dem Heilen unter dem Effekt':
        "1 = i sopravvissuti subiscono l'effetto dopo la cura",
    'nur {name} zählt':
        'conta solo {name}',
    'Tokens':
        'Gettoni',
    '{ki} hat unverständlich geantwortet.':
        '{ki} ha dato una risposta illeggibile.',
    '{ki} ist nicht erreichbar – keine Internetverbindung?':
        '{ki} non è raggiungibile – nessuna connessione internet?',
    '{ki}: Zu viele Anfragen – gleich noch einmal versuchen.':
        '{ki}: troppe richieste – riprova tra un momento.',
    'Kein API-Key – unter Einstellungen → Verbindungen → {ki} eintragen.':
        'Nessuna chiave API – inseriscila in Impostazioni → Connessioni → {ki}.',
    'Im grossen Clip-Editor unter „Mehr“ › „KI und Vorlagen“: Du schreibst, was mit dem Schnitt passieren soll, {ki} schlägt Schritte vor, du übernimmst oder verwirfst sie. Gesendet werden nur deine Bitte und der Schnitt als Zahlen – kein Bild, kein Dateiname. Braucht einen eigenen API-Key.':
        'Nel grande editor di clip, in «Altro» › «IA e modelli»: scrivi cosa deve succedere al montaggio, {ki} suggerisce i passi, tu li applichi o li scarti. Vengono inviati solo la tua richiesta e il montaggio come numeri – nessuna immagine, nessun nome di file. Richiede una tua chiave API.',
    '{ki}':
        '{ki}',
    'Im Clip-Editor {ki} nutzen':
        "Usa {ki} nell'editor di clip",
    'z. B. erste 10 s weg, ab 0:40 doppelt so schnell, als Short':
        'ad es. togli i primi 10 s, velocità doppia da 0:40, come short',
    'Vorschlagen':
        'Suggerisci',
    'Schickt deine Bitte und den Schnitt als Zahlen (Zeiten, Tempo, Blenden – kein Bild, kein Dateiname) an {ki}; nichts wird geändert, bevor du übernimmst.':
        'Invia a {ki} la tua richiesta e il montaggio come numeri (tempi, velocità, dissolvenze – nessuna immagine, nessun nome di file); nulla cambia finché non lo applichi.',
    'Übernehmen':
        'Applica',
    'Führt die vorgeschlagenen Schritte aus – ein Schritt zum Rückgängigmachen (Strg+Z).':
        'Esegue i passi suggeriti – un solo passo da annullare (Ctrl+Z).',
    'Verwerfen':
        'Scarta',
    'Vergisst den Vorschlag; der Schnitt bleibt, wie er ist.':
        "Dimentica il suggerimento; il montaggio resta com'è.",
    'Aus – in Einstellungen → Verbindungen → {ki} „Im Clip-Editor {ki} nutzen“ einschalten und einen API-Key eintragen.':
        "Off – attiva «Usa {ki} nell'editor di clip» in Impostazioni → Connessioni → {ki} e inserisci una chiave API.",
    'Der Schnitt hat sich inzwischen geändert – bitte neu vorschlagen.':
        'Nel frattempo il montaggio è cambiato – chiedi di nuovo un suggerimento.',
    '{ki} hat keinen passenden Schritt gefunden.':
        '{ki} non ha trovato alcun passo adatto.',
    'Übernommen – Strg+Z macht es rückgängig.':
        'Applicato – Ctrl+Z lo annulla.',
    'übersprungen: {why}':
        'saltato: {why}',
    'unbekannte Aktion':
        'azione sconosciuta',
    'Zeiten fehlen':
        'tempi mancanti',
    'Bereich zu kurz oder ausserhalb':
        'intervallo troppo corto o fuori',
    'Tempo nicht erlaubt':
        'velocità non disponibile',
    '{a}–{b} mit Tempo {f}×':
        '{a}–{b} a velocità {f}×',
    'würde alles entfernen':
        'rimuoverebbe tutto',
    '{a}–{b} herausgeschnitten':
        '{a}–{b} tagliato',
    'nur {a}–{b} behalten':
        'tenuto solo {a}–{b}',
    'Stelle ausserhalb':
        'momento fuori',
    'Schnitt bei {a}':
        'diviso a {a}',
    'keine Änderung':
        'nessuna modifica',
    'Blende ungültig':
        'dissolvenza non disponibile',
    'Standbild: Dauer ungültig':
        'fermo immagine: durata non consentita',
    'Untertitel zu kurz':
        'sottotitolo troppo corto',
    '{n} weitere Schritte nicht ausgeführt (höchstens {max})':
        'altri {n} passi non eseguiti (al massimo {max})',
    'Gerade nicht möglich – erst die laufende Bearbeitung beenden, dann übernehmen.':
        'Non possibile ora – termina prima la modifica in corso, poi applica.',
    'Standbild bei {a} für {s} s':
        'fermo immagine a {a} per {s} s',
    'Blende ohne Dauer':
        'dissolvenza senza durata',
    'Blenden: ein {i} s, aus {o} s':
        'dissolvenze: entrata {i} s, uscita {o} s',
    'Export-Art unbekannt':
        'tipo di esportazione sconosciuto',
    'Export-Art: {m}':
        'tipo di esportazione: {m}',
    'nur bei Export-Art Short':
        'solo con tipo di esportazione Short',
    'Text fehlt':
        'testo mancante',
    'Short-Titel „{t}“':
        'titolo dello short «{t}»',
    'Untertitel: Zeiten fehlen':
        'sottotitolo: tempi mancanti',
    'zu viele Untertitel':
        'troppi sottotitoli',
    'Untertitel {a}–{b}: „{t}“':
        'sottotitolo {a}–{b}: «{t}»',
    '{ki}: Diesem API-Key fehlt das Recht, die Liste der Modelle zu lesen („api.model.read“) – in der {ki_site} erlauben („API-Key holen“ öffnet sie).':
        '{ki}: a questa chiave API manca il permesso di leggere l’elenco dei modelli («api.model.read») – concedilo nella {ki_site} («Ottieni chiave API» la apre).',
    '{ki}: Dieser API-Key darf keine Anfragen senden – in der {ki_site} prüfen („API-Key holen“ öffnet sie).':
        '{ki}: questa chiave API non può inviare richieste – controllala nella {ki_site} («Ottieni chiave API» la apre).',
    '{ki}: Der API-Key wird nicht angenommen – unter Einstellungen → Verbindungen prüfen („API-Key holen“ öffnet die {ki_site}).':
        '{ki}: la chiave API non viene accettata – controllala in Impostazioni → Connessioni («Ottieni chiave API» apre la {ki_site}).',
    '{ki}: Kein Guthaben mehr auf dem API-Konto – Einstellungen → Verbindungen → „Guthaben aufladen“.':
        "{ki}: credito esaurito sull'account API – Impostazioni → Connessioni → «Aggiungi credito».",
    'API-Key holen':
        'Ottieni chiave API',
    'Guthaben aufladen':
        'Aggiungi credito',
    'Öffnet die Seite „API keys“ der {ki_site} im Browser ({ki_site_host}). Dort einen Key anlegen und hier einfügen.':
        'Apre nel browser la pagina «API keys» della {ki_site} ({ki_site_host}). Crea lì una chiave e incollala qui.',
    'Öffnet die Seite „Billing“ der {ki_site} im Browser. Die API wird getrennt von einem {ki}-Abo im Voraus bezahlt; dort lässt sich auch ein monatliches Ausgabenlimit setzen.':
        "Apre nel browser la pagina «Billing» della {ki_site}. L'API si paga in anticipo, separatamente da un abbonamento {ki}; lì puoi anche impostare un limite di spesa mensile.",
    'Zeigt in der Suche (Strg+F) die Zeile „{ki} fragen“. Erst wenn du sie wählst, gehen deine Frage und die Namen der Einstellungen, Seiten und Aktionen an {ki} ({ki_host}) – nie Runden, Maps oder Spieldaten. Braucht einen eigenen API-Key.':
        'Mostra la riga «Chiedi a {ki}» nella ricerca (Ctrl+F). Solo quando la scegli, la tua domanda e i nomi di impostazioni, pagine e azioni vengono inviati a {ki} ({ki_host}) – mai round, mappe o dati di gioco. Richiede una tua chiave API.',
    'Schickt eine kleine Probefrage an {ki} und sagt, ob der API-Key angenommen wird (kostet einen kleinen Betrag deines API-Guthabens).':
        'Invia a {ki} una piccola domanda di prova e dice se la chiave API viene accettata (costa una piccola parte del tuo credito API).',
    'Entfernt den API-Key von diesem PC; die Suche fragt {ki} dann nicht mehr.':
        'Rimuove la chiave API da questo PC; la ricerca non chiederà più a {ki}.',
    'In der Suche {ki} fragen können':
        'Lascia che la ricerca chieda a {ki}',
    'API-Key':
        'Chiave API',
    'Key prüfen':
        'Verifica chiave',
    'Key löschen':
        'Elimina chiave',
    '{ki}: Key funktioniert.':
        '{ki}: la chiave funziona.',
    '{ki}: prüfe den Key …':
        '{ki}: verifica della chiave …',
    '{ki}: kein API-Key eingetragen.':
        '{ki}: nessuna chiave API inserita.',
    '{ki}: Das sieht nicht wie ein API-Key aus (beginnt mit {ki_prefix}).':
        '{ki}: non sembra una chiave API (inizia con {ki_prefix}).',
    '{ki}: Key eingetragen.':
        '{ki}: chiave inserita.',
    'Einrichtung':
        'Configurazione',
    'Optional':
        'Facoltativo',
    '{n} von {total} angesehen':
        '{n} di {total} visti',
    'Killer – am häufigsten':
        'Killer – i più frequenti',
    'Runden dieser Auswahl':
        'Partite di questa selezione',
    'Alle Runden der Auswahl':
        'Tutte le partite della selezione',
    'Weitere Auswertungen':
        'Altre analisi',
    'Region: {name}':
        'Regione: {name}',
    'Killer: {name}':
        'Killer: {name}',
    'Map: {name}':
        'Mappa: {name}',
    'Modus: {name}':
        'Modalità: {name}',
    'Ohne Farming':
        'Senza farming',
    'Diesen Filter entfernen – die Statistik zeigt dann wieder alle.':
        'Rimuovi questo filtro – le statistiche mostrano di nuovo tutto.',
    'Zurück zur Übersicht der Statistik.':
        'Torna alla panoramica delle statistiche.',
    'Öffnet „{name}“ mit allen Zahlen dazu.':
        'Apre «{name}» con tutti i numeri.',
    'Öffnet die ganze Rundenliste dieser Auswahl – dort lassen sich Runden korrigieren, löschen und exportieren.':
        "Apre l'elenco completo delle partite di questa selezione – lì si possono correggere, eliminare ed esportare.",
    'Favoriten':
        'Preferite',
    'Favorit':
        'Preferita',
    'Favorit an/aus':
        'Preferita sì/no',
    'Realm …':
        'Reame …',
    'Nur die Maps eines Realms zeigen.':
        'Mostra solo le mappe di un reame.',
    'Merkt die Map als Favorit – „Favoriten“ oben zeigt nur diese.':
        'Segna la mappa come preferita – «Preferite» in alto mostra solo queste.',
    'Noch keine Favoriten. Eine Map anklicken und rechts „Favorit“ drücken – oder Rechtsklick auf eine Kachel.':
        'Ancora nessuna preferita. Clicca una mappa e premi «Preferita» a destra – oppure clic destro su una tessera.',
    'Nur Fehler':
        'Solo errori',
    'Alle Zeilen zeigen. Die Zahl sagt, wie viele das Log hält.':
        'Mostra tutte le righe. Il numero dice quante ne contiene il log.',
    'Nur diese Art zeigen – noch ein Klick nimmt sie dazu oder weg. Die Zahl sagt, wie viele Zeilen dieser Art das Log hält.':
        'Mostra solo questo tipo – un altro clic lo aggiunge o lo toglie. Il numero dice quante righe di questo tipo contiene il log.',
    'Zeigt nur die Fehler – zum schnellen Nachsehen, was schiefging.':
        'Mostra solo gli errori – per vedere subito cosa è andato storto.',
    'schnellste':
        'più veloce',
    'Schritt {n} von {total}':
        'Passo {n} di {total}',
    'Sprache':
        'Lingua',
    'Sprache dieses Programms:':
        'Lingua di questo programma:',
    'Weiter':
        'Avanti',
    'Zurück':
        'Indietro',
    'Überspringen':
        'Salta',
    'Einrichtung: {step}':
        'Configurazione: {step}',
    'Aufgeteilt':
        'Dettaglio',
    'CPU-Temperatur':
        'Temperatura CPU',
    'GPU gedrosselt':
        'GPU rallentata',
    'GPU-Leistung':
        'Potenza GPU',
    'GPU-Speicher':
        'Memoria GPU',
    'GPU-Temperatur':
        'Temperatura GPU',
    'Hotspot':
        'Hot spot',
    'Höchstwert':
        'Massimo',
    'Höchstwerte':
        'Valori massimi',
    'RAM':
        'RAM',
    'Runden, zusammen {time}':
        'round, {time} in totale',
    'VRAM':
        'VRAM',
    'Wert':
        'Valore',
    '{n} von {total}':
        '{n} di {total}',
    'Ø CPU-Temperatur':
        'Ø temperatura CPU',
    'Ø GPU-Last':
        'Ø carico GPU',
    'Ø GPU-Leistung':
        'Ø potenza GPU',
    'Ø GPU-Temperatur':
        'Ø temperatura GPU',
    'über {n} Runden':
        'su {n} round',
    'Bilanz: Ø 2,8 Kills · 12 Runden':
        'Record: Ø 2.8 uccisioni · 12 round',
    'Infos und Schrift (Name, Timer, Bilanz, Server)':
        'Info e testo (nome, timer, record, server)',
    'Eigenes Element unter der Karte':
        'Elemento a sé sotto la mappa',
    'Eigenes Element über der Karte':
        'Elemento a sé sopra la mappa',
    'Eigenes Element, eigene Position':
        'Elemento a sé, posizione propria',
    'Mit der Karte verbunden, unten':
        'Unito alla mappa, sotto',
    'Mit der Karte verbunden, oben':
        'Unito alla mappa, sopra',
    'Infos':
        'Info',
    'INFOS':
        'INFO',
    'In OBS ist der Wiederholungspuffer nicht aktiviert – OBS: Einstellungen → Ausgabe → Wiederholungspuffer → „Wiederholungspuffer aktivieren“ und übernehmen. Ohne ihn gibt es keine Sofort-Clips (F8) und keinen Vorlauf.':
        'Il buffer di replay di OBS non è attivato – OBS: Impostazioni → Uscita → Buffer di replay → «Abilita buffer di replay» e applica. Senza di esso non ci sono clip istantanee (F8) né pre-roll.',
    'Wiederholungspuffer in OBS nicht aktiviert (Einstellungen → Ausgabe → Wiederholungspuffer)':
        'Buffer di replay non attivato in OBS (Impostazioni → Uscita → Buffer di replay)',
    'Karten im selben Balken gleich breit':
        'Schede nella stessa barra larghe uguali',
    'Zu einer Spalte zusammenführen':
        'Unisci in una colonna',
    'Die Karten, die im selben schwarzen Balken stehen, werden so breit gezeichnet wie die breiteste von ihnen – untereinander ergeben sie eine Spalte mit bündigen Rändern.':
        "Le schede che stanno nella stessa barra nera vengono disegnate larghe quanto la più larga – una sotto l'altra formano una colonna con bordi allineati.",
    'Heute unter die Systemwerte, die Musik unter Heute, alle gleich breit – eine Spalte im Balken der Systemwerte. Rückgängig mit Strg+Z.':
        'Oggi sotto i valori di sistema, la musica sotto oggi, tutti con la stessa larghezza – una colonna nella barra dei valori di sistema. Annulla con Ctrl+Z.',
    'Cover':
        'Copertina',
    'Wie der Stil':
        'Come lo stile',
    'Rund':
        'Arrotondato',
    'Eckig':
        'Quadrato',
    '{what} ist hier schon so gross wie möglich – ab {cap} % ändert der Regler nichts mehr (der schwarze Balken ist voll).':
        '{what} è già al massimo qui – da {cap} % in su il cursore non cambia nulla (la barra nera è piena).',
    'Grösser mit „Karte darf grösser als der Balken werden“ (ragt dann ins Spielbild).':
        "Più grande con «La mappa può diventare più grande della barra» (sconfina poi nell'immagine di gioco).",
    'Spielbild':
        'Immagine di gioco',
    'Map-Name':
        'Nome mappa',
    'Gold (Standard)':
        'Oro (predefinito)',
    'Blutrot':
        'Rosso sangue',
    'Eisblau':
        'Blu ghiaccio',
    'Giftgrün':
        'Verde tossico',
    'Lila':
        'Viola',
    '„Heute“: Runden, Spielzeit, Ø Kills/Entkommen, Uhrzeit':
        '«Oggi»: round, tempo di gioco, Ø uccisioni/fughe, orologio',
    'Eine eigene Karte, solange eine Map im Match zu sehen ist: wie viele Runden du heute gespielt hast, wie lange, Ø Kills bzw. Entkommen laut Stats-Seite und die Uhrzeit. Position darunter, Grösse über den Grössenregler („Heute“ wählen).':
        "Una scheda a sé mentre in partita c'è una mappa sullo schermo: quanti round hai giocato oggi, per quanto tempo, Ø uccisioni o fughe dalla pagina statistiche e l'ora. Posizione sotto, dimensione tramite il cursore della dimensione (scegli «Oggi»).",
    'Dunkle Fläche hinter „Heute“':
        'Area scura dietro «Oggi»',
    'Vorlage':
        'Preimpostazione',
    # 1.57.42: own presets
    'Eigene Vorlagen':
        'Preset personali',
    'Eigene: {name}':
        'Personale: {name}',
    'Gib zuerst einen Namen für die Vorlage ein.':
        'Inserisci prima un nome per il preset.',
    'Speichert Position und Grösse aller Elemente unter diesem Namen – danach oben unter „Vorlage“ wählbar.':
        'Salva posizione e dimensione di tutti gli elementi con questo nome – poi è selezionabile in alto sotto «Preset».',
    'Wähle oben unter „Vorlage“ eine eigene Vorlage aus.':
        'Scegli in alto sotto «Preset» uno dei tuoi preset.',
    'Löscht die oben unter „Vorlage“ gewählte eigene Vorlage (oder die mit dem eingegebenen Namen).':
        'Elimina il preset personale scelto in alto sotto «Preset» (o quello con il nome inserito).',
    'Eigene Vorlage löschen':
        'Elimina preset personale',
    'Vorlage anwenden':
        'Applica preimpostazione',
    'Alles links':
        'Tutto a sinistra',
    'Alles rechts':
        'Tutto a destra',
    'Verteilt: Karte links, Werte rechts':
        'Distribuito: mappa a sinistra, valori a destra',
    'Vorlage „{name}“ angewendet.':
        'Preimpostazione «{name}» applicata.',
    'Setzt Karte, Systemwerte, „Heute“ und Musik auf einmal auf die gewählte Anordnung. „Rückgängig“ holt die vorherige zurück.':
        'Mette subito mappa, valori di sistema, «Oggi» e musica nella disposizione scelta. «Annulla modifica» riporta quella precedente.',
    'Weich ein- und ausblenden':
        'Dissolvenza morbida in entrata e uscita',
    'In kleinen DBD-Fenstern ausblenden':
        'Nascondi nelle finestre di DBD piccole',
    'Kleines DBD-Fenster ({w}×{h}) – Overlay ausgeblendet, Runden werden weiter gezählt und aufgenommen.':
        'Finestra di DBD piccola ({w}×{h}) – overlay nascosto, i round vengono comunque contati e registrati.',
    'Update gesperrt: eine Runde läuft. Nach dem Rundenende noch einmal auf „Aktualisieren und neu starten“ klicken.':
        'Aggiornamento bloccato: è in corso un round. Fai di nuovo clic su «Aggiorna e riavvia» quando il round è finito.',
    'Alle Farming-Runden der Auswahl, auch mit „Farming ausblenden“. Falsch erkannt? Unter „Letzte Runden“ ändern. Wartezeit „sofort“: Die Lobby war schon voll.':
        'Tutti i round di farming della selezione, anche con «Nascondi farming». Riconosciuto male? Cambialo in «Ultimi round». Attesa immediata: la lobby era già piena.',
    'Keine Farming-Runden in dieser Auswahl.':
        'Nessun round di farming in questa selezione.',
    '{n} als Killer · {m} als Survivor':
        '{n} da Killer · {m} da Sopravvissuto',
    'Spielzeit':
        'Tempo di gioco',
    'vom Map-Banner bis zum Rundenende':
        'dal banner della mappa alla fine del round',
    'BP':
        'BP',
    '{n} gespeicherte Matches haben ein Loadout, aber keines davon ist in dieser Auswahl. Custom Games zählen nur mit dem Rollen-Filter „Custom Games“, Farming-Runden nicht mit „Farming ausblenden“, Matches unter einer Minute, vor der ersten Fog-Scout-Runde oder gelöschte gar nicht.':
        '{n} partite salvate hanno un loadout, ma nessuna è in questa selezione. Le partite personalizzate contano solo con il filtro ruolo «Partite personalizzate», i round di farming non con «Nascondi farming», le partite più brevi di un minuto, precedenti al primo round di Fog Scout o eliminate mai.',
    'DBD-Fenster wieder gross genug – Overlay wieder an.':
        'Finestra di DBD di nuovo abbastanza grande – overlay di nuovo attivo.',
    'Overlay anzeigen':
        "Mostra l'overlay",
    'Hauptschalter: aus = das Programm zeigt im Spiel nichts (Karte, Systemwerte, Heute, Musik). Erkennung, Statistik und Aufnahmen laufen weiter. Auch als Knopf in der Übersicht.':
        'Interruttore generale: off = il programma non mostra nulla nel gioco (mappa, valori di sistema, Oggi, musica). Rilevamento, statistiche e registrazioni continuano. Anche come pulsante nella panoramica.',
    'Overlay eingeschaltet.':
        'Overlay attivato.',
    'Overlay ausgeschaltet – die Erkennung läuft weiter.':
        'Overlay disattivato – il rilevamento continua.',
    'Overlay ausschalten':
        'Disattiva overlay',
    'Overlay einschalten':
        'Attiva overlay',
    'Blendet alles aus, was das Programm im Spiel zeigt – Karte, Systemwerte, Heute, Musik. Die Erkennung, Statistik und Aufnahmen laufen weiter.':
        'Nasconde tutto ciò che il programma mostra nel gioco – mappa, valori di sistema, Oggi, musica. Rilevamento, statistiche e registrazioni continuano.',
    'Zeigt das Overlay im Spiel wieder an.':
        "Mostra di nuovo l'overlay nel gioco.",
    'Karte, Systemwerte und „Heute“ blenden in einer Drittelsekunde ein und aus, statt hart zu erscheinen. Die Musik hat ihr eigenes Häkchen.':
        'Mappa, valori di sistema e «Oggi» compaiono e scompaiono in dissolvenza in un terzo di secondo invece di apparire di colpo. La musica ha una casella a sé.',
    'Unter „Heute“':
        'Sotto «Oggi»',
    'Unter der Musik':
        'Sotto la musica',
    'Eine halb durchsichtige dunkle Fläche mit runden Ecken hinter „Heute“.':
        "Un'area scura semitrasparente con angoli arrotondati dietro «Oggi».",
    'HEUTE':
        'OGGI',
    'ENTKOMMEN ':
        'FUGHE ',
    'HEUTE ':
        'OGGI ',
    'UHR ':
        'TEMPO ',
    '{n} RUNDEN · {time}':
        '{n} ROUND · {time}',
    'Ø KILLS ':
        'Ø UCCISIONI ',
    'NORMAL ':
        'NORMALI ',
    'FARMING ':
        'FARMING ',
    'BP/H ':
        'BP/H ',
    'OLED-Schwarz':
        'Nero OLED',
    'Hintergründe fast schwarz statt dunkelgrau – passt zu OLED-Bildschirmen und geht mit jeder Akzentfarbe. Im hellen Modus ohne Wirkung.':
        "Sfondi quasi neri invece che grigio scuro – adatto agli schermi OLED e sta bene con ogni colore d'accento. Nessun effetto in modalità chiara.",
    'Eigene Farbe':
        'Colore personalizzato',
    'Eigene Farbe …':
        'Colore personalizzato …',
    'Beliebige Farbe wählen – das Programm passt die Helligkeit an, bis alles lesbar ist.':
        'Scegli un colore qualsiasi – il programma ne regola la luminosità finché tutto è leggibile.',
    '„Läuft gerade“: Titel, Interpret und Cover':
        '«In riproduzione»: titolo, artista e copertina',
    'Liest Titel und Interpret aus der Windows-Mediensteuerung (dieselbe Liste wie beim Lautstärkeregler von Windows) – nur Anzeige, das Programm steuert nichts und speichert nichts.':
        'Legge titolo e artista dai controlli multimediali di Windows (lo stesso elenco del pannello volume di Windows) – solo visualizzazione, il programma non controlla nulla e non salva nulla.',
    'Unter den Systemwerten':
        'Sotto i valori di sistema',
    'Rechts unten im Balken':
        'In basso a destra nella barra',
    'Links unten im Balken':
        'In basso a sinistra nella barra',
    'MUSIK':
        'MUSICA',
    'läuft gerade':
        'in riproduzione',
    'Albumcover zeigen':
        "Mostra la copertina dell'album",
    'Auch Videos zeigen (YouTube, Twitch …) – aus: nur Musik':
        'Mostra anche i video (YouTube, Twitch …) – off: solo musica',
    'Die Mediensteuerung meldet auch Videos aus dem Browser. An: ein Video erscheint als „▶ Titel“ mit dem Kanal darunter. Aus: die Karte zeigt nur Musik. Unterschieden wird am Album: Musikdienste melden eins, ein Video nicht.':
        "I controlli multimediali segnalano anche i video del browser. On: un video compare come «▶ Titolo» con il canale sotto. Off: la scheda mostra solo musica. Distinti dall'album: i servizi musicali ne indicano uno, un video no.",
    'Balken in der Farbe des Covers':
        'Barra nel colore della copertina',
    'Dunkle Fläche hinter Karte und Infos':
        'Area scura dietro la mappa e le sue righe',
    'Dunkle Fläche hinter den Systemwerten':
        'Area scura dietro i valori di sistema',
    'Eine halb durchsichtige dunkle Fläche mit runden Ecken hinter Karte, Timer und Infozeilen (auch hinter „Warte auf Map“) – gut lesbar über hellen Stellen im Spiel.':
        "Un'area scura semitrasparente con angoli arrotondati dietro mappa, timer e righe di info (anche dietro «In attesa della mappa») – facile da leggere sopra le parti chiare del gioco.",
    'Eine halb durchsichtige dunkle Fläche mit runden Ecken hinter Systemwerten und „Heute“.':
        "Un'area scura semitrasparente con angoli arrotondati dietro i valori di sistema e «Oggi».",
    'Restzeit statt Länge (−1:46)':
        'Tempo rimanente invece della durata (−1:46)',
    'Dunkle Fläche hinter der Musikkarte':
        'Area scura dietro la scheda musicale',
    'Weich ein- und ausblenden (auch beim nächsten Lied)':
        'Dissolvenza morbida in entrata e uscita (anche al brano successivo)',
    'Der Fortschrittsbalken nimmt die Hauptfarbe des Albumcovers an, wie bei Spotify. Graue Cover: weiss.':
        'La barra di avanzamento prende il colore principale della copertina, come in Spotify. Copertine grigie: bianco.',
    'Rechts neben dem Balken steht, wie lange das Lied noch läuft, statt seiner Gesamtlänge.':
        'A destra della barra: quanto dura ancora il brano invece della sua durata totale.',
    'Eine halb durchsichtige dunkle Fläche mit runden Ecken hinter Cover und Text – gut lesbar, wenn die Karte über hellen Stellen im Spiel liegt.':
        "Un'area scura semitrasparente con angoli arrotondati dietro copertina e testo – facile da leggere quando la scheda sta sopra parti chiare del gioco.",
    'Die Musikkarte blendet in einer Drittelsekunde ein und aus, statt hart zu erscheinen – auch wenn ein neues Lied beginnt.':
        'La scheda musicale compare e scompare in dissolvenza in un terzo di secondo invece di apparire di colpo – anche quando inizia un nuovo brano.',
    'Das Bild zum Lied links neben Titel und Interpret – Windows liefert es mit; es bleibt nur im Speicher.':
        "L'immagine del brano a sinistra di titolo e artista – la fornisce Windows; resta solo in memoria.",
    'Gross – Cover oben, Titel darunter':
        'Grande – copertina sopra, titolo sotto',
    'Kompakt – Cover links':
        'Compatta – copertina a sinistra',
    'Fortschritt des Lieds zeigen':
        "Mostra l'avanzamento del brano",
    'Unter Titel und Künstler: wie weit das Lied ist, mit Balken und Länge – wie in Spotify.':
        'Sotto titolo e artista: a che punto è il brano, con una barra e la sua durata – come in Spotify.',
    'KARTE · Strg+Mausrad = Grösse':
        'MAPPA · Ctrl+rotellina = dimensione',
    'Ziehst: {name}':
        'Trascinamento: {name}',
    'Unter der Maus: {name}':
        'Sotto il mouse: {name}',
    'Kartenstil':
        'Stile mappa',
    'Kartenstil: {style}.':
        'Stile mappa: {style}.',
    'Map wählen …':
        'Scegli mappa …',
    'Zur Seite Maps: eine Map von Hand anzeigen (Doppelklick oder „Anzeigen“). Beim nächsten Match übernimmt die automatische Erkennung wieder.':
        'Alla pagina Mappe: mostra una mappa a mano (doppio clic o «Mostra»). Alla prossima partita il rilevamento automatico riprende il controllo.',
    'Erscheint automatisch, sobald im Match das Map-Banner kommt – oder von Hand über „Map wählen“.':
        'Compare da sola appena in partita arriva il banner della mappa – oppure a mano con «Scegli mappa».',
    'Wann zeigen':
        'Quando mostrare',
    'Alle Maps':
        'Tutte le mappe',
    'Zuletzt gespielt':
        'Giocate per ultime',
    'Suchen: Name, Realm, Abkürzung …':
        'Cerca: nome, Realm, abbreviazione …',
    'Klick oder Enter = gross ansehen · Doppelklick oder Strg+Enter = jetzt anzeigen. Die Erkennung übernimmt beim nächsten Match wieder.':
        'Clic o Invio = vista grande · doppio clic o Ctrl+Invio = mostra ora. Alla prossima partita il rilevamento riprende il controllo.',
    'Zurück zu den Karten des Realms (Esc).':
        'Torna alle mappe del Realm (Esc).',
    'Allgemein':
        'Generale',
    'Alle Einstellungen zurücksetzen':
        'Ripristina tutte le impostazioni',
    'Alle Einstellungen zurückgesetzt.':
        'Tutte le impostazioni ripristinate.',
    'Standard wiederherstellen':
        'Ripristina predefinito',
    'Ausschalten':
        'Disattiva',
    '{free} von {total} Regionen freigegeben':
        '{free} di {total} regioni consentite',
    'DBD läuft gerade – die Änderung gilt erst nach einem Neustart von DBD.':
        'DBD è in esecuzione – la modifica ha effetto solo dopo il riavvio di DBD.',
    'Suchen …':
        'Cerca …',
    'Setzt jede Einstellung auf die Auslieferung zurück (Overlay, Hotkeys, Erkennung, Server-Auswahl im Programm …). Runden, Match-Daten und eigene Bilder bleiben; das Programm startet danach neu. Vorher sichern: „Einstellungen exportieren“.':
        'Riporta ogni impostazione allo stato di consegna (overlay, hotkey, rilevamento, la scelta delle regioni nel programma …). Round, dati partita e immagini personali restano; poi il programma si riavvia. Prima fai un backup: «Esporta impostazioni».',
    'Grösse {pct} %':
        'dimensione {pct} %',
    'Eigene Einstellungen dieser Map: {what}':
        'Impostazioni proprie di questa mappa: {what}',
    'Eigene Grösse und Drehung zurücksetzen':
        'Ripristina dimensione e rotazione proprie',
    'Kartenbild ersetzen …':
        'Sostituisci immagine mappa …',
    'Im schwarzen Rand, solange die Karte im Match zu sehen ist. Das meiste kommt von Windows und vom NVIDIA-Treiber. CPU-Temperatur, CPU-Leistung, Hotspot und FPS misst nur HWiNFO („Shared Memory Support“ an). Fehlt ein Wert, fehlt auch sein Feld. FPS zeigen auch Steam und die Xbox Game Bar, ohne HWiNFO.':
        'Nella barra nera mentre in partita la mappa è sullo schermo. La maggior parte viene da Windows e dal driver NVIDIA. Temperatura CPU, potenza CPU, hotspot e FPS li misura solo HWiNFO («Shared Memory Support» attivo). Se un valore manca, manca anche il suo campo. Gli FPS li mostrano anche Steam e la Xbox Game Bar, senza HWiNFO.',
    'Stärkster CPU-Kern (Last)':
        'Core CPU più carico (carico)',
    'CPU-Leistung in Watt (HWiNFO)':
        'Potenza CPU in watt (HWiNFO)',
    'In jeder Darstellung':
        'In ogni visualizzazione',
    'KERN MAX':
        'CORE MASSIMO',
    '{n} % Leistung':
        '{n} % potenza',
    'Der Prozessorkern mit der meisten Last. DBD nutzt nur wenige Kerne – einer kann voll sein, während die CPU-Last niedrig aussieht. Von HWiNFO, sonst von Windows. Gilt für jede Darstellung. Standard aus.':
        'Il core del processore con il carico maggiore. DBD usa solo pochi core: uno può essere al massimo mentre il carico CPU sembra basso. Da HWiNFO, altrimenti da Windows. Vale per ogni visualizzazione. Di norma disattivato.',
    'Was der Prozessor gerade verbraucht, nur mit HWiNFO. Gilt für jede Darstellung. Standard aus.':
        'Quanto consuma ora il processore, solo con HWiNFO. Vale per ogni visualizzazione. Di norma disattivato.',
    'Standard (wie ausgeliefert)':
        'Standard (come consegnato)',
    'Fenster {size}':
        'finestra {size}',
    'alle Fenstergrössen':
        'tutte le dimensioni di finestra',
    'Gilt für: {window}':
        'Vale per: {window}',
    'Gilt für: {maps} · {window}':
        'Vale per: {maps} · {window}',
    'nur {map}':
        'solo {map}',
    'alle Maps (keine Map eingeblendet)':
        'tutte le mappe (nessuna mappa sullo schermo)',
    'Letzte 7 Tage':
        'Ultimi 7 giorni',
    'Letzte 30 Tage':
        'Ultimi 30 giorni',
    'Rolle/Killer':
        'Ruolo/Killer',
    'Weitere 100 Runden anzeigen':
        'Mostra altri 100 round',
    'Runden exportieren':
        'Esporta round',
    '{n} Runden exportiert: {path}':
        '{n} round esportati: {path}',
    'Median':
        'Mediana',
    '{n} Runden':
        '{n} round',
    'Längste':
        'Più lunga',
    'Die Liste zeigt die neuesten 100 Runden der Auswahl; jeder Klick hängt 100 ältere an.':
        "L'elenco mostra i 100 round più recenti della selezione; ogni clic ne aggiunge 100 più vecchi.",
    'Server-Tab öffnen':
        'Apri la scheda Server',
    'Match-Daten einrichten …':
        'Configura dati partita …',
    'Einrichten …':
        'Configura …',
    'Noch keine Runden heute':
        'Ancora nessun round oggi',
    'Stats-Seite':
        'Pagina statistiche',
    'nicht eingerichtet':
        'non configurato',
    'Match-Daten':
        'Dati partita',
    'Zu Einstellungen → Match-Daten → Offizielle Match-Daten: einmal das Userscript in den Browser, danach zählen Kills, Entkommen und Bloodpoints in der Statistik.':
        "A Impostazioni → Dati partita → Dati partita ufficiali: l'userscript nel browser una volta, poi uccisioni, fughe e Punti Sangue contano nelle statistiche.",
    'CPU DROSSELT (TEMP.)':
        'CPU RALLENTATA (TEMP.)',
    'CPU gedr.':
        'CPU rall.',
    'GPU gedr.':
        'GPU rall.',
    'CPU gedrosselt':
        'CPU rallentata',
    'CPU Ø W':
        'CPU Ø W',
    'CPU-Leistung':
        'Potenza CPU',
    'Kern Ø %':
        'Core Ø %',
    'Ø CPU-Leistung':
        'Ø potenza CPU',
    'Ø stärkster CPU-Kern':
        'Ø core CPU più carico',
    'Niedrigstes FPS-Tief':
        'FPS low minimo',
    'Ø FPS':
        'Ø FPS',
    'Ø FPS-Tief':
        'Ø FPS low',
    'FPS Ø':
        'FPS Ø',
    'FPS Tief':
        'FPS low',
    'Klick: sortieren · Rechtsklick: Spalten ein-/ausblenden':
        'Clic: ordina · clic destro: mostra/nascondi colonne',
    'Alle Spalten zeigen':
        'Mostra tutte le colonne',
    'Exportieren …':
        'Esporta …',
    'Zeitraum':
        'Intervallo di tempo',
    'Von':
        'Da',
    'Bis':
        'A',
    'TT.MM.JJJJ HH:MM – auch nur ein Datum (ganzer Tag) oder nur eine Uhrzeit (heute); leer = offen.':
        "GG.MM.AAAA HH:MM – va bene anche solo una data (tutto il giorno) o solo un'ora (oggi); vuoto = aperto.",
    'Gestern':
        'Ieri',
    'Alles':
        'Tutto',
    'Eigener Zeitraum':
        'Intervallo personalizzato',
    'Filter':
        'Filtri',
    'Custom Games einschliessen':
        'Includi partite personalizzate',
    'Farming-Runden einschliessen':
        'Includi round di farming',
    'Spalten':
        'Colonne',
    'Start':
        'Inizio',
    'Realm':
        'Realm',
    'Ping (ms)':
        'Ping (ms)',
    'Kills':
        'Uccisioni',
    'Normal':
        'Normale',
    'ja':
        'sì',
    'nein':
        'no',
    'CSV-Datei (Excel)':
        'File CSV (Excel)',
    'Textliste (eine Zeile je Runde)':
        'Elenco di testo (una riga per round)',
    '{n} Runden, {m} Spalten':
        '{n} round, {m} colonne',
    'Zeitangabe nicht lesbar: „{text}“ – Format TT.MM.JJJJ HH:MM.':
        "Impossibile leggere l'ora «{text}» – formato GG.MM.AAAA HH:MM.",
    'Nichts zu kopieren – keine Runde passt, oder keine Spalte gewählt.':
        'Niente da copiare – nessun round corrisponde, o nessuna colonna scelta.',
    'Nichts zu speichern – keine Runde passt, oder keine Spalte gewählt.':
        'Niente da salvare – nessun round corrisponde, o nessuna colonna scelta.',
    'In Zwischenablage kopieren':
        'Copia negli appunti',
    'Als Datei speichern …':
        'Salva come file …',
    'Schliessen':
        'Chiudi',
    '{n} Runden in die Zwischenablage kopiert.':
        '{n} round copiati negli appunti.',
    'Spalte „{name}“ mit ausgeben.':
        'Includi la colonna «{name}».',
    'Öffnet das Export-Fenster: Zeitraum (auch von–bis), Rolle, Killer, Map, Region, Spalten nach Wahl – als CSV für Excel oder als Textliste in die Zwischenablage. Die Filter der Statistik sind vorbelegt.':
        'Apre la finestra di esportazione: intervallo di tempo (anche da–a), ruolo, Killer, mappa, regione, colonne a scelta – come CSV per Excel o come elenco di testo negli appunti. I filtri delle statistiche sono preimpostati.',
    'Kopiert die Runden in der gewählten Form (CSV oder Textliste) in die Zwischenablage – zum Einfügen in Discord, Excel oder einen Editor.':
        'Copia i round nella forma scelta (CSV o elenco di testo) negli appunti – da incollare in Discord, Excel o un editor.',
    'Speichert die Runden als Datei: CSV (Semikolon, UTF-8 mit BOM – Excel öffnet sie direkt) oder Textliste (.txt).':
        'Salva i round come file: CSV (punto e virgola, UTF-8 con BOM – Excel lo apre direttamente) o elenco di testo (.txt).',
    'Schliesst das Fenster.':
        'Chiude la finestra.',
    'Aus: Custom Games (eigene Lobbys, Bots) bleiben draussen.':
        'Off: le partite personalizzate (lobby proprie, bot) restano fuori.',
    'Aus: Farming-Runden (Crossplay aus bzw. Farming-Region) bleiben draussen.':
        'Off: i round di farming (cross-play disattivato o la regione di farming) restano fuori.',
    'Eine Zeile je Runde, Spalten durch Semikolon getrennt, mit Kopfzeile.':
        "Una riga per round, colonne separate da punto e virgola, con una riga d'intestazione.",
    'Eine Zeile je Runde, die gewählten Spalten mit „ · “ getrennt, ohne Kopfzeile – zum Einfügen in einen Chat.':
        'Una riga per round, le colonne scelte separate da « · », senza intestazione – da incollare in una chat.',
    'Verbindungen':
        'Connessioni',
    'Ton':
        'Suono',
    'Aufräumen':
        'Pulizia',
    'Port':
        'Porta',
    'Passwort':
        'Password',
    'Verbindung testen':
        'Prova connessione',
    'Aufnahmeordner wählen …':
        'Scegli cartella registrazioni …',
    '(kein Ordner gewählt)':
        '(nessuna cartella scelta)',
    'Platz für Aufnahmen':
        'Spazio per le registrazioni',
    'Ganze Platte (Älteste weg, wenn sie voll wird)':
        'Intera unità (le più vecchie vengono eliminate quando si riempie)',
    'Vorlauf aus dem OBS-Wiederholungspuffer sichern':
        "Tieni un'introduzione dal buffer di replay di OBS",
    'Ordner für die Aufnahmen (z. B. auf der externen Platte)':
        "Cartella per le registrazioni (ad es. sull'unità esterna)",
    'Aufnahmeordner: {path}':
        'Cartella registrazioni: {path}',
    'Verbinde mit OBS …':
        'Connessione a OBS …',
    'Aufnahme: {text}':
        'Registrazione: {text}',
    'Aufnahme gespeichert: {file}':
        'Registrazione salvata: {file}',
    'Aufnahmen gelöscht (Platz): {n}':
        'Registrazioni eliminate (spazio): {n}',
    'OBS hat die Verbindung geschlossen':
        'OBS ha chiuso la connessione',
    'OBS antwortet nicht auf die Anfrage {kind}':
        'OBS non risponde alla richiesta {kind}',
    'OBS nicht erreichbar – läuft OBS, ist der WebSocket-Server an? ({error})':
        'OBS non raggiungibile – OBS è in esecuzione con il suo server WebSocket attivo? ({error})',
    'Keine Antwort von obs-websocket':
        'Nessuna risposta da obs-websocket',
    'Kein obs-websocket auf diesem Port':
        'Nessun obs-websocket su questa porta',
    'Falsche WebSocket-Antwort':
        'Risposta WebSocket errata',
    'Unerwartete Begrüssung von OBS':
        'Saluto inatteso da OBS',
    'Unerwartete Antwort von OBS':
        'Risposta inattesa da OBS',
    'OBS verlangt ein Passwort (OBS: Werkzeuge → WebSocket-Servereinstellungen)':
        'OBS richiede una password (OBS: Strumenti → Impostazioni server WebSocket)',
    'OBS hat die Anmeldung abgelehnt – Passwort falsch?':
        "OBS ha rifiutato l'accesso – password sbagliata?",
    'OBS {version} verbunden':
        'OBS {version} connesso',
    'nimmt gerade auf':
        'registrazione in corso',
    'bereit':
        'pronto',
    'Wiederholungspuffer läuft':
        'buffer di replay attivo',
    'Wiederholungspuffer aus (kein Vorlauf)':
        'buffer di replay disattivato (nessun pre-roll)',
    'Ordner: {folder}':
        'Cartella: {folder}',
    'Ordner/Laufwerk nicht gefunden':
        'cartella/unità non trovata',
    'Aufnahme-Laufwerk fast voll – Runde wird nicht aufgenommen':
        'Unità di registrazione quasi piena – il round non viene registrato',
    'OBS nimmt schon auf (von Hand?) – nichts gestartet':
        'OBS sta già registrando (a mano?) – nulla avviato',
    'Nimmt die Runde auf':
        'Registrazione del round',
    "Aufnahme liegt in OBS' eigenem Ordner: {path}":
        'La registrazione è nella cartella di OBS: {path}',
    'Gespeichert: {file}':
        'Salvata: {file}',
    'Das Programm startet die OBS-Aufnahme beim Map-Banner und stoppt sie beim erkannten Rundenende (obs-websocket, nur auf diesem PC). OBS muss laufen.':
        'Il programma avvia la registrazione di OBS al banner della mappa e la ferma alla fine del round rilevata (obs-websocket, solo su questo PC). OBS deve essere in esecuzione.',
    'Verbindet sich einmal mit OBS und zeigt Version, Aufnahmezustand, Wiederholungspuffer und ob der Aufnahmeordner erreichbar ist.':
        'Si connette una volta a OBS e mostra la sua versione, se sta registrando, il buffer di replay e se la cartella registrazioni è raggiungibile.',
    'Läuft in OBS der Wiederholungspuffer, wird er beim Map-Banner gespeichert – der Anfang (Spawn) fehlt dann nicht, aber die Datei enthält auch Lobby und Ladebildschirm. Seit 1.5.5 standardmässig aus (Wunsch des Nutzers: nur die Runde). Die Datei liegt als „(Vorlauf)“ neben der Runde.':
        "Se il buffer di replay di OBS è attivo, viene salvato al banner della mappa – così l'inizio (spawn) non manca, ma il file contiene anche la lobby e la schermata di caricamento. Disattivato per impostazione predefinita dalla 1.5.5 (desiderio dell'utente: solo il round). Il file sta accanto al round come «(Vorlauf)».",
    'Wiederholungspuffer mit DBD starten und stoppen':
        'Avvia e ferma il buffer di replay con DBD',
    'Nur das DBD-Fenster aufnehmen':
        'Registra solo la finestra di DBD',
    'Bildquelle {name} über {over} gelegt':
        'Fonte immagine {name} messa sopra {over}',
    'Bildquelle angelegt: {name} (Szene „{scene}“)':
        'Fonte immagine creata: {name} (scena «{scene}»)',
    'Bildquelle in der Szene „{scene}“ ausgeblendet: {name}':
        'Fonte immagine nascosta nella scena «{scene}»: {name}',
    'Bildquelle zur Szene „{scene}“ hinzugefügt: {name}':
        'Fonte immagine aggiunta alla scena «{scene}»: {name}',
    'Bildquelle in der Szene „{scene}“ wieder eingeblendet: {name}':
        'Fonte immagine mostrata di nuovo nella scena «{scene}»: {name}',
    'Bildquelle {name} zeigt jetzt {exe}':
        'La fonte immagine {name} ora mostra {exe}',
    'DBD-Fenster in OBS nicht eingerichtet: {error}':
        'Finestra di DBD non configurata in OBS: {error}',
    'OBS konnte den Wiederholungspuffer nicht starten (OBS meldet einen Fehler der Ausgabe, meist des Kodierers – Details im OBS-Log). Das Programm versucht es erst beim nächsten DBD-Start wieder; bis dahin keine Sofort-Clips (F8) und kein Vorlauf.':
        "OBS non è riuscito ad avviare il buffer di replay (OBS segnala un errore di uscita, per lo più l'encoder – dettagli nel log di OBS). Il programma riprova solo al prossimo avvio di DBD; fino ad allora niente clip istantanee (F8) né pre-roll.",
    "Das Programm legt in OBS eine Fensteraufnahme „Fog Scout – DBD-Fenster“ an (oben in der laufenden Szene, auf die Leinwand eingepasst) und stellt sie auf Steam, Epic oder Store um. Aufgenommen wird dann nur das Spiel – ohne Discord, Benachrichtigungen und ohne das Overlay dieses Programms. OBS nimmt dabei über Windows auf. Aus: die Quelle wird nur ausgeblendet, deine eigene Bildschirmaufnahme bleibt unangetastet.":
        "Il programma crea in OBS una cattura finestra «Fog Scout – DBD-Fenster» (in cima alla scena in onda, adattata alla tela) e la imposta su Steam, Epic o Store. Così viene registrato solo il gioco – senza Discord, notifiche e senza l'overlay di questo programma. Qui OBS cattura tramite Windows. Off: la fonte viene solo nascosta, la tua cattura schermo resta intatta.",
    'Das Programm startet den Wiederholungspuffer in OBS, sobald DBD läuft, und stoppt ihn, wenn DBD zu ist – so kostet er ausserhalb des Spiels nichts und du musst nicht daran denken.':
        'Il programma avvia il buffer di replay di OBS appena DBD è in esecuzione e lo ferma quando DBD viene chiuso – così fuori dal gioco non costa nulla e non devi pensarci.',
    'Nachlauf nach dem Rundenende':
        'Coda dopo la fine del round',
    'Overlay mit in die Aufnahme':
        'Overlay nella registrazione',
    'Die Fensteraufnahme enthält das Overlay dieses Programms nicht (eigene Fenster). Mit Häkchen schreibt das Programm das sichtbare Overlay – Karte, Infos, Systemwerte, Heute, Musik – als Bild in seinen Cache-Ordner und legt in OBS eine Bildquelle „Fog Scout – Overlay“ darauf an, genau dort, wo das Overlay über dem DBD-Fenster liegt. Nur zusammen mit „Nur das DBD-Fenster aufnehmen“; bei einer Bildschirmaufnahme ist das Overlay ohnehin im Bild. Aus: die Quelle wird nur ausgeblendet.':
        "La cattura finestra non contiene l'overlay di questo programma (finestre proprie). Se spuntato, il programma scrive l'overlay visibile – mappa, righe, valori di sistema, oggi, musica – come immagine nella sua cartella cache e crea su di essa in OBS una fonte immagine «Fog Scout – Overlay», esattamente dove l'overlay sta sopra la finestra di DBD. Solo insieme a «Registra solo la finestra di DBD»; una cattura schermo mostra comunque l'overlay. Off: la fonte viene solo nascosta.",
    'Overlay in OBS nicht eingerichtet: {error}':
        'Overlay non configurato in OBS: {error}',
    '{n} s':
        '{n} s',
    'keiner':
        'nessuno',
    'Aufnahme-Laufwerk nicht angeschlossen – die Runden werden nicht aufgenommen.':
        'Unità di registrazione non collegata – i round non vengono registrati.',
    'OBS läuft nicht – die Runden werden nicht aufgenommen. ({error})':
        'OBS non è in esecuzione – i round non vengono registrati. ({error})',
    'OBS bereit – Runden werden aufgenommen':
        'OBS pronto – i round vengono registrati',
    'Aufnahme sieht beschädigt aus ({why}): {file} – OBS-Einstellungen prüfen (Encoder, Platte).':
        'La registrazione sembra danneggiata ({why}): {file} – controlla le impostazioni di OBS (encoder, unità).',
    'Aufnahme':
        'Registrazione',
    'Vorlauf und Runde zu einer Datei zusammenfügen':
        'Unisci pre-roll e round in un file',
    'Nach der Runde hängt ffmpeg den Vorlauf vorne an die Aufnahme – ohne Neukodierung, in Sekunden. Seit 1.5.5 standardmässig aus: Am PC des Nutzers lief der Rundenteil der zusammengefügten Datei zu schnell. Klappt es nicht, bleiben beide Dateien liegen.':
        "Dopo il round ffmpeg mette il pre-roll davanti alla registrazione – senza ricodifica, pochi secondi di lavoro. Disattivato per impostazione predefinita dalla 1.5.5: sul PC dell'utente la parte del round del file unito veniva riprodotta troppo veloce. Se non riesce, restano entrambi i file.",
    'ffmpeg fehlt (Paket imageio-ffmpeg) – start.bat installiert es beim nächsten Start; bis dahin bleibt der Vorlauf eine eigene Datei.':
        'Manca ffmpeg (pacchetto imageio-ffmpeg) – start.bat lo installa al prossimo avvio; fino ad allora il pre-roll resta un file a sé.',
    'Gespeichert: {file} – Vorlauf nicht angefügt, liegt als eigene Datei daneben':
        'Salvata: {file} – pre-roll non unito, sta accanto come file a sé',
    'Clip-Marke setzen':
        'Imposta segno clip',
    'Clip-Marke {n} bei {pos} gesetzt.':
        'Segno clip {n} impostato a {pos}.',
    'Keine Aufnahme läuft – keine Clip-Marke gesetzt.':
        'Nessuna registrazione in corso – nessun segno clip impostato.',
    'Aufnahmen':
        'Registrazioni',
    'Aufnahmen einrichten …':
        'Configura registrazioni …',
    'Öffnet die Einstellungen für die Aufnahmen (Ordner, Verbindung).':
        'Apre le impostazioni delle registrazioni (cartella, connessione).',
    'Platte nicht angeschlossen':
        'unità non collegata',
    'kein Ordner gewählt':
        'nessuna cartella scelta',
    'Platz wird gemessen …':
        'misurazione spazio …',
    '{n} mit Marke':
        '{n} con un segno',
    'älteste {date}':
        'la più vecchia {date}',
    '{size} frei':
        '{size} liberi',
    '1 Aufnahme':
        '1 registrazione',
    '{n} Aufnahmen':
        '{n} registrazioni',
    'Abspielen':
        'Riproduci',
    'Alle Aufnahmen':
        'Tutte le registrazioni',
    'Aufnahme fehlt: {file}':
        'Registrazione mancante: {file}',
    'Aufnahme gelöscht: {file}':
        'Registrazione eliminata: {file}',
    'Aufnahme löschen':
        'Elimina registrazione',
    'Aufnahme nicht gelöscht ({error}): {file}':
        'Registrazione non eliminata ({error}): {file}',
    'Aufnahme wird behalten: {file}':
        'La registrazione viene conservata: {file}',
    'Aufnahme wird nicht mehr behalten: {file}':
        'La registrazione non viene più conservata: {file}',
    'Aufnahme-Laufwerk nicht angeschlossen.':
        'Unità di registrazione non collegata.',
    'Aufnahmeordner öffnen':
        'Apri cartella registrazioni',
    'Behalten':
        'Conserva',
    'Beschädigt':
        'Danneggiata',
    'Datei':
        'File',
    'Einschalten unter Einstellungen → Aufnahmen.':
        'Attivala in Impostazioni → Registrazioni.',
    'Im Explorer zeigen':
        'Mostra in Esplora file',
    'Keine Marken – F8 während der Runde setzt eine.':
        'Nessun segno – F8 durante il round ne imposta uno.',
    'Marken: {list}':
        'Segni: {list}',
    'Mit Marke':
        'Con un segno',
    'Nicht mehr behalten':
        'Non conservare più',
    'Noch kein Aufnahmeordner gewählt.':
        'Ancora nessuna cartella registrazioni scelta.',
    'fehlt':
        'mancante',
    '{file} von der Platte löschen?':
        "Eliminare {file} dall'unità?",
    'Spielt die markierte Aufnahme im Standard-Videoplayer ab.':
        'Riproduce la registrazione selezionata nel lettore video predefinito.',
    'Öffnet den Explorer mit der markierten Datei.':
        'Apre Esplora file con il file selezionato evidenziato.',
    'Eine behaltene Aufnahme wird nie fürs Aufräumen gelöscht, wenn die Platte Platz braucht. Nochmal drücken hebt es auf.':
        "Una registrazione conservata non viene mai eliminata dalla pulizia quando l'unità ha bisogno di spazio. Premi di nuovo per annullare.",
    'Löscht die markierte Aufnahme (und ihren Vorlauf) von der Platte – nach Rückfrage.':
        "Elimina la registrazione selezionata (e il suo pre-roll) dall'unità – dopo una conferma.",
    'Öffnet den Aufnahmeordner im Explorer.':
        'Apre la cartella registrazioni in Esplora file.',
    'Farming-Runden im Unterordner „Farming“ ablegen':
        'Metti i round di farming nella sottocartella «Farming»',
    'Runden, die das Programm als Farming erkennt (Crossplay aus oder die Farming-Region), landen im Unterordner „Farming“ des Aufnahmeordners statt zwischen den normalen Runden. Clips gehen immer in den Ordner „Clips“.':
        'I round che il programma riconosce come farming (cross-play disattivato o regione di farming) finiscono nella sottocartella «Farming» della cartella registrazioni invece che tra i round normali. Le clip vanno sempre nella cartella «Clips».',
    'Crossplay-Anzeige nicht lesbar – die Runde zählt nicht als Farming (Ausschnitt in debug/lobby).':
        'Indicatore cross-play non leggibile – il round non conta come farming (ritaglio in debug/lobby).',
    'Rolle für {n} Runden auf {role} geändert.':
        'Ruolo di {n} round cambiato in {role}.',
    '{n} Runden aus der Statistik löschen?':
        'Eliminare {n} round dalle statistiche?',
    '{n} Runden gelöscht.':
        '{n} round eliminati.',
    '{n} Runden zählen jetzt als Farming-Runden.':
        '{n} round ora contano come round di farming.',
    '{n} Runden zählen wieder als normale Runden.':
        '{n} round contano di nuovo come round normali.',
    'Clip bearbeiten …':
        'Modifica clip …',
    'Öffnet den Clip-Editor für die markierte Aufnahme: Vorschau, Zeitleiste mit Marken, Start/Ende setzen, Ausschnitt als MP4 in den Ordner „Clips“ speichern.':
        "Apre l'editor di clip per la registrazione selezionata: anteprima, timeline con segni, imposta inizio/fine, salva il taglio come MP4 nella cartella «Clips».",
    'Clip bearbeiten – {name}':
        'Modifica clip – {name}',
    "Schnell (die ganze Aufnahme ohne Neukodieren, Gekürztes wird genau geschnitten)": "Veloce (tutta la registrazione senza ricodifica, ciò che è accorciato viene tagliato con precisione)",
    'Genau (Bild neu kodiert, dauert etwas)':
        'Preciso (immagine ricodificata, richiede un momento)',
    '5 Sekunden vor (Shift+→)':
        '5 secondi avanti (Shift+→)',
    '5 Sekunden zurück (Shift+←)':
        '5 secondi indietro (Shift+←)',
    '▶ Abspielen':
        '▶ Riproduci',
    '⏸ Pause':
        '⏸ Pausa',
    'Abspielen / Pause (Leertaste)':
        'Riproduci / pausa (barra spaziatrice)',
    'Start setzen':
        'Imposta inizio',
    'Ende setzen':
        'Imposta fine',
    'Der Clip beginnt am Abspielkopf (Taste I).':
        'La clip inizia alla testina (tasto I).',
    'Der Clip endet am Abspielkopf (Taste O).':
        'La clip finisce alla testina (tasto O).',
    'Zur Marke ▸':
        'Al segno ▸',
    'Marken (F8)':
        'Segni (F8)',
    'Clip um Marke':
        'Clip intorno al segno',
    'Der Clip beginnt {before} s vor der markierten Marke (ohne Auswahl: der nächsten am Abspielkopf) und endet {after} s danach.':
        'La clip inizia {before} s prima del segno scelto (nessuno scelto: quello più vicino alla testina) e finisce {after} s dopo.',
    'Springt zur nächsten F8-Marke (Taste M).':
        'Salta al prossimo segno F8 (tasto M).',
    'Clip: {start} – {end} ({length} s)':
        'Clip: {start} – {end} ({length} s)',
    'Beim Abspielen den Ton der Aufnahme mitlaufen lassen (Windows).':
        "Riproduci l'audio della registrazione insieme all'anteprima (Windows).",
    'Ton im Clip':
        'Audio nella clip',
    'Abspielkopf hierher':
        'Testina qui',
    'Als Custom Game':
        'Come partita personalizzata',
    'Als Killer-Runde':
        'Come round da Killer',
    'Als Survivor-Runde':
        'Come round da Sopravvissuto',
    'Ausblenden':
        'Nascondi',
    'Bild':
        'Immagine',
    'Clip beginnt hier':
        'La clip inizia qui',
    'Clip endet hier':
        'La clip finisce qui',
    'Dunkle Fläche dahinter':
        'Area scura dietro',
    'Grösse zurücksetzen':
        'Ripristina dimensione',
    'Standbild gespeichert: {file}':
        'Fermo immagine salvato: {file}',
    'Standbild hier speichern':
        'Salva un fermo immagine qui',
    'Standbild nicht gespeichert.':
        'Fermo immagine non salvato.',
    '{n} Runden löschen':
        'Elimina {n} round',
    'Grosser Editor …':
        'Editor grande …',
    'Öffnet den Clip im eigenen Fenster – mit Zensieren, Lautstärke je Tonquelle und allen Tasten.':
        'Apre la clip in una finestra propria – con censura, un livello per ogni fonte audio e tutti i tasti.',
    'Discord-Sprachchat – OBS-Spur 3. Aus = der Clip hat keinen Discord-Ton.':
        'Chat vocale Discord – traccia OBS 3. Off = la clip non ha audio Discord.',
    'Dein Mikrofon – OBS-Spur 4 (nur, wenn es in OBS aufgenommen wird).':
        'Il tuo microfono – traccia OBS 4 (solo se OBS lo registra).',
    'Lautstärke dieser Quelle im Clip (100 % = wie aufgenommen).':
        'Livello di questa fonte nella clip (100 % = come registrato).',
    'Eine Tonspur – zum Mischen nimmt OBS mit Spur 1–4 auf (Einstellungen → Aufnahmen).':
        'Una sola traccia audio – per il mixaggio OBS registra con le tracce 1–4 (Impostazioni → Registrazioni).',
    'ohne Ton':
        'senza audio',
    'Ton neu gemischt':
        'audio rimixato',
    'Clip speichern':
        'Salva clip',
    'Schreibt den Ausschnitt als MP4 in den Ordner „Clips“ neben den Aufnahmen.':
        'Scrive il taglio come MP4 nella cartella «Clips» accanto alle registrazioni.',
    'Clips-Ordner öffnen':
        'Apri cartella clip',
    'Öffnet den Ordner „Clips“ im Explorer.':
        'Apre la cartella «Clips» in Esplora file.',
    'Datei nicht lesbar oder ffmpeg fehlt – keine Vorschau.':
        'File non leggibile o ffmpeg mancante – nessuna anteprima.',
    'Clips-Ordner nicht anlegbar: {error}':
        'Impossibile creare la cartella clip: {error}',
    'Schreibe {file} …':
        'Scrittura di {file} …',
    'Clip gespeichert: {file}':
        'Clip salvata: {file}',
    'Clip nicht gespeichert: {why}':
        'Clip non salvata: {why}',
    '(Sofort-Clip)':
        '(clip istantanea)',
    'Aufnahme schon am Ladebildschirm starten':
        'Avvia la registrazione alla schermata di caricamento',
    'Aufnahme-Laufwerk nicht angeschlossen':
        'Unità di registrazione non collegata',
    'Clip':
        'Clip',
    'DBD':
        'DBD',
    'Discord':
        'Discord',
    'F8 speichert die letzten Sekunden als Sofort-Clip':
        'F8 salva gli ultimi secondi come clip istantanea',
    'Kein Sofort-Clip: {why}':
        'Nessuna clip istantanea: {why}',
    'Ladebildschirm vorbei – das Match beginnt.':
        'Schermata di caricamento finita – la partita inizia.',
    'Mikrofon':
        'Microfono',
    'Spiel':
        'Gioco',
    'Nimmt auf – seit dem Ladebildschirm, wartet auf das Map-Banner':
        'Registrazione – dalla schermata di caricamento, in attesa del banner della mappa',
    'Nimmt die Runde auf (seit dem Ladebildschirm)':
        'Registrazione del round (dalla schermata di caricamento)',
    'OBS hat den Puffer nicht gespeichert':
        'OBS non ha salvato il buffer',
    'Sofort-Clip nicht geschnitten – der ganze Puffer ist behalten: {file}':
        "Clip istantanea non tagliata – l'intero buffer è stato conservato: {file}",
    'YouTube: ein ganzer Puffer geht nicht von selbst hoch, nur von Hand.':
        'YouTube: un buffer intero non viene caricato automaticamente, solo a mano.',
    'Clip nicht geschnitten':
        'Clip non tagliata',
    'Der ganze Puffer ist behalten: {file}':
        "L'intero buffer è stato conservato: {file}",
    'Sofort-Clip gespeichert ({n} s): {file}':
        'Clip istantanea salvata ({n} s): {file}',
    'Ton in OBS einstellen, sobald DBD startet:':
        "Imposta l'audio in OBS appena DBD si avvia:",
    'Ton in OBS nicht eingestellt: {error}':
        'Audio in OBS non impostato: {error}',
    'OBS bereit – Runden werden aufgenommen. {problem}':
        'OBS pronto – i round vengono registrati. {problem}',
    'Für die Tonmischung im Clip-Editor in OBS: Einstellungen → Ausgabe → Ausgabemodus „Erweitert“ → Reiter Aufnahme → Audiospur 1 bis 5 anhaken (1 alles, 2 Spiel, 3 Discord, 4 Mikrofon, 5 Hintergrund)':
        "Per il mix audio nell'editor di clip, in OBS: Impostazioni → Uscita → Modalità di uscita «Avanzata» → scheda Registrazione → spunta le tracce audio da 1 a 5 (1 tutto, 2 gioco, 3 Discord, 4 microfono, 5 sottofondo)",
    'Jede Tonquelle auf eine eigene OBS-Tonspur':
        'Ogni fonte audio su una propria traccia OBS',
    'Sofort-Clip (F8) mit Ton von:':
        'Clip istantanea (F8) con audio da:',
    'Wie bei Medal: Das Programm weist in OBS jede Tonquelle der Spur 1 (alles – spielt in jedem Player) und ihrer eigenen Spur zu: nur DBD 2, Discord 3, Mikrofon 4, alle anderen Tonquellen in OBS (z. B. Spotify, Browser) 5 = Hintergrund. Der Desktop-Ton von Windows enthält auch DBD und Discord und liegt deshalb nur auf Spur 1. Im Clip-Editor schaltest du jede Quelle an oder aus und regelst ihre Lautstärke; beim Speichern mischt ffmpeg sie zusammen. OBS schreibt die Spuren nur im Ausgabemodus „Erweitert“ mit Audiospur 1 bis 5 angehakt (MKV oder MP4, nicht FLV); das Programm prüft das beim DBD-Start und meldet es, ändert aber nichts am OBS-Profil. Aus = Spuren bleiben, wie sie in OBS stehen.':
        "Come Medal: il programma assegna ogni fonte audio in OBS alla traccia 1 (tutto – si riproduce in qualsiasi lettore) e a una traccia propria: solo DBD 2, Discord 3, microfono 4, ogni altra fonte audio in OBS (ad es. Spotify, browser) 5 = sottofondo. L'audio desktop di Windows contiene anche DBD e Discord e per questo sta solo sulla traccia 1. Nell'editor di clip attivi o disattivi ogni fonte e ne imposti il livello; ffmpeg le mixa al salvataggio. OBS scrive le tracce solo in modalità di uscita «Avanzata» con le tracce audio da 1 a 5 spuntate (MKV o MP4, non FLV); il programma lo controlla all'avvio di DBD e lo segnala, ma non cambia nulla nel profilo di OBS. Off = le tracce restano come impostate in OBS.",
    'Nur der Ton von DBD im Sofort-Clip.':
        "Solo l'audio di DBD nella clip istantanea.",
    'Ton von Discord (Sprachchat) in der Aufnahme bzw. im Sofort-Clip. Alle im Gespräch müssen mit der Aufnahme einverstanden sein.':
        'Audio di Discord (chat vocale) nella registrazione o nella clip istantanea. Tutti i partecipanti alla conversazione devono acconsentire alla registrazione.',
    'Dein Mikrofon – die Quelle „Mikrofon/AUX“ in OBS bzw. seine Spur im Sofort-Clip. Alle im Gespräch müssen mit der Aufnahme einverstanden sein.':
        'Il tuo microfono – la fonte «Mic/Aux» in OBS, o la sua traccia nella clip istantanea. Tutti i partecipanti alla conversazione devono acconsentire alla registrazione.',
    'Stimmen in der Aufnahme':
        'Voci nella registrazione',
    'In deinen Aufnahmen können auch andere zu hören sein – über Discord, das Mikrofon oder den Desktop-Ton. Sag ihnen bitte vorher Bescheid und nimm nur auf, wenn alle im Gespräch einverstanden sind; vielerorts ist das Pflicht. Das gilt auch für Sofort-Clips (F8) und Uploads zu YouTube.':
        "Nelle tue registrazioni si possono sentire anche altre persone – tramite Discord, il microfono o l'audio del desktop. Avvisale prima e registra solo se tutti nella conversazione sono d'accordo; in molti Paesi è obbligatorio. Vale anche per le clip istantanee (F8) e i caricamenti su YouTube.",
    'Discord wieder entfernen: Schreibt OBS jede Tonquelle auf eine eigene Spur, schaltest du Discord im Clip-Editor aus und speicherst neu – die neue Datei ist dann ohne Discord. Die Aufnahme und der Sofort-Clip selbst behalten den Ton. Was davon zu YouTube geht, steht unter Einstellungen → Verbindungen → YouTube.':
        'Togliere di nuovo Discord: se OBS scrive ogni fonte audio su una propria traccia, disattiva Discord nell\'editor di clip e salva di nuovo – il nuovo file è senza Discord. La registrazione e la clip istantanea stesse mantengono l\'audio. Che cosa va su YouTube si imposta in Impostazioni → Connessioni → YouTube.',
    'Ändern: Einstellungen → Aufnahmen.':
        'Per cambiare: Impostazioni → Registrazioni.',
    'Nur den hörbaren Ton hochladen':
        'Carica solo l\'audio udibile',
    'Alle im Gespräch müssen mit der Aufnahme einverstanden sein – hochgeladen wird höchstens eine Tonspur. Discord und Mikrofon sind darin, wenn sie für den Clip gewählt waren, bei Runden für Sofort-Clips.':
        'Tutti i partecipanti alla conversazione devono acconsentire alla registrazione – viene caricata al massimo una traccia audio. Discord e microfono sono inclusi se erano scelti per la clip, per i round se sono scelti per le clip istantanee.',
    'für den Ton ist keine Quelle gewählt (Einstellungen → Aufnahmen → „Sofort-Clip (F8) mit Ton von“)':
        'non è scelta nessuna fonte per l\'audio (Impostazioni → Registrazioni → «Clip istantanea (F8) con audio da»)',
    'bei diesem Clip ist nicht sicher, dass seine erste Tonspur nur die gewählten Quellen enthält. Ohne das Häkchen „Nur den hörbaren Ton hochladen“ geht er mit allen Tonspuren hoch':
        'non è certo che la prima traccia audio di questa clip contenga solo le fonti scelte. Senza la spunta su «Carica solo l\'audio udibile» viene caricata con tutte le tracce audio',
    'die gewählten Tonquellen lassen sich in dieser Aufnahme nicht trennen. Ohne das Häkchen „Nur den hörbaren Ton hochladen“ geht sie mit allen Tonspuren hoch':
        'le fonti audio scelte non si possono separare in questa registrazione. Senza la spunta su «Carica solo l\'audio udibile» viene caricata con tutte le tracce audio',
    'ffmpeg fehlt':
        'ffmpeg non è presente',
    'die Datei lässt sich nicht lesen':
        'il file non si può leggere',
    'die Kopie mit nur einer Tonspur ist nicht gelungen':
        'la copia con una sola traccia audio non è riuscita',
    'der Ordner für die Kopie ist nicht benutzbar':
        'la cartella per la copia non è utilizzabile',
    'zu wenig Platz auf {drive} für die Kopie mit nur einer Tonspur':
        'spazio insufficiente su {drive} per la copia con una sola traccia audio',
    'YouTube: bereitet den Upload vor (nur eine Tonspur)':
        'YouTube: prepara il caricamento (una sola traccia audio)',
    'Alle im Gespräch müssen mit der Aufnahme einverstanden sein – hochgeladen wird die Datei mit all ihren Tonspuren, auch Discord und Mikrofon.':
        'Tutti i partecipanti alla conversazione devono acconsentire alla registrazione – il file viene caricato con tutte le sue tracce audio, anche Discord e microfono.',
    'Hintergrund':
        'Sottofondo',
    'Andere Programme mit eigener Tonquelle in OBS (z. B. Spotify, Browser) – OBS-Spur 5. Der Desktop-Ton von Windows enthält auch DBD und Discord und liegt nur auf Spur 1.':
        "Altri programmi con una propria fonte audio in OBS (ad es. Spotify, browser) – traccia OBS 5. L'audio desktop di Windows contiene anche DBD e Discord e sta solo sulla traccia 1.",
    'Andere Programme mit eigener Tonquelle in OBS (z. B. Spotify, Browser) im Sofort-Clip – OBS-Spur 5.':
        'Altri programmi con una propria fonte audio in OBS (ad es. Spotify, browser) nella clip istantanea – traccia OBS 5.',
    'Tonquelle angelegt: {name}':
        'Fonte audio creata: {name}',
    'Farming-Aufnahmen löschen nach':
        'Elimina le registrazioni di farming dopo',
    'nie':
        'mai',
    '{n} Tagen':
        '{n} giorni',
    'Alte Farming-Aufnahmen gelöscht (älter als {days} Tage): {n}':
        'Vecchie registrazioni di farming eliminate (più vecchie di {days} giorni): {n}',
    '{name} – keine Quelle':
        '{name} – nessuna fonte',
    '{name} – in OBS aus':
        '{name} – disattivata in OBS',
    'In OBS gab es bei dieser Aufnahme keine Hintergrund-Quelle. Für Spotify, Browser & Co. in OBS je Programm eine Anwendungs-Audioaufnahme anlegen – das Programm legt sie auf Spur 5.':
        'OBS non aveva una fonte di sottofondo per questa registrazione. Per Spotify, il browser e simili aggiungi in OBS una cattura audio applicazione per programma – il programma la mette sulla traccia 5.',
    'Diese Tonquelle war bei der Aufnahme unter Einstellungen → Aufnahmen ausgeschaltet.':
        'Questa fonte audio era disattivata in Impostazioni → Registrazioni quando è stata fatta la registrazione.',
    'Tonquelle {name} hört jetzt auf {exe}':
        'La fonte audio {name} ora ascolta {exe}',
    'Auf Spur 5 (Hintergrund) statt bei Spiel/Discord/Mikrofon: {names}':
        'Sulla traccia 5 (sottofondo) invece che con gioco/Discord/microfono: {names}',
    'Auf Spur {n} ist in der ganzen Aufnahme nichts zu hören.':
        'Sulla traccia {n} non si sente nulla in tutta la registrazione.',
    'Tonquelle zur Szene „{scene}“ hinzugefügt: {name}':
        'Fonte audio aggiunta alla scena «{scene}»: {name}',
    'Tonquelle in der Szene „{scene}“ wieder eingeblendet: {name}':
        'Fonte audio mostrata di nuovo nella scena «{scene}»: {name}',
    '{name} (Spur {n})':
        '{name} (traccia {n})',
    'Still in dieser Aufnahme: {names} – OBS hat dort nichts aufgenommen. In OBS prüfen: Quelle in der Szene der Aufnahme, nicht stumm, Spur angehakt.':
        'Muto in questa registrazione: {names} – OBS non ha registrato nulla lì. Controlla in OBS: fonte nella scena registrata, non silenziata, traccia spuntata.',
    '{name} – still':
        '{name} – muto',
    'Nur der Ton von Dead by Daylight – OBS-Spur 2.':
        "Solo l'audio di Dead by Daylight – traccia OBS 2.",
    'Match nicht gestartet':
        'Partita non iniziata',
    'Unbekannte Map':
        'Mappa sconosciuta',
    'Wiederholungspuffer in OBS läuft nicht':
        'Il buffer di replay di OBS non è attivo',
    'Übriger Desktop-Ton':
        'Altro audio desktop',
    'F8 sichert den Wiederholungspuffer von OBS und legt die letzten Sekunden als MP4 in den Ordner „Clips“ – Bild ohne Neukodierung, in Sekunden. Spur 1 ist die unten gewählte Tonmischung (spielt überall), dahinter liegen die Einzelspuren des Puffers für den Clip-Editor. Der Wiederholungspuffer muss in OBS eingerichtet sein. Die Marke in der Rundenaufnahme setzt F8 weiterhin.':
        "F8 salva il buffer di replay di OBS e mette i suoi ultimi secondi come MP4 nella cartella «Clips» – immagine senza ricodifica, pochi secondi di lavoro. La traccia 1 è il mix audio scelto sotto (si riproduce ovunque), dietro ci sono le tracce del buffer per l'editor di clip. Il buffer di replay va configurato in OBS. F8 imposta comunque il segno nella registrazione del round.",
    'Das Programm legt in der aktuellen OBS-Szene je eine Anwendungs-Audioaufnahme für DBD und Discord an (einmalig) und schaltet die Tonquellen wie gewählt stumm oder laut – beim Start von DBD und bei jeder Änderung hier, auch mitten in der Runde. Aufnehmen tut OBS, das Programm fasst DBD nicht an. Braucht OBS 28 oder neuer.':
        "Il programma crea nella scena OBS attuale una cattura audio applicazione ciascuna per DBD e Discord (una volta) e silenzia o riattiva le fonti audio come scelto – all'avvio di DBD e a ogni modifica qui, anche a metà round. La cattura la fa OBS, il programma non tocca DBD. Richiede OBS 28 o più recente.",
    'Ton des Spiels in der Aufnahme.':
        "L'audio del gioco nella registrazione.",
    'Alles, was am PC zu hören ist (Musik, Browser, Systemtöne, auch Discord) – die Quelle „Desktop-Audio“ in OBS. Alle im Gespräch müssen mit der Aufnahme einverstanden sein.':
        'Tutto ciò che senti sul PC (musica, browser, suoni di sistema, anche Discord) – la fonte «Audio desktop» di OBS. Tutti i partecipanti alla conversazione devono acconsentire alla registrazione.',
    'Als Farming markieren':
        'Segna come farming',
    'Grund':
        'Motivo',
    'Ist Farming':
        'È farming',
    'Kein Farming':
        'Non è farming',
    'Alle als Farming':
        'Tutti come farming',
    'Alle ignorieren':
        'Ignora tutti',
    'Custom Game, laut Stats-Seite öffentlich':
        'Partita personalizzata, pubblica sulla pagina statistiche',
    'kurze Serie, gleicher Gegner':
        'partita breve, stesso avversario',
    '{n} Runden bleiben normale Runden (kein Farming).':
        '{n} round restano round normali (non farming).',
    'Markiert alle Runden der Liste als Farming-Runden (mit Rückfrage) – wie „Ist Farming“ für jede.':
        "Segna ogni round dell'elenco come round di farming (prima chiede) – come «È farming» per ciascuno.",
    'Keine der Runden der Liste mehr vorschlagen – sie bleiben, wie sie sind.':
        "Non suggerire mai più alcun round dell'elenco – restano come sono.",
    'Die markierten Runden der Liste sind Farming-Runden (und kein Custom Game mehr); ihre Aufnahmen wandern in den Ordner „Farming“. Zurück: „Farming an/aus“ unter „Letzte Runden“.':
        "I round selezionati dell'elenco sono round di farming (e non più partite personalizzate); le loro registrazioni vanno nella cartella «Farming». Per tornare indietro: «Farming on/off» in «Ultimi round».",
    'Die markierten Runden der Liste sind normale Runden – sie bleiben, wie sie sind, und werden nie wieder vorgeschlagen.':
        "I round selezionati dell'elenco sono round normali – restano come sono e non vengono mai più suggeriti.",
    'Discord: ohne Nitro 10 MB, Nitro Basic 50 MB, Nitro 500 MB.':
        'Discord: 10 MB senza Nitro, Nitro Basic 50 MB, Nitro 500 MB.',
    'Format':
        'Formato',
    'Für Discord (passt unter die Zielgrösse)':
        'Per Discord (sta sotto la dimensione obiettivo)',
    'Gespeichert: {file} ({mb} MB)':
        'Salvata: {file} ({mb} MB)',
    'Ignorieren':
        'Ignora',
    'Runden nicht geändert: {error}':
        'Round non modificati: {error}',
    'Spielt genau den Ausschnitt ab und springt danach an seinen Anfang zurück.':
        'Riproduce esattamente la clip e poi torna al suo inizio.',
    'Zeigt den zuletzt gespeicherten Clip im Explorer.':
        "Mostra in Esplora file l'ultima clip salvata.",
    '{n} Runden als Farming markiert.':
        '{n} round segnati come farming.',
    '{n} Runden als Farming-Runden markieren?':
        'Segnare {n} round come round di farming?',
    '{n} Runden sehen nach Farming aus: {reasons}. Zuletzt: {map}, {when}.':
        '{n} round sembrano farming: {reasons}. Il più recente: {map}, {when}.',
    '{n} als Custom Game gespeichert, laut Stats-Seite aber öffentliche Matches (vor 1.5.5 so erkannt)':
        '{n} salvati come partite personalizzate ma partite pubbliche sulla pagina statistiche (letti così prima della 1.5.5)',
    '{n} kurze Runden (bis {min} min) hintereinander gegen denselben Charakter':
        '{n} round brevi (fino a {min} min) di fila contro lo stesso personaggio',
    '{n} mit allen vier Punktekategorien voll':
        '{n} con tutte e quattro le categorie di punti piene',
    'alle vier Punktekategorien voll':
        'tutte e quattro le categorie di punti piene',
    'Farming?':
        'Farming?',
    'Runden sehen nach Farming aus':
        'round sembrano farming',
    'Farming prüfen …':
        'Controlla farming …',
    'Öffnet die Statistik-Übersicht mit der Zeile, die sagt, warum diese Runden nach Farming aussehen – dort markieren oder ignorieren.':
        'Apre la panoramica delle statistiche con la riga che spiega perché questi round sembrano farming – segnali o ignorali lì.',
    'etwa {mb} MB':
        'circa {mb} MB',
    'wird {h}p {fps} fps, ≈ {kbps} kbit/s, unter {mb} MB':
        'diventa {h}p {fps} fps, ≈ {kbps} kbit/s, sotto {mb} MB',
    '≤ {n} MB':
        '≤ {n} MB',
    '▶ Clip ansehen':
        '▶ Guarda clip',
    'Markiert alle genannten Runden als Farming-Runden (und nicht mehr als Custom Game); ihre Aufnahmen wandern in den Ordner „Farming“. Einzeln zurück: „Farming an/aus“ unter „Letzte Runden“.':
        'Segna tutti questi round come round di farming (non più partite personalizzate); le loro registrazioni vanno nella cartella «Farming». Per tornare indietro uno alla volta: «Farming on/off» in «Ultimi round».',
    'Diese Runden nicht mehr vorschlagen – sie bleiben, wie sie sind.':
        'Non suggerire più questi round – restano come sono.',
    'Alle':
        'Tutti',
    'BP/h':
        'BP/h',
    'BP/h mit Wartezeit':
        'BP/h con attesa',
    'Bloodpoints':
        'Punti Sangue',
    'Bloodpoints laut Stats-Seite. BP/h = je Stunde im Match; mit Wartezeit = je Stunde aus Match und Suche zusammen. Was das Farmen allein bringt, steht im Reiter „Farming“; „Farming ausblenden“ rechnet hier ohne Farming-Runden.':
        "Punti Sangue dalla pagina statistiche. BP/h = all'ora di partita; con attesa = all'ora di partita e ricerca insieme. Quanto rende il solo farming è nella scheda «Farming»; «Nascondi farming» esclude qui i round di farming.",
    'Bloodpoints pro Stunde':
        "Punti Sangue all'ora",
    'Summe':
        'Totale',
    'mit Wartezeit {bp}':
        'con attesa {bp}',
    'Rekorde':
        'Record',
    'Serien zählen Runden mit Ergebnis laut Stats-Seite in zeitlicher Reihenfolge – „aktuell“ ist die Serie der neuesten Runden der Auswahl. Beste Woche ab {n} Runden mit Ergebnis. Eine Sitzung endet nach 45 Minuten ohne Runde.':
        'Le serie contano i round con un risultato dalla pagina statistiche in ordine di tempo – «attuale» è la serie dei round più recenti della selezione. Settimana migliore da {n} round con un risultato. Una sessione finisce dopo 45 minuti senza round.',
    'Noch keine Runden in dieser Auswahl.':
        'Ancora nessun round in questa selezione.',
    'aktuell {n}':
        'attuale {n}',
    'zuletzt {date}':
        'ultima {date}',
    'Ø {kills} Kills · {n} Runden als {killer}':
        'Ø {kills} uccisioni · {n} round come {killer}',
    '{share} entkommen · {n} Runden gegen {killer}':
        '{share} fughe · {n} round contro {killer}',
    'Entkommen-Serie {n}':
        'Serie di fughe {n}',
    'Entkommen-Serie':
        'Serie di fughe',
    'Beste Woche als Killer':
        'Settimana migliore da Killer',
    'ab {date} · {n} Runden':
        'dal {date} · {n} round',
    'ab {n} Killer-Runden in einer Woche':
        'da {n} round da Killer in una settimana',
    'Beste Woche als Survivor':
        'Settimana migliore da Sopravvissuto',
    'ab {n} Survivor-Runden in einer Woche':
        'da {n} round da Sopravvissuto in una settimana',
    'Meiste Runden an einem Tag':
        'Più round in un giorno',
    'Längste Sitzung':
        'Sessione più lunga',
    'Längste Runde':
        'Round più lungo',
    'Auch Lobby, Suche und Menü anzeigen':
        'Mostra anche lobby, ricerca e menu',
    'In der Lobby':
        'Nella lobby',
    'Aus = der Status erscheint nur während einer Runde; sonst auch „Sucht ein Match“, „In der Lobby“ und „Im Menü“, solange DBD läuft.':
        'Off = lo stato compare solo durante un round; altrimenti anche «Cerca una partita», «Nella lobby» e «Nel menu» mentre DBD è in esecuzione.',
    'Ø pro Runde':
        'Ø per round',
    'BP/h im Match':
        'BP/h in partita',
    'Spielzeit laut Stats-Seite':
        'tempo di gioco dalla pagina statistiche',
    'Match und Suche zusammen':
        'partita e ricerca insieme',
    'Beste Runde':
        'Round migliore',
    'Ø BP als Killer':
        'Ø BP da Killer',
    'Ø BP als Survivor':
        'Ø BP da Sopravvissuto',
    '{when}: Ø {bp} BP · {n} Runden · Summe {sum}':
        '{when}: Ø {bp} BP · {n} round · totale {sum}',
    'Ø Bloodpoints pro Runde {per}':
        'Ø Punti Sangue per round {per}',
    'Keine Runden mit Bloodpoints in dieser Auswahl.':
        'Nessun round con Punti Sangue in questa selezione.',
    'Verpixelt':
        'Pixelato',
    'Verwischt':
        'Sfocato',
    'Schwarz':
        'Nero',
    'Zensieren':
        'Censura',
    'Beim Speichern anwenden':
        'Applica al salvataggio',
    'Die Kästen werden im gespeicherten Clip unkenntlich gemacht (dafür wird das Bild neu kodiert, auch im Format „Schnell“).':
        "I riquadri vengono nascosti nella clip salvata (per questo l'immagine viene ricodificata, anche nel formato «Veloce»).",
    'Kasten zeichnen':
        'Disegna riquadro',
    'Im Bild einen Bereich aufziehen; Kästen lassen sich verschieben und am Rand grösser oder kleiner ziehen. Nochmal drücken beendet das Werkzeug.':
        "Trascina un'area sull'immagine; i riquadri si possono spostare e ridimensionare trascinando il bordo. Premi di nuovo per terminare lo strumento.",
    'Namen links unten':
        'Nomi in basso a sinistra',
    'Setzt einen Kasten dorthin, wo DBD die Namen der Survivor zeigt (links unten im Spielbild) – bei Bedarf verschieben.':
        "Mette un riquadro dove DBD mostra i nomi dei Sopravvissuti (in basso a sinistra nell'immagine di gioco) – spostalo se serve.",
    'Kasten entfernen':
        'Rimuovi riquadro',
    'Entfernt den markierten Kasten (Taste Entf).':
        'Rimuove il riquadro selezionato (tasto Canc).',
    'Alle entfernen':
        'Rimuovi tutti',
    'Noch kein Kasten. „Namen“ setzt einen auf die Survivor-Namen, „Kasten zeichnen“ lässt dich einen aufziehen.':
        'Ancora nessun riquadro. «Nomi» ne mette uno sui nomi dei Sopravvissuti, «Disegna riquadro» ti fa trascinarne uno.',
    '{n} Kasten/Kästen – ziehen = verschieben, Rand ziehen = Grösse, Klick = markieren.':
        '{n} riquadri – trascina = sposta, trascina il bordo = dimensione, clic = seleziona.',
    '{n} Kasten/Kästen gemerkt – sie gelten auch für den nächsten Clip.':
        '{n} riquadri memorizzati – valgono anche per la prossima clip.',
    'mit Zensur neu kodiert (wie „Genau“)':
        'ricodificata per la censura (come «Preciso»)',
    'Retusche (aus der Umgebung übermalt)':
        'Ritocco (coperto con i dintorni)',
    'Spotify':
        'Spotify',
    '„Als nächstes“ aus Spotify in der Musikkarte zeigen':
        'Mostra «Prossimi brani» di Spotify sulla scheda musicale',
    'Client-ID':
        'ID client',
    'Developer-Dashboard öffnen':
        'Apri dashboard sviluppatori',
    'Mit Spotify verbinden':
        'Connetti a Spotify',
    'Spotify-Verbindung trennen':
        'Disconnetti Spotify',
    'Spotify: öffne die Anmeldung im Browser …':
        "Spotify: apertura dell'accesso nel browser …",
    'YouTube':
        'YouTube',
    'Privat':
        'Privato',
    'Nicht gelistet':
        'Non in elenco',
    'Öffentlich':
        'Pubblico',
    'Client-Secret':
        'Segreto client',
    'Sichtbarkeit':
        'Visibilità',
    'Clips automatisch auf YouTube hochladen':
        'Carica clip su YouTube automaticamente',
    'Google Cloud Console öffnen':
        'Apri console Google Cloud',
    'Client-Datei laden …':
        'Carica file client …',
    'Client-Datei laden':
        'Carica file client',
    'Client-Datei von Google laden':
        'Carica il file client di Google',
    'Das ist keine Client-Datei von Google ({error}).':
        'Questo non è un file client di Google ({error}).',
    'YouTube: Client-ID und Client-Secret aus {file} übernommen – jetzt „Mit YouTube verbinden“ klicken.':
        'YouTube: client ID e client secret presi da {file} – ora fai clic su «Connetti a YouTube».',
    'YouTube: Client-Daten aus {file} übernommen.':
        'YouTube: dati client presi da {file}.',
    'Datei zu gross':
        'file troppo grande',
    'nicht lesbar: {error}':
        'non leggibile: {error}',
    'kein JSON: {error}':
        'non è JSON: {error}',
    'kein JSON-Objekt':
        'non è un oggetto JSON',
    'OAuth-Client vom Typ „Webanwendung“ – in der Cloud Console einen vom Typ „Desktop-App“ anlegen':
        'Client OAuth di tipo «Applicazione web» – creane uno di tipo «App desktop» nella console Cloud',
    'kein Abschnitt „installed“':
        'nessuna sezione «installed»',
    'Client-ID fehlt oder endet nicht auf .apps.googleusercontent.com':
        'client ID mancante o non termina con .apps.googleusercontent.com',
    'Client-Secret fehlt':
        'client secret mancante',
    'Mit YouTube verbinden':
        'Connetti a YouTube',
    '{n} warten, bis ihr Aufnahmeordner wieder gewählt ist':
        '{n} in attesa che la loro cartella registrazioni venga scelta di nuovo',
    'Uploads anderer Ordner herausnehmen …':
        'Togli i caricamenti di altre cartelle …',
    'Diese Uploads gehören zu einem anderen Aufnahmeordner und warten, bis er wieder gewählt ist. Nimmt sie nach einer Rückfrage alle aus der Warteschlange; die Dateien selbst bleiben.':
        "Questi caricamenti appartengono a un'altra cartella registrazioni e aspettano che venga scelta di nuovo. Li toglie tutti dalla coda dopo una domanda; i file restano.",
    'Uploads anderer Ordner':
        'Caricamenti di altre cartelle',
    '{n} Uploads warten, bis ihr Aufnahmeordner wieder gewählt ist.\n\nAlle aus der Warteschlange nehmen? Die Dateien selbst bleiben, wo sie sind.':
        '{n} caricamenti aspettano che la loro cartella registrazioni venga scelta di nuovo.\n\nToglierli tutti dalla coda? I file restano dove sono.',
    'Herausnehmen':
        'Togli',
    'YouTube: {n} Uploads anderer Ordner aus der Warteschlange genommen.':
        'YouTube: {n} caricamenti di altre cartelle tolti dalla coda.',
    'YouTube: Das ist noch nicht gespeichert. Endet Fog Scout vorher, stehen sie beim nächsten Start wieder in der Warteschlange.':
        'YouTube: non è ancora salvato. Se Fog Scout termina prima, al prossimo avvio saranno di nuovo in coda.',
    'dieselbe Datei wartet schon, aus einem anderen Aufnahmeordner':
        "lo stesso file è già in attesa, da un'altra cartella registrazioni",
    'YouTube-Verbindung trennen':
        'Disconnetti YouTube',
    'Auf YouTube hochladen':
        'Carica su YouTube',
    'YouTube-Link kopieren':
        'Copia link YouTube',
    'Auf YouTube öffnen':
        'Apri su YouTube',
    'YouTube: Client-ID (…apps.googleusercontent.com) und Client-Secret eintragen.':
        'YouTube: inserisci il client ID (…apps.googleusercontent.com) e il client secret.',
    'YouTube: öffne die Anmeldung im Browser …':
        "YouTube: apertura dell'accesso nel browser …",
    'Hochgeladen: {file}':
        'Caricato: {file}',
    'YouTube: nicht hochgeladen – {file}: {why}':
        'YouTube: non caricato – {file}: {why}',
    'YouTube: in die Warteschlange – {file}':
        'YouTube: in coda – {file}',
    'YouTube-Link kopiert.':
        'Link YouTube copiato.',
    'Clip: {what}':
        'Clip: {what}',
    'Dauer {d}':
        'Durata {d}',
    'Aufgenommen mit Fog Scout':
        'Registrato con Fog Scout',
    'keine Upload-Sitzung erhalten':
        'nessuna sessione di caricamento ricevuta',
    'Antwort ohne Video-ID':
        'risposta senza ID video',
    'nicht angemeldet':
        'non connesso',
    'Datei nicht gefunden':
        'file non trovato',
    'Aufnahmeordner nicht da':
        'cartella registrazioni non presente',
    'YouTube: aus':
        'YouTube: disattivato',
    'YouTube: nicht verbunden – „Mit YouTube verbinden“ klicken.':
        'YouTube: non connesso – fai clic su «Connetti a YouTube».',
    'Mit YouTube verbunden – du kannst dieses Fenster schliessen.':
        'Connesso a YouTube – puoi chiudere questa finestra.',
    'Google hat die Anmeldung abgelehnt – du kannst dieses Fenster schliessen.':
        "Google ha rifiutato l'accesso – puoi chiudere questa finestra.",
    'YouTube: Anmeldung nicht möglich – {error}':
        'YouTube: accesso non possibile – {error}',
    'YouTube: Browser nicht geöffnet – {error}':
        'YouTube: browser non aperto – {error}',
    'YouTube: Anmeldung abgelehnt ({error})':
        'YouTube: accesso rifiutato ({error})',
    'YouTube: Google gab kein dauerhaftes Token – in der Cloud Console den OAuth-Client als „Desktop“ anlegen und den Zustimmungsbildschirm veröffentlichen.':
        'YouTube: Google non ha fornito un token duraturo – crea il client OAuth come «App desktop» nella console Cloud e pubblica la schermata di consenso.',
    'YouTube: verbunden':
        'YouTube: connesso',
    'YouTube: Anmeldung abgelaufen – noch einmal „Mit YouTube verbinden“ klicken.':
        'YouTube: accesso scaduto – fai clic ancora una volta su «Connetti a YouTube».',
    'YouTube: {n} in der Warteschlange – wartet, bis Lobby und Runde vorbei sind':
        'YouTube: {n} in coda – in attesa che lobby e round siano finiti',
    'YouTube: {n} in der Warteschlange – dein Kanal hat sein Tageslimit für Uploads erreicht, neuer Versuch ab {when}':
        'YouTube: {n} in coda – il tuo canale ha raggiunto il limite giornaliero di caricamenti, nuovo tentativo alle {when}',
    'YouTube: {n} in der Warteschlange – Tageskontingent aufgebraucht, weiter ab {when}':
        'YouTube: {n} in coda – quota giornaliera esaurita, continua alle {when}',
    'YouTube: lädt hoch ({pct} %)':
        'YouTube: caricamento ({pct} %)',
    'YouTube: hochgeladen':
        'YouTube: caricato',
    'YouTube: hochgeladen, aber nicht in die Playlist – {why}':
        'YouTube: caricato, ma non nella playlist – {why}',
    'YouTube: nicht hochgeladen – {why}':
        'YouTube: non caricato – {why}',
    'YouTube: hochgeladen – {file}':
        'YouTube: caricato – {file}',
    'YouTube: {error} – neuer Versuch in {s} s':
        'YouTube: {error} – nuovo tentativo tra {s} s',
    'YouTube: {n} in der Warteschlange – {why}':
        'YouTube: {n} in coda – {why}',
    'Uploads in Playlists einsortieren':
        'Ordina i caricamenti in playlist',
    'Playlists laden':
        'Carica playlist',
    'Clips in':
        'Clip in',
    'Runden in':
        'Round in',
    'YouTube: lade Playlists …':
        'YouTube: caricamento playlist …',
    'YouTube: zuerst „Uploads in Playlists einsortieren“ anhaken.':
        'YouTube: spunta prima «Ordina i caricamenti in playlist».',
    'YouTube: {n} Playlists geladen – im Kasten auswählen':
        'YouTube: {n} playlist caricate – sceglile nella casella',
    'YouTube: keine Playlists auf dem Kanal – zuerst auf YouTube eine anlegen':
        'YouTube: nessuna playlist sul canale – creane prima una su YouTube',
    'YouTube: Playlists nicht geladen – {why}':
        'YouTube: playlist non caricate – {why}',
    'YouTube: {file} in die Playlist einsortiert':
        'YouTube: {file} inserito nella playlist',
    'YouTube: {file} hochgeladen, aber nicht in die Playlist – {why}':
        'YouTube: {file} caricato, ma non nella playlist – {why}',
    'Berechtigung fehlt – noch einmal „Mit YouTube verbinden“ klicken':
        'permesso mancante – fai clic ancora una volta su «Connetti a YouTube»',
    'YouTube: verbunden – für Playlists einmal neu „Mit YouTube verbinden“ klicken.':
        'YouTube: connesso – per le playlist fai clic ancora una volta su «Connetti a YouTube».',
    'Nach dem Upload kommt jedes Video in die gewählte Playlist – für Clips und Runden getrennt wählbar, beide dürfen dieselbe sein. Braucht bei Google die Berechtigung „YouTube-Konto verwalten“ statt nur „Videos hochladen“: nach dem Anhaken einmal neu „Mit YouTube verbinden“. Das Programm nutzt davon nur Playlists auflisten und Video einsortieren.':
        'Dopo il caricamento ogni video va nella playlist scelta – separatamente per clip e round, possono anche essere la stessa. Richiede il permesso di Google «Gestire il tuo account YouTube» invece del solo «Caricare video»: dopo averla spuntata, fai clic ancora una volta su «Connetti a YouTube». Il programma lo usa solo per elencare le playlist e inserirvi un video.',
    'Holt die Liste deiner Playlists von YouTube (1 Einheit) in die beiden Auswahlfelder. Neue Playlists legst du auf YouTube an und lädst die Liste danach neu.':
        "Recupera da YouTube l'elenco delle tue playlist (1 unità) nelle due scelte. Le nuove playlist le crei su YouTube, poi carichi di nuovo l'elenco.",
    'YouTube: Fehler – {error}':
        'YouTube: errore – {error}',
    'Jeder neue Clip (F8 und aus dem Editor) kommt in die Warteschlange und geht auf deinen Kanal, sobald du weder in einer Lobby noch in einer Runde bist – mit der Sichtbarkeit rechts, Standard privat. Runden lädst du nur auf Wunsch hoch (Rechtsklick unter Aufnahmen). Google erlaubt 100 Uploads am Tag, dein Kanal kann ein eigenes Tageslimit haben; der Rest wartet bis zum nächsten Tag. Die Datei bleibt auf der Platte. Ist „Namen zensieren“ an, geht nur eine Kopie hoch, in der die Survivor-Liste, der Name oben in der Mitte und deine Kästen verdeckt sind. Sie entsteht, solange DBD geschlossen ist.':
        "Ogni nuova clip (F8 e dall'editor) entra in coda e va sul tuo canale appena non sei né in una lobby né in un round – con la visibilità a destra, privata per impostazione predefinita. I round vengono caricati solo su richiesta (clic destro in Registrazioni). Google consente 100 caricamenti al giorno, il tuo canale può avere un proprio limite giornaliero; il resto aspetta il giorno dopo. Il file resta sul disco. Con «Nascondi nomi» attivo viene caricata solo una copia in cui sono coperti la lista dei sopravvissuti, il nome in alto al centro e i tuoi riquadri. Viene creata mentre DBD è chiuso.",
    'Öffnet die Anmeldedaten der Google Cloud Console im Browser: Projekt anlegen, „YouTube Data API v3“ aktivieren, OAuth-Client „Desktop-App“ erstellen, Client-ID und -Secret hier einfügen.':
        'Apre nel browser la pagina delle credenziali della console Google Cloud: crea un progetto, attiva «YouTube Data API v3», crea un client OAuth «App desktop», incolla qui client ID e secret.',
    'Vergisst die Google-Freigabe auf diesem PC; die Warteschlange wartet, bis du dich neu verbindest. In deinem Google-Konto unter Sicherheit → Drittanbieter-Apps lässt sich der Zugriff ebenfalls entfernen.':
        "Dimentica il consenso Google su questo PC; la coda aspetta finché non ti connetti di nuovo. Nel tuo account Google in Sicurezza → App di terze parti puoi anche rimuovere l'accesso.",
    'Die markierte Datei in die YouTube-Warteschlange (Sichtbarkeit wie in den Einstellungen, Standard privat). Hochgeladen wird, sobald du weder in einer Lobby noch in einer Runde bist und das Tageskontingent reicht; der Link erscheint danach im Rechtsklick-Menü.':
        'Il file selezionato nella coda di YouTube (visibilità come nelle impostazioni, privata per impostazione predefinita). Caricato appena non sei né in una lobby né in un round e la quota giornaliera lo consente; il link compare poi nel menu del clic destro.',
    'Spotify: Client-ID sieht falsch aus – erwartet werden 32 Zeichen aus 0–9 und a–f (Dashboard → deine App → Settings → Basic Information → Client ID).':
        'Spotify: il Client ID sembra sbagliato – sono previsti 32 caratteri tra 0–9 e a–f (dashboard → la tua app → Settings → Basic Information → Client ID).',
    'ALS NÄCHSTES':
        'PROSSIMI',
    'Unter dem Lied':
        'Sotto il brano',
    'Rechts neben dem Lied':
        'A destra del brano',
    'Als nächstes':
        'Prossimi brani',
    'Anzahl Titel':
        'Brani mostrati',
    'Die Liste kommt aus Spotify – einrichten unter Einstellungen → Verbindungen → Spotify.':
        "L'elenco arriva da Spotify – configuralo in Impostazioni → Connessioni → Spotify.",
    'Spotify: aus':
        'Spotify: disattivato',
    'Spotify: Client-ID fehlt – im Developer-Dashboard anlegen und hier eintragen.':
        'Spotify: Client ID mancante – crealo nella dashboard sviluppatori e inseriscilo qui.',
    'Spotify: nicht verbunden – „Mit Spotify verbinden“ klicken.':
        'Spotify: non connesso – fai clic su «Connetti a Spotify».',
    'Spotify: Anmeldung im Browser offen – dort bei Spotify anmelden und zustimmen …':
        'Spotify: accesso aperto nel browser – accedi lì a Spotify e acconsenti …',
    'Spotify: Port {port} ist belegt – Anmeldung nicht möglich.':
        'Spotify: la porta {port} è occupata – accesso non possibile.',
    'Spotify: Browser konnte nicht geöffnet werden ({error})':
        'Spotify: impossibile aprire il browser ({error})',
    'Spotify: Anmeldung fehlgeschlagen ({error})':
        'Spotify: accesso non riuscito ({error})',
    'Spotify: Anmeldung abgelehnt ({error})':
        'Spotify: accesso rifiutato ({error})',
    'Spotify: keine Antwort vom Browser – Anmeldung abgebrochen.':
        'Spotify: nessuna risposta dal browser – accesso annullato.',
    'Spotify: verbunden':
        'Spotify: connesso',
    'Spotify: Anmeldung abgelaufen – bitte neu verbinden.':
        'Spotify: accesso scaduto – connettiti di nuovo.',
    'Spotify: kein Zugriff ({error}) – ist dein Spotify-Konto in der Developer-App unter „User Management“ eingetragen?':
        "Spotify: nessun accesso ({error}) – il tuo account Spotify è elencato nell'app sviluppatore in «User Management»?",
    'Spotify: Fehler – {error}':
        'Spotify: errore – {error}',
    'Spotify: Kontingent der Developer-App aufgebraucht – „Als nächstes“ pausiert bis {time}.':
        "Spotify: la quota dell'app sviluppatore è esaurita – «Prossimi brani» in pausa fino alle {time}.",
    'keine Antwort mit Token':
        'nessuna risposta con un token',
    'Mit Spotify verbunden – du kannst dieses Fenster schliessen.':
        'Connesso a Spotify – puoi chiudere questa finestra.',
    'Spotify hat die Anmeldung abgelehnt – du kannst dieses Fenster schliessen.':
        "Spotify ha rifiutato l'accesso – puoi chiudere questa finestra.",
    'Die nächsten Titel deiner Spotify-Warteschlange unter oder neben dem laufenden Lied. Braucht eine eigene App im Spotify-Developer-Dashboard (Client-ID) und einmal die Anmeldung im Browser; nur solange Spotify spielt.':
        'I prossimi brani della tua coda Spotify sotto o accanto al brano attuale. Richiede una tua app nella dashboard sviluppatori di Spotify (Client ID) e un accesso nel browser; solo mentre Spotify riproduce.',
    'Öffnet developer.spotify.com/dashboard im Browser: „Create app“, Redirect URI wie unten angegeben eintragen, die Client-ID kopieren und links einfügen.':
        "Apre developer.spotify.com/dashboard nel browser: «Create app», inserisci l'URI di reindirizzamento indicato sotto, copia il Client ID e incollalo a sinistra.",
    'Vergisst die Spotify-Freigabe auf diesem PC; die Liste verschwindet. In Spotify selbst lässt sich die App unter Konto → Apps ebenfalls entfernen.':
        "Dimentica il consenso Spotify su questo PC; l'elenco sparisce. In Spotify stesso puoi anche rimuovere l'app in Account → App.",
    'Alle Arten':
        'Tutti i tipi',
    'Art':
        'Tipo',
    'Clip abspielen':
        'Riproduci clip',
    'Clip im Editor öffnen …':
        "Apri clip nell'editor …",
    'Im Editor öffnen …':
        "Apri nell'editor …",
    'Datei kopieren (zum Einfügen)':
        'Copia file (da incollare)',
    'Zur Runde springen':
        'Vai al round',
    'Farming-Runde':
        'Round di farming',
    'Datei fehlt: {file}':
        'File mancante: {file}',
    '{file} kopiert – mit Strg+V z. B. in Discord einfügen.':
        '{file} copiato – incollalo con Ctrl+V, ad es. in Discord.',
    'Die Aufnahme dieser Runde gibt es nicht mehr.':
        "La registrazione di questo round non c'è più.",
    'ffmpeg fehlt (Paket imageio-ffmpeg) – start.bat installiert es beim nächsten Start.':
        'Manca ffmpeg (pacchetto imageio-ffmpeg) – start.bat lo installa al prossimo avvio.',
    'Öffnet den markierten Clip (auch Sofort-Clips von F8) im Clip-Editor: kürzen, zensieren, Ton mischen. Gespeichert wird ein neuer Clip, der alte bleibt.':
        "Apre la clip selezionata (anche le clip istantanee F8) nell'editor di clip: taglia, censura, mixa l'audio. Salva una nuova clip, quella vecchia resta.",
    'Clip fehlt: {file}':
        'Clip mancante: {file}',
    'Keine Videodatei: {file}':
        'Non è un file video: {file}',
    'Clip gelöscht: {file}':
        'Clip eliminata: {file}',
    'Clip im Explorer zeigen':
        'Mostra clip in Esplora file',
    'Clip löschen':
        'Elimina clip',
    'Clip nicht gelöscht ({error}): {file}':
        'Clip non eliminata ({error}): {file}',
    'Kein Aufnahmeordner – die Clips liegen in seinem Ordner „Clips“.':
        'Nessuna cartella registrazioni – le clip vengono conservate nella sua cartella «Clips».',
    'Länge':
        'Durata',
    'Noch keine Clips – „Clip bearbeiten …“ bei einer Runde oder F8 im Spiel.':
        'Ancora nessuna clip – «Modifica clip …» su un round, o F8 nel gioco.',
    'Sofort-Clip':
        'Clip istantanea',
    'Sofort-Clips (F8)':
        'Clip istantanee (F8)',
    'Standbild':
        'Fermo immagine',
    'Standbilder':
        'Fermi immagine',
    '{n} von {total} Clips':
        '{n} di {total} clip',
    'Spielt den markierten Clip im Standard-Player von Windows ab.':
        'Riproduce la clip selezionata nel lettore predefinito di Windows.',
    'Öffnet den Explorer mit dem markierten Clip.':
        'Apre Esplora file con la clip selezionata.',
    'Löscht den markierten Clip von der Platte – nach Rückfrage. Nur Dateien, die das Programm selbst angelegt hat.':
        "Elimina la clip selezionata dall'unità – dopo una conferma. Solo file creati dal programma stesso.",
    'Öffnet den Ordner „Clips“ neben den Aufnahmen im Explorer.':
        'Apre in Esplora file la cartella «Clips» accanto alle registrazioni.',
    'Clips':
        'Clip',
    'Graue Linien in den Balken = Grenzen (aus) – eine ziehen schaltet sie ein':
        'Linee grigie nelle barre = limiti (off) – trascinane una per attivarli',
    'mit kurzer Meldung':
        'con una breve notifica',
    'Clip wird gespeichert …':
        'Salvataggio clip …',
    'Die letzten {n} s aus dem Puffer von OBS':
        'Gli ultimi {n} s dal buffer di OBS',
    'Clip gespeichert':
        'Clip salvata',
    '{n} s · im Tab Aufnahmen → Clips':
        '{n} s · nella scheda Registrazioni → Clip',
    'Kein Clip':
        'Nessuna clip',
    'Zeigt beim Sofort-Clip (F8) unten rechts ein kleines Hinweisfenster – „Clip wird gespeichert …“ und danach „Clip gespeichert“ bzw. warum nicht. Auch im Spiel, ohne Ton; nimmt nie den Fokus.':
        'Mostra una piccola finestra di notifica in basso a destra per la clip istantanea (F8) – «Salvataggio clip …» e poi «Clip salvata» o perché no. Anche nel gioco, senza suono; non prende mai lo stato attivo.',
    'Grenzen oben und unten in den schwarzen Balken':
        'Limiti in alto e in basso delle barre nere',
    'Grenzen zurücksetzen':
        'Ripristina limiti',
    'Links und rechts gleich':
        'Sinistra e destra uguali',
    'In jedem schwarzen Balken (links und rechts) eine Linie oben und eine unten: Karte, Systemwerte, Heute und Musik bleiben dazwischen – z. B. frei für eine FPS-Anzeige oder Benachrichtigungen. Die Karte wird bei Bedarf kleiner.':
        'Una linea in alto e una in basso in ogni barra nera (sinistra e destra): mappa, valori di sistema, oggi e musica restano tra le due – ad es. per lasciare spazio a un contatore FPS o alle notifiche. Se serve la mappa diventa più piccola.',
    'Eine Linie ziehen bewegt die gleiche Linie im anderen Balken mit.':
        "Trascinando una linea si sposta anche la stessa linea nell'altra barra.",
    'Setzt alle vier Linien auf 8 % vom Rand zurück.':
        "Riporta tutte e quattro le linee all'8 % dal bordo.",
    'Dunkelgrauer Boden mit hellem Rand – gilt auch im Spiel.':
        'Pavimento grigio scuro con un bordo chiaro – anche nel gioco.',
    'Dunkelgrauer Boden – die Form der Map bleibt auf dem schwarzen Balken sichtbar. Gilt auch im Spiel.':
        'Pavimento grigio scuro – la forma della mappa resta visibile sulla barra nera. Anche nel gioco.',
    'Dunkles Lila mit lila Rand, erinnert an die Originalfarbe – gilt auch im Spiel.':
        'Lilla scuro con un bordo lilla, vicino al colore originale – anche nel gioco.',
    'Durchsichtiger Boden mit dunklem Rand – gilt auch im Spiel.':
        'Pavimento trasparente con un bordo scuro – anche nel gioco.',
    'Grau':
        'Grigio',
    'Grau mit Rand':
        'Grigio con bordo',
    'Lila dunkel':
        'Lilla scuro',
    'Lila transparent':
        'Lilla trasparente',
    'Lila Boden, halb durchsichtig – gilt auch im Spiel.':
        'Pavimento lilla, semitrasparente – anche nel gioco.',
    'Wichtig: In DBD unter Einstellungen → Grafik den Anzeigemodus „Fenster-Vollbild“ wählen. Im exklusiven Vollbild kann Windows kein Fenster über dem Spiel zeigen – die Karte bliebe unsichtbar.':
        'Importante: in DBD in Impostazioni → Grafica scegli la modalità di visualizzazione «Schermo intero in finestra». A schermo intero esclusivo Windows non può mostrare una finestra sopra il gioco – la mappa resterebbe invisibile.',
    # FSC-0025: the admin helper answers with its exit code; what each means
    'Programm und Hilfsprogramm passen nicht zusammen. Bitte Fog Scout beenden und neu starten. Die hosts-Datei ist unverändert (Code {code}).':
        'Il programma e il programma di supporto non corrispondono. Chiudi Fog Scout e riavvialo. Il file hosts è invariato (codice {code}).',
    'Windows verweigert den Zugriff auf die hosts-Datei (Virenschutz?). Sie ist unverändert (Code {code}).':
        "Windows nega l'accesso al file hosts (antivirus?). È invariato (codice {code}).",
    'Die hosts-Datei wurde nicht gefunden (Code {code}).':
        'Il file hosts non è stato trovato (codice {code}).',
    'Ein anderes Programm benutzt die hosts-Datei gerade. Sie ist unverändert (Code {code}).':
        'Un altro programma sta usando il file hosts. È invariato (codice {code}).',
    'Die Sicherungskopie der hosts-Datei ist nicht gelungen. Die hosts-Datei ist unverändert (Code {code}).':
        'La copia di sicurezza del file hosts non è riuscita. Il file hosts è invariato (codice {code}).',
    'Fehler vor dem Schreiben. Die hosts-Datei ist unverändert (Code {code}).':
        'Errore prima della scrittura. Il file hosts è invariato (codice {code}).',
    'Keine Sicherungskopie möglich: Neben der hosts-Datei liegt {name}, und das ist keine gewöhnliche Datei. Die hosts-Datei ist unverändert (Code {code}).':
        'Copia di sicurezza impossibile: accanto al file hosts si trova {name}, che non è un file normale. Il file hosts è invariato (codice {code}).',
    'Ein anderes Programm hat die hosts-Datei gerade geändert. Bitte noch einmal anwenden. Fog Scout hat nichts geschrieben (Code {code}).':
        'Un altro programma ha appena modificato il file hosts. Applica di nuovo. Fog Scout non ha scritto nulla (codice {code}).',
    'Das Schreiben ist abgebrochen. Die hosts-Datei kann teilweise geändert sein (Code {code}).':
        'La scrittura si è interrotta. Il file hosts può essere modificato in parte (codice {code}).',
    'Die hosts-Datei wurde direkt nach dem Schreiben wieder verändert, vielleicht vom Virenschutz oder einem anderen Programm (Code {code}).':
        "Il file hosts è stato modificato di nuovo subito dopo la scrittura, forse dall'antivirus o da un altro programma (codice {code}).",
    'Die hosts-Datei wurde geschrieben, liess sich danach aber nicht prüfen (Code {code}).':
        'Il file hosts è stato scritto, ma poi non è stato possibile verificarlo (codice {code}).',
    'Fehler nach Beginn des Schreibens. Der Zustand der hosts-Datei ist unklar (Code {code}).':
        "Errore dopo l'inizio della scrittura. Lo stato del file hosts non è chiaro (codice {code}).",
    'Das Ende des Hilfsprogramms war nicht festzustellen. Ob die hosts-Datei geändert wurde, ist unklar.':
        'Non è stato possibile stabilire come è terminato il programma di supporto. Non è chiaro se il file hosts sia stato modificato.',
    'Das Hilfsprogramm endete unerwartet (Code {code}). Ob die hosts-Datei geändert wurde, ist unklar.':
        'Il programma di supporto è terminato in modo imprevisto (codice {code}). Non è chiaro se il file hosts sia stato modificato.',
    'Das Hilfsprogramm arbeitet noch. Das Ergebnis erscheint hier, sobald es fertig ist.':
        'Il programma di supporto è ancora al lavoro. Il risultato appare qui appena ha finito.',
    'Erlaubt bleiben: {names}.\n\nAlle anderen DBD-Serverregionen werden in der Windows-hosts-Datei gesperrt.':
        'Consentite: {names}.\n\nTutte le altre regioni server di DBD vengono bloccate nel file hosts di Windows.',
    'Windows fragt gleich nach Administratorrechten.':
        'Windows chiederà i diritti di amministratore.',
    'Aufbau der Match-Daten speichern':
        'Salva la struttura dei dati partita',
    'Öffnet die Stats-Seite so, dass das Userscript einmal den Aufbau ihrer Match-Daten im Download-Ordner speichert: nur Feldnamen und Arten, keine Werte. Damit lässt sich entscheiden, welche Daten das Programm zusätzlich auswerten könnte.':
        "Apre la pagina statistiche in modo che l'userscript salvi una volta la struttura dei suoi dati partita nella cartella dei download: solo nomi e tipi dei campi, nessun valore. Mostra quali altri dati il programma potrebbe usare.",
    "Die Stats-Seite öffnet sich im Browser. Das Userscript (ab Version {n}) legt danach „{file}“ in den Download-Ordner: nur die Namen und Arten der Felder, die die Seite liefert – keine Werte, keine Namen, keine IDs. Das Programm liest diese Datei nicht; du kannst sie weitergeben, um zu entscheiden, welche Felder zusätzlich übernommen werden sollen. Ältere Userscripts: vorher auf „Skript installieren“ klicken.":
        "La pagina statistiche si apre nel browser. L'userscript (versione {n} o più recente) mette poi «{file}» nella cartella dei download: solo i nomi e i tipi dei campi che la pagina invia – nessun valore, nessun nome, nessun ID. Il programma non legge questo file; puoi inoltrarlo per decidere quali altri campi prendere. Userscript più vecchi: prima fai clic su «Installa script».",
    'Gegner':
        'Avversari',
    'Charakter':
        'Personaggio',
    'Begegnungen':
        'Incontri',
    'Geopfert':
        'Sacrificati',
    'Getötet':
        'Uccisi',
    'Aufgegeben':
        'Abbandonati',
    'Laut Stats-Seite: als Killer die Survivor gegen dich und wie ihr Match endete, als Survivor der Killer und wie dein Match endete. „Getötet“ = vom Killer direkt getötet (z. B. Mori), „Aufgegeben“ schliesst verlassene Matches ein. „Ø Kills ohne Aufgaben“ zählt nur Matches, in denen kein Survivor aufgab oder ging. „Farming“ = Begegnungen in Farming-Runden, die „Begegnungen“ nicht zählen.':
        'Dalla pagina statistiche: da Killer i Sopravvissuti contro di te e come è finita la loro partita, da Sopravvissuto il Killer e come è finita la tua partita. «Uccisi» = uccisi direttamente dal Killer (ad es. un mori), «Abbandonati» include le partite lasciate. «Ø uccisioni pulite» conta solo le partite in cui nessun Sopravvissuto ha abbandonato o lasciato. «Farming» = incontri nei round di farming, che «Incontri» esclude.',
    'Noch keine Runden mit Daten der Stats-Seite in dieser Auswahl.':
        'Ancora nessun round con dati della pagina statistiche in questa selezione.',
    'Schnellste 4K':
        '4K più veloce',
    '{n} von {total} Runden':
        '{n} di {total} round',
    '{n} Survivor':
        '{n} Sopravvissuti',
    'Ø Kills ohne Aufgaben':
        'Ø uccisioni pulite',
    'OBS mit DBD starten, falls es noch nicht läuft':
        'Avvia OBS con DBD se non è ancora in esecuzione',
    'OBS wurde gestartet, ist aber nicht erreichbar – in OBS unter Werkzeuge → WebSocket-Servereinstellungen den Server aktivieren und Port/Passwort prüfen. ({error})':
        'OBS è stato avviato ma non è raggiungibile – in OBS in Strumenti → Impostazioni server WebSocket attiva il server e controlla porta/password. ({error})',
    'OBS nicht gefunden – bitte OBS selbst starten (gesucht unter Programme\\obs-studio).':
        'OBS non trovato – avvia OBS tu stesso (cercato in Program Files\\obs-studio).',
    'OBS bitte selbst starten – Fog Scout läuft als Administrator und startet OBS nicht mit diesen Rechten.':
        'Avvia OBS tu stesso – Fog Scout è in esecuzione come amministratore e non avvia OBS con questi diritti.',
    'OBS konnte nicht gestartet werden: {error}':
        'Impossibile avviare OBS: {error}',
    'OBS wird gestartet …':
        'Avvio di OBS …',
    'OBS ist offen, aber nicht erreichbar – in OBS unter Werkzeuge → WebSocket-Servereinstellungen den Server aktivieren und Port/Passwort prüfen. ({error})':
        'OBS è aperto ma non è raggiungibile – in OBS in Strumenti → Impostazioni server WebSocket attiva il server e controlla porta/password. ({error})',
    'Builds':
        'Build',
    'Build (4 Perks)':
        'Build (4 perk)',
    'Perk':
        'Perk',
    'Add-on':
        'Add-on',
    'Opfergabe':
        'Offerta',
    'Kraft/Item':
        'Potere/oggetto',
    'ohne':
        'senza',
    'Ergebnis: als Killer Ø Kills, als Survivor Anteil entkommen – daneben dasselbe in deinen Runden ohne diesen Eintrag. Builds und Perk-Paare ab {n} Runden. Embleme: 0 (keins) bis 4 (Iri), voll = {max} Punkte.':
        'Risultato: da killer Ø uccisioni, da sopravvissuto quota di fughe – accanto, lo stesso nei tuoi round senza questa voce. Build e coppie di perk da {n} round. Emblemi: da 0 (nessuno) a 4 (iri), pieno = {max} punti.',
    'Event-Modus':
        'Modalità evento',
    'keins':
        'nessuno',
    'Bronze':
        'Bronzo',
    'Silber':
        'Argento',
    'Gold':
        'Oro',
    'Iri':
        'Iri',
    'Emblem':
        'Emblema',
    'Ø Stufe':
        'Ø livello',
    'Punktekategorie':
        'Categoria punteggio',
    'Ø Punkte':
        'Ø punti',
    'voll':
        'pieno',
    'Killer-Wertung: {list}':
        'Valutazione Killer: {list}',
    "Noch keine Matches mit Loadout in dieser Auswahl – die Stats-Seite liefert es ab Userscript Version 3 (Einstellungen → Match-Daten → Offizielle Match-Daten → „Skript installieren“).":
        "Ancora nessuna partita con un loadout in questa selezione – la pagina statistiche lo invia dall'userscript versione 3 (Impostazioni → Dati partita → Dati partita ufficiali → «Installa script»).",
    'Alle Modi':
        'Tutte le modalità',
    '„{name}“ nicht mehr als Farming-Gegner':
        '«{name}» non più partner di farming',
    '„{name}“ als Farming-Gegner (Runden mit diesem Charakter zählen als Farming)':
        '«{name}» come partner di farming (i round con questo personaggio contano come farming)',
    '„{name}“ gilt jetzt als Farming-Gegner – {n} Runden zählen als Farming (auch ältere; Aufnahmen bleiben, wo sie sind).':
        '«{name}» ora conta come partner di farming – {n} round contano come farming (anche quelli più vecchi; le registrazioni restano dove sono).',
    '„{name}“ gilt nicht mehr als Farming-Gegner.':
        '«{name}» non conta più come partner di farming.',
    'Gegner & Builds':
        'Avversari e build',
    'Maps, Server & PC':
        'Mappe, server e PC',
    'Bloodpoints & Farming':
        'Punti Sangue e farming',
    'Aufnahme markieren: abspielen, Clip schneiden, behalten, löschen – oder Rechtsklick.':
        'Seleziona una registrazione: riproduci, taglia una clip, conserva, elimina – oppure clic destro.',
    'Clip markieren: abspielen, im Editor öffnen, löschen – oder Rechtsklick.':
        "Seleziona una clip: riproduci, apri nell'editor, elimina – oppure clic destro.",
    'Filter{count}':
        'Filtri{count}',
    'Filter zurücksetzen':
        'Ripristina filtri',
    'Alle Filter der Statistik zurück auf „alle“ – Zeitraum, Rolle, Region, Killer, Map, Modus und „Farming ausblenden“.':
        'Ogni filtro delle statistiche di nuovo su «tutti» – periodo, ruolo, regione, Killer, mappa, modalità e «Nascondi farming».',
    'Region, Killer, Map, Modus und „Farming ausblenden“ ein- oder ausklappen. Die Zahl sagt, wie viele davon gerade filtern.':
        'Mostra o nascondi regione, Killer, mappa, modalità e «Nascondi farming». Il numero indica quanti filtrano in questo momento.',
    'Noch keine Runden gespeichert':
        'Ancora nessun round salvato',
    'Eine Runde zählt vom Map-Banner bis zum Rundenende (ab 1 Minute) und erscheint hier von selbst. Kills, Escapes und Bloodpoints kommen von der Stats-Seite – dafür einmal die Match-Daten einrichten.':
        'Un round conta dal banner della mappa alla fine del round (da 1 minuto) e compare qui da solo. Uccisioni, fughe e Punti Sangue arrivano dalla pagina statistiche – per questo configura una volta i dati partita.',
    'Noch keine Aufnahmen – OBS nimmt ab dem nächsten Map-Banner auf. Runden erscheinen hier, Clips (F8 oder aus dem Editor) im Reiter „Clips“.':
        "Ancora nessuna registrazione – OBS registra dal prossimo banner della mappa. I round compaiono qui, le clip (F8 o dall'editor) nella scheda «Clip».",
    'Runden pro Tag – letzte {n} Tage':
        'Round al giorno – ultimi {n} giorni',
    '{when}: {n} Runden ({k} Killer, {s} Survivor)':
        '{when}: {n} round ({k} Killer, {s} Sopravvissuto)',
    '1 s ab Abspielkopf':
        '1 s dalla testina',
    '10 s ab Abspielkopf':
        '10 s dalla testina',
    '100 % = unverändert.':
        '100 % = invariato.',
    '3 s ab Abspielkopf':
        '3 s dalla testina',
    '5 s ab Abspielkopf':
        '5 s dalla testina',
    '9:16 (Hochformat)':
        '9:16 (verticale)',
    'Alle Bilder':
        'Tutte le immagini',
    'Alle Zeichnungen entfernen':
        'Rimuovi tutti i disegni',
    'Alles zurücksetzen':
        'Ripristina tutto',
    'Anderen Ordner …':
        'Altra cartella …',
    'Aufgenommen (F12)':
        'Scattate (F12)',
    'Ausschnitt':
        'Ritaglia',
    'Ausschnitt {w}×{h}':
        'ritaglio {w}×{h}',
    'Bearbeitet':
        'Modificate',
    'Bearbeitete Bilder öffnen':
        'Apri immagini modificate',
    'Bild bearbeiten – {name}':
        'Modifica immagine – {name}',
    'Bild bearbeiten …':
        'Modifica immagine …',
    'Bild gespeichert: {file}':
        'Immagine salvata: {file}',
    'Bild im Explorer zeigen':
        'Mostra immagine in Esplora file',
    'Bild nicht gespeichert: {error}':
        'Immagine non salvata: {error}',
    'Speichert …':
        'Salvataggio …',
    'Bild nicht lesbar: {error}':
        'Immagine non leggibile: {error}',
    'Bild speichern':
        'Salva immagine',
    'Der Clip beginnt aus Schwarz und mit leisem Ton.':
        "La clip parte dal nero con l'audio che sale.",
    'Der Clip endet in Schwarz, der Ton wird leiser.':
        "La clip finisce nel nero, l'audio sfuma.",
    'Dick':
        'Spesso',
    'Dünn':
        'Sottile',
    'Eigener Ordner':
        'Cartella propria',
    'Eigener Ordner nicht gefunden: {path}':
        'Cartella propria non trovata: {path}',
    'Am Anfang einblenden':
        'Dissolvenza in entrata',
    'Am Ende ausblenden':
        'Dissolvenza in uscita',
    'Entfernt den markierten Kasten (Entf).':
        'Rimuove il riquadro selezionato (Canc).',
    'Entfernt die markierte Zeichnung (Entf).':
        'Rimuove il disegno selezionato (Canc).',
    'Farbe':
        'Colore',
    'Farbe zurücksetzen':
        'Ripristina colore',
    'Frei':
        'Libero',
    'Freihand':
        'A mano libera',
    'GIF (ohne Ton, für Chats)':
        'GIF (senza audio, per chat)',
    'GIF {h}p, {fps} Bilder/s, ohne Ton':
        'GIF {h}p, {fps} fotogrammi/s, senza audio',
    'Helligkeit':
        'Luminosità',
    'Helligkeit, Kontrast und Sättigung auf 100 %.':
        'Luminosità, contrasto e saturazione di nuovo al 100 %.',
    'Höhe des GIFs – kleiner = kleinere Datei (Discord, Chats).':
        'Altezza della GIF – più piccola = file più piccolo (Discord, chat).',
    'Im Bild einen Bereich aufziehen, der unkenntlich wird – Namen, Chat, Freundesliste. Kästen lassen sich verschieben und am Rand grösser oder kleiner ziehen.':
        "Trascina un'area nell'immagine che viene resa illeggibile – nomi, chat, lista amici. I riquadri si possono spostare e ridimensionare trascinando il bordo.",
    'Im Bild ziehen (Text: klicken). Eine Zeichnung anklicken markiert sie, ziehen verschiebt sie, am gestrichelten Rand ziehen ändert die Grösse, Entf löscht sie.':
        "Trascina nell'immagine (testo: clic). Fai clic su un disegno per selezionarlo, trascina per spostarlo, trascina il bordo tratteggiato per ridimensionarlo, Canc lo rimuove.",
    'Immer':
        'Sempre',
    'In Zwischenablage':
        'Negli appunti',
    'In die Zwischenablage kopiert – in Discord mit Strg+V einfügen.':
        'Copiata negli appunti – incollala in Discord con Ctrl+V.',
    'Ohne schwarze Ränder':
        'Senza bordi neri',
    'Die Aufnahme hat schwarze Ränder: „Ohne schwarze Ränder“ speichert nur das Spielbild, „Kein Ausschnitt“ das ganze Bild.':
        "La registrazione ha bordi neri: «Senza bordi neri» salva solo l'immagine di gioco, «Nessun ritaglio» l'intera immagine.",
    'Kein Ausschnitt':
        'Nessun ritaglio',
    'Kein Screenshot-Ordner von Steam für DBD gefunden – noch kein F12-Screenshot, oder Steam speichert woanders („Anderen Ordner …“).':
        'Nessuna cartella screenshot di Steam per DBD trovata – ancora nessuno screenshot F12, o Steam salva altrove («Altra cartella …»).',
    'Kontrast':
        'Contrasto',
    'Kopiert das bearbeitete Bild – in Discord mit Strg+V einfügen (Strg+C).':
        "Copia l'immagine modificata – incollala in Discord con Ctrl+V (Ctrl+C).",
    'Kreis':
        'Ellisse',
    'Leertaste Abspielen · ←/→ 1 s · Shift 5 s · Strg 1 Bild · I/O Start/Ende · A Abschnitt · M Marke · Pos1/Ende Anfang/Schluss · Entf Kasten/Zeichnung weg · Esc schliessen':
        'Spazio riproduci · ←/→ 1 s · Shift 5 s · Ctrl 1 fotogramma · I/O inizio/fine · A parte · M segno · Home/Fine inizio/fine · Canc rimuove riquadro/disegno · Esc chiudi',
    'Letzten Schritt zurücknehmen (Strg+Z).':
        "Annulla l'ultimo passo (Ctrl+Z).",
    'Linie':
        'Linea',
    'Links und rechts tauschen.':
        'Scambia sinistra e destra.',
    'Mittel':
        'Medio',
    'Oben und unten tauschen.':
        'Scambia sopra e sotto.',
    'Ordner mit deinen Screenshots':
        'Cartella con i tuoi screenshot',
    'Ordner nicht anlegbar: {error}':
        'Impossibile creare la cartella: {error}',
    'PNG: verlustfrei · JPG: kleinere Datei.':
        'PNG: senza perdita · JPG: file più piccolo.',
    'Pfeil':
        'Freccia',
    'Rahmen':
        'Riquadro',
    'Rahmen bearbeiten':
        'Modifica cornice',
    'Rahmen im Bild ziehen, verschieben, an den Ecken ändern.':
        "Trascina la cornice nell'immagine, spostala, modificala dagli angoli.",
    'Rahmen in der Vorschau verschieben oder an den Ecken grösser/kleiner ziehen. Nochmal drücken beendet das Werkzeug.':
        "Sposta la cornice nell'anteprima o trascina i suoi angoli per ingrandirla/rimpicciolirla. Premi di nuovo per terminare lo strumento.",
    'Schneidet einen Bereich aus dem Bild – 9:16 für YouTube Shorts und TikTok, 1:1 für Instagram. Den Rahmen in der Vorschau verschieben und an den Ecken ziehen.':
        "Ritaglia un'area dall'immagine – 9:16 per YouTube Shorts e TikTok, 1:1 per Instagram. Sposta la cornice nell'anteprima e trascina i suoi angoli.",
    'Screenshots':
        'Screenshot',
    'Sehr dick':
        'Molto spesso',
    'Seitenverhältnis des Ausschnitts; den Rahmen im Bild verschieben und an den Ecken ziehen.':
        "Proporzioni del ritaglio; sposta la cornice nell'immagine e trascina i suoi angoli.",
    'Speichert eine bearbeitete Kopie in Fog Scouts Ordner – das Original (z. B. im Screenshot-Ordner von Steam) bleibt unverändert (Strg+S).':
        "Salva una copia modificata nella cartella di Fog Scout – l'originale (ad es. nella cartella screenshot di Steam) resta com'è (Ctrl+S).",
    'Steam (F12)':
        'Steam (F12)',
    'Steam-Ordner verwenden':
        'Usa la cartella di Steam',
    'Strg+Z rückgängig · Strg+Y wiederholen · Strg+C kopieren · Strg+S speichern · Entf Markiertes löschen · Esc schliessen':
        "Ctrl+Z annulla · Ctrl+Y ripeti · Ctrl+C copia · Ctrl+S salva · Canc rimuove l'elemento selezionato · Esc chiudi",
    'Strichstärke bzw. Textgrösse.':
        'Spessore della linea o dimensione del testo.',
    'Sättigung':
        'Saturazione',
    'Tempo':
        'Velocità',
    'Text':
        'Testo',
    'Text für das Text-Werkzeug':
        'Testo per lo strumento testo',
    'Um 90° gegen den Uhrzeigersinn drehen.':
        'Ruota di 90° in senso antiorario.',
    'Um 90° im Uhrzeigersinn drehen.':
        'Ruota di 90° in senso orario.',
    'Verwirft alle Änderungen – das Original bleibt ohnehin unverändert.':
        "Scarta tutte le modifiche – l'originale resta comunque com'è.",
    'Wie der Bereich unkenntlich wird.':
        "Come l'area viene resa illeggibile.",
    'Wie lange die Zeichnung im Clip zu sehen ist – ab der Stelle des Abspielkopfs. Gilt für neue und für die markierte Zeichnung.':
        'Per quanto tempo il disegno si vede nella clip – dalla testina in poi. Per i nuovi disegni e quello selezionato.',
    'Zeichnen':
        'Disegna',
    'Zeichnung entfernen':
        'Rimuovi disegno',
    'Zeigt das zuletzt gespeicherte Bild im Explorer.':
        "Mostra in Esplora file l'ultima immagine salvata.",
    'Zurückgenommenen Schritt wiederholen (Strg+Y).':
        'Ripeti il passo annullato (Ctrl+Y).',
    'Zuschneiden':
        'Ritaglio',
    'neu kodiert (wie „Genau“)':
        'ricodificato (come «Preciso»)',
    'normal':
        'normale',
    '{n} Abschnitt(e), {length} s':
        '{n} parti, {length} s',
    '{w} × {h} Pixel · Original bleibt unverändert':
        "{w} × {h} pixel · l'originale resta com'è",
    '↶ Rückgängig':
        '↶ Annulla',
    '↷ Wiederholen':
        '↷ Ripeti',
    '⇅ Kippen':
        '⇅ Capovolgi',
    '⇆ Spiegeln':
        '⇆ Specchia',
    '⟲ Links drehen':
        '⟲ Ruota a sinistra',
    '⟳ Rechts drehen':
        '⟳ Ruota a destra',
    'Öffnet das markierte Bild im Bild-Editor: zuschneiden, drehen, Pfeile und Text, zensieren, Farbe – gespeichert wird eine Kopie, das Original bleibt.':
        "Apre l'immagine selezionata nell'editor di immagini: ritaglia, ruota, frecce e testo, censura, colore – viene salvata una copia, l'originale resta.",
    'Zeigt die Bilddatei im Explorer.':
        "Mostra il file dell'immagine in Esplora file.",
    'Öffnet den Ordner mit den bearbeiteten Bildern (Screenshots neben den Aufnahmen bzw. Bilder/Fog Scout).':
        'Apre la cartella con le immagini modificate (Screenshots accanto alle registrazioni, o Immagini/Fog Scout).',
    'Bilder aus einem eigenen Ordner zeigen – z. B. wenn Steam die Screenshots unkomprimiert in einen anderen Ordner speichert.':
        "Mostra le immagini da una tua cartella – ad es. quando Steam salva screenshot non compressi in un'altra cartella.",
    'Wieder die Screenshots aus Steams Ordner für DBD zeigen (F12 im Spiel).':
        'Mostra di nuovo gli screenshot dalla cartella DBD di Steam (F12 nel gioco).',
    'Bild anklicken: bearbeiten (zuschneiden, zeichnen, zensieren), im Explorer zeigen – Doppelklick öffnet den Editor.':
        "Fai clic su un'immagine: modificala (ritaglia, disegna, censura), mostrala in Esplora file – un doppio clic apre l'editor.",
    'F12 im Spiel ist Steams Screenshot-Taste; das Programm liest Steams Ordner nur. Bearbeitete Bilder sind Kopien im Ordner „Screenshots“ neben den Aufnahmen.':
        'F12 nel gioco è il tasto screenshot di Steam; il programma legge solo la cartella di Steam. Le immagini modificate sono copie nella cartella «Screenshots» accanto alle registrazioni.',
    '1 Bild':
        '1 immagine',
    '{n} Bilder':
        '{n} immagini',
    '★ behalten (nie aufgeräumt) · ⚑ Marken (F8 in der Runde) · ▶ auf YouTube · Rechtsklick auf die Spaltenköpfe: Spalten ein-/ausblenden':
        '★ conservata (mai ripulita) · ⚑ segni (F8 nel round) · ▶ su YouTube · clic destro sulle intestazioni: mostra/nascondi colonne',
    'Clips aus dem Editor, Sofort-Clips (F8) und Standbilder, mit ihrer Runde · ▶ auf YouTube · gelöscht werden nur Dateien, die das Programm selbst angelegt hat':
        "Clip dall'editor, clip istantanee (F8) e fermi immagine, con il loro round · ▶ su YouTube · vengono eliminati solo file creati dal programma stesso",
    'Status':
        'Stato',
    'Schnell (ohne Neukodieren)':
        'Veloce (senza ricodifica)',
    'Genau (neu kodiert)':
        'Preciso (ricodificato)',
    'Für Discord (Zielgrösse)':
        'Per Discord (dimensione obiettivo)',
    'GIF (ohne Ton)':
        'GIF (senza audio)',
    'Ein GIF ist höchstens {limit} s lang, dieser Clip {seconds} s – kürzer schneiden oder als Video speichern.':
        'Una GIF dura al massimo {limit} s, questa clip {seconds} s – accorciala o salvala come video.',
    'eine Aufnahme wurde inzwischen ersetzt': 'una registrazione è stata sostituita nel frattempo',
    'beim Beenden abgebrochen':
        'fermata alla chiusura del programma',
    'Update gesperrt: ein Clip wird noch gespeichert. Danach noch einmal auf „Aktualisieren und neu starten“ klicken.':
        'Aggiornamento bloccato: si sta ancora salvando una clip. Dopo fai di nuovo clic su «Aggiorna e riavvia».',
    '(gerade {n})':
        '(ora {n})',
    'Aufnahme gestartet':
        'Registrazione avviata',
    'Aufnahme läuft weiter':
        'Registrazione ripresa',
    'Aufnahme läuft weiter.':
        'Registrazione ripresa.',
    'Aufnahme pausieren/weiter':
        'Pausa/riprendi registrazione',
    'Aufnahme pausiert':
        'Registrazione in pausa',
    'Aufnahme pausiert.':
        'Registrazione in pausa.',
    'Aufnahme starten':
        'Avvia registrazione',
    'Aufnahme starten/stoppen':
        'Avvia/ferma registrazione',
    'Aufnahme stoppen':
        'Ferma registrazione',
    'Aufnahme von Hand gestartet.':
        'Registrazione avviata a mano.',
    'Aufnahme wird beendet …':
        'Arresto della registrazione …',
    'Aufnahme-Laufwerk fast voll – Aufnahme beendet':
        'Unità di registrazione quasi piena – registrazione fermata',
    'Aufnahme-Laufwerk fast voll – nichts gestartet':
        'Unità di registrazione quasi piena – nulla avviato',
    'Aufnahme-Laufwerk nicht angeschlossen – nichts gestartet':
        'Unità di registrazione non collegata – nulla avviato',
    'Aufnahmen sind aus.':
        'Le registrazioni sono disattivate.',
    'Ausgewogen':
        'Bilanciata',
    'Automatisch':
        'Automatico',
    'Bereit':
        'Pronto',
    'Bildhöhe des Clips – kleiner als die Aufnahme verkleinert, nie vergrössert.':
        "Altezza dell'immagine della clip – più piccola della registrazione la riduce, mai la ingrandisce.",
    'CPU (x264/x265)':
        'CPU (x264/x265)',
    'Clip speichern (F8)':
        'Salva clip (F8)',
    "Der Sofort-Clip (F8) ist auf {clip} s eingestellt, OBS' Wiederholungspuffer hält nur {buf} s – in OBS: Einstellungen → Ausgabe → Wiederholungspuffer → Maximale Wiederholungszeit.":
        'La clip istantanea (F8) è impostata su {clip} s, ma il buffer di replay di OBS contiene solo {buf} s – in OBS: Impostazioni → Uscita → Buffer di replay → Tempo massimo di replay.',
    'Die Datei erscheint im Tab Aufnahmen':
        'Il file compare nella scheda Registrazioni',
    'Es läuft schon eine Aufnahme':
        'È già in corso una registrazione',
    'H.264 spielt überall; HEVC (H.265) ist bei gleicher Qualität etwa ein Drittel kleiner, braucht aber einen neueren Player.':
        'H.264 si riproduce ovunque; HEVC (H.265) è circa un terzo più piccolo a parità di qualità ma richiede un lettore più recente.',
    'Hoch':
        'Alta',
    'Kein Aufnahmeordner gewählt – Einstellungen → Aufnahmen.':
        'Nessuna cartella registrazioni scelta – Impostazioni → Registrazioni.',
    'Keine Aufnahme':
        'Nessuna registrazione',
    'Keine Aufnahme läuft':
        'Nessuna registrazione in corso',
    'Keine Aufnahme läuft.':
        'Nessuna registrazione in corso.',
    'Kodiere {file} … ({how}, dauert etwas)':
        'Codifica di {file} … ({how}, richiede un momento)',
    'Kodierung':
        'Codifica',
    'Marke setzen':
        'Imposta segno',
    'Nimmt auf':
        'Registrazione',
    'Nimmt auf (von Hand gestartet)':
        'Registrazione (avviata a mano)',
    'Nimmt die Runde in der laufenden Aufnahme auf':
        "Registrazione del round all'interno della registrazione in corso",
    'OBS lässt Bilder aus ({n} von {total}, Kodierer überlastet) – in OBS Voreinstellung oder Auflösung senken.':
        'OBS salta fotogrammi ({n} di {total}, encoder sovraccarico) – abbassa il preset o la risoluzione in OBS.',
    'OBS nicht erreichbar':
        'OBS non raggiungibile',
    'OBS starten, WebSocket-Server einschalten, Port/Passwort prüfen (Einstellungen → Verbindungen → OBS → Verbindung testen). {why}':
        'Avvia OBS, attiva il suo server WebSocket, controlla porta/password (Impostazioni → Connessioni → OBS → Prova connessione). {why}',
    'OBS verpasst Bilder beim Rendern ({n} von {total}, Grafikkarte ausgelastet).':
        'OBS perde fotogrammi durante il rendering ({n} di {total}, scheda grafica occupata).',
    'Pause':
        'Pausa',
    'Pausiert':
        'In pausa',
    'Schnell':
        'Veloce',
    'Schnell: kleiner und schneller, sichtbar weicher. Ausgewogen: wie bisher. Hoch: grösser, nahe am Original.':
        "Veloce: più piccolo e rapido, visibilmente più morbido. Bilanciata: come prima. Alta: più grande, vicina all'originale.",
    'Stoppen mit demselben Hotkey oder im Tab Aufnahmen':
        'Ferma con lo stesso hotkey o nella scheda Registrazioni',
    'Warte auf OBS …':
        'In attesa di OBS …',
    'Wie aufgenommen':
        'Come registrato',
    'Wiederholungspuffer aus':
        'Buffer di replay disattivato',
    'Wiederholungspuffer in OBS nicht aktiviert':
        'Buffer di replay non attivato in OBS',
    'Womit der Clip kodiert wird: die Grafikkarte (NVENC, AMF, Quick Sync – nur, wenn ffmpeg sie hier wirklich ansprechen kann) belastet den Prozessor kaum; „Automatisch“ nimmt die erste, die geht.':
        'Cosa codifica la clip: la scheda grafica (NVENC, AMF, Quick Sync – solo se ffmpeg può davvero usarla qui) carica appena il processore; «Automatico» prende il primo che funziona.',
    'letzter Clip {file} (vor {age})':
        'ultima clip {file} ({age} fa)',
    'Fortsetzen':
        'Riprendi',
    'von Hand gestartet':
        'avviata a mano',
    'von OBS selbst gestartet':
        'avviata in OBS stesso',
    'Beendet die laufende Aufnahme jetzt (bei einer Runde ohne Nachlauf) und legt sie in den Aufnahmeordner.':
        'Ferma ora la registrazione in corso (un round senza la coda) e la archivia nella cartella registrazioni.',
    'Hält die laufende Aufnahme an; „Fortsetzen“ setzt sie in derselben Datei fort. Marken bleiben an ihrer Stelle.':
        'Mette in pausa la registrazione in corso; «Riprendi» la continua nello stesso file. I segni mantengono la loro posizione.',
    'Merkt diesen Moment in der laufenden Aufnahme (⚑) – der Clip-Editor springt später dorthin. Ohne Sofort-Clip.':
        "Annota questo momento nella registrazione in corso (⚑) – l'editor di clip ci salta più tardi. Senza clip istantanea.",
    'Setzt die pausierte Aufnahme fort.':
        'Continua la registrazione in pausa.',
    'Startet jetzt eine Aufnahme von Hand – auch ausserhalb einer Runde. Sie läuft, bis du sie stoppst oder DBD beendet wird; ein Map-Banner benennt sie. Hotkey einstellbar.':
        'Avvia ora a mano una registrazione – anche fuori da un round. Dura finché non la fermi o DBD si chiude; un banner della mappa le dà il nome. Hotkey configurabile.',
    'Wie F8: speichert die letzten Sekunden als Sofort-Clip (Länge unter Einstellungen → Aufnahmen) und setzt eine Marke, falls eine Aufnahme läuft.':
        'Come F8: salva gli ultimi secondi come clip istantanea (durata in Impostazioni → Registrazioni) e imposta un segno se è in corso una registrazione.',
    '1 Eintrag':
        '1 voce',
    '{n} Einträge':
        '{n} voci',
    '5 Sekunden vor (Shift+→).':
        '5 secondi avanti (Shift+→).',
    '5 Sekunden zurück (Shift+←).':
        '5 secondi indietro (Shift+←).',
    'Auf der Zeitleiste öffnen':
        'Apri sulla timeline',
    'Aufnahme {start} – {end} · auf der Zeitleiste ab {at} · {length} s':
        'Registrazione {start} – {end} · sulla timeline da {at} · {length} s',
    'Bibliothek':
        'Libreria',
    'Bibliothek ein-/ausblenden.':
        'Mostra/nascondi la libreria.',
    'Clip entfernt – die Aufnahme bleibt, wie sie ist.':
        "Clip rimossa – la registrazione resta com'è.",
    'Clip geteilt – jetzt {n} Clips.':
        'Clip divisa – ora {n} clip.',
    'Clip {n} von {total}':
        'Clip {n} di {total}',
    'Den ganzen Schnitt einpassen (Strg+0).':
        "Adatta l'intero montaggio (Ctrl+0).",
    'Der Clip unter dem Abspielkopf beginnt hier (Taste I).':
        'La clip sotto la testina inizia qui (tasto I).',
    'Der Clip unter dem Abspielkopf endet hier (Taste O).':
        'La clip sotto la testina finisce qui (tasto O).',
    'Diese Aufnahme ist schon auf der Zeitleiste.':
        'Questa registrazione è già sulla timeline.',
    'Ein Bild vor (Strg+→); → eine Sekunde.':
        'Un fotogramma avanti (Ctrl+→); → un secondo.',
    'Ein Bild zurück (Strg+←); ← eine Sekunde.':
        'Un fotogramma indietro (Ctrl+←); ← un secondo.',
    'Entfernt den markierten Clip von der Zeitleiste (Entf) – die Aufnahme bleibt.':
        'Rimuove la clip selezionata dalla timeline (Canc) – la registrazione resta.',
    'Exportieren':
        'Esportazione',
    'Fog Scout · Editor':
        'Fog Scout · Editor',
    'Hier lässt sich nichts teilen – der Abspielkopf steht auf einer Clip-Grenze.':
        'Niente da dividere qui – la testina è sul bordo di una clip.',
    'Hier teilen':
        'Dividi qui',
    'Inspector ein-/ausblenden.':
        "Mostra/nascondi l'ispettore.",
    'Keine Aufnahmen – OBS-Aufnahmen und Clips erscheinen hier, „Importieren“ holt eine andere Videodatei.':
        'Nessuna registrazione – qui compaiono registrazioni e clip di OBS, «Importa» aggiunge un altro file video.',
    'Keine Clips auf der Zeitleiste.':
        'Nessuna clip sulla timeline.',
    'Kürzeste zuerst':
        'Prima le più corte',
    'Lautstärke der Vorschau (nicht des Clips).':
        "Volume dell'anteprima (non della clip).",
    '? alle Tastenkürzel · Leertaste Abspielen · ←/→ 1 s · Shift 5 s · Strg oder ,/. 1 Bild · ↑/↓ Schnitt · I/O Clip beginnt/endet hier · S Teilen · Entf Löschen · Strg+Z/Y Rückgängig/Wiederholen · F Vollbild · Strg+S Projekt · Strg+E Export':
        '? tutte le scorciatoie · Spazio riproduci · ←/→ 1 s · Shift 5 s · Ctrl o ,/. 1 fotogramma · ↑/↓ taglio · I/O la clip inizia/finisce qui · S dividi · Canc elimina · Ctrl+Z/Y annulla/ripeti · F schermo intero · Ctrl+S progetto · Ctrl+E esporta',
    'Längste zuerst':
        'Prima le più lunghe',
    'Löschen':
        'Elimina',
    'Name A–Z':
        'Nome A–Z',
    'Name des Projekts – auch der Name des exportierten Clips.':
        'Nome del progetto – anche il nome della clip esportata.',
    'Neueste zuerst':
        'Prima le più recenti',
    'Pause (Leertaste)':
        'Pausa (Spazio)',
    'Projekt':
        'Progetto',
    'Projekt geladen: {name}':
        'Progetto caricato: {name}',
    'Projekt gespeichert: {file}':
        'Progetto salvato: {file}',
    'Rückgängig (Strg+Z).':
        'Annulla (Ctrl+Z).',
    'Rückgängig.':
        'Annullato.',
    'Sichtbar':
        'Visibile',
    'Sortierung der Bibliothek.':
        'Ordine della libreria.',
    'Spielt den ganzen Schnitt von vorn ab und springt danach zurück.':
        "Riproduce l'intero montaggio dall'inizio e poi torna indietro.",
    'Standbild am Abspielkopf als PNG neben den Clips speichern.':
        'Salva un fermo immagine alla testina come PNG accanto alle clip.',
    'Stärke':
        'Peso',
    'Teilen':
        'Dividi',
    'Teilt den Clip unter dem Abspielkopf in zwei (Taste S).':
        'Divide in due la clip sotto la testina (tasto S).',
    'Ton der Vorschau an/aus (Windows).':
        'Audio anteprima on/off (Windows).',
    'Videodatei importieren':
        'Importa file video',
    'Videodatei importieren – sie erscheint in der Bibliothek und lässt sich wie eine Aufnahme öffnen.':
        'Importa un file video – compare nella libreria e si apre come una registrazione.',
    'Videos':
        'Video',
    'Vollbild – nur die Vorschau (F, Esc beendet).':
        'Schermo intero – solo il visualizzatore (F, Esc lo termina).',
    'Wiederholen (Strg+Y).':
        'Ripeti (Ctrl+Y).',
    'Wiederholt.':
        'Ripetuto.',
    'Zeitleiste':
        'Timeline',
    'Zeitleiste ein-/ausblenden.':
        'Mostra/nascondi la timeline.',
    'Zeitleiste einpassen':
        'Adatta timeline',
    'Zeitleiste herauszoomen (−, Strg+Mausrad).':
        'Riduci lo zoom della timeline (−, Ctrl+rotellina).',
    'Zeitleiste hineinzoomen (+, Strg+Mausrad).':
        'Aumenta lo zoom della timeline (+, Ctrl+rotellina).',
    'Zeitlupe oder Zeitraffer für den markierten Clip. Der Ton läuft mit.':
        "Rallentatore o avanti veloce per la clip selezionata. L'audio segue.",
    'Zum Anfang (Pos1).':
        "All'inizio (Home).",
    'Zum Ende (Ende).':
        'Alla fine (End).',
    '{at} liegt in keinem Clip der Zeitleiste.':
        '{at} non si trova in nessuna clip della timeline.',
    '{n} Clip(s) · {length} s':
        '{n} clip · {length} s',
    'Älteste zuerst':
        'Prima le più vecchie',
    'Öffnen aus der Bibliothek ist hier nicht verfügbar.':
        "L'apertura dalla libreria non è disponibile qui.",
    'Fehler in {step} – siehe Log.':
        'Errore in {step} – vedi il log.',
    'Strg+{n}':
        'Ctrl+{n}',
    'Tastenkürzel':
        'Scorciatoie da tastiera',
    'Schliessen (? oder Esc)':
        'Chiudi (? o Esc)',
    'Wiedergabe':
        'Riproduzione',
    'Werkzeuge':
        'Strumenti',
    'Leertaste':
        'Spazio',
    'Abspielen / Anhalten':
        'Riproduci / pausa',
    '1 Sekunde zurück / vor':
        '1 secondo indietro / avanti',
    'Shift+← / →':
        'Shift+← / →',
    '5 Sekunden zurück / vor':
        '5 secondi indietro / avanti',
    'Strg+← / →  ·  , / .':
        'Ctrl+← / →  ·  , / .',
    '1 Bild zurück / vor':
        '1 fotogramma indietro / avanti',
    'Pos1 / Ende':
        'Home / Fine',
    'Zum Anfang / zum Schluss':
        "All'inizio / alla fine",
    'Zur nächsten Marke':
        'Al prossimo segno',
    'Untertitel {a}–{b}.':
        'Sottotitolo {a}–{b}.',
    '{file} wartet – {n} Export(e) davor.':
        '{file} è in attesa – {n} esportazioni prima.',
    'Kodiere {file} …':
        'Codifica di {file} …',
    'Titel & Vorschaubild':
        'Titolo e miniatura',
    '{ki} fragt: {question}':
        '{ki} chiede: {question}',
    'Deine Antwort …':
        'La tua risposta …',
    'Name der Vorlage':
        'Nome del modello',
    'Als Vorlage speichern':
        'Salva come modello',
    'Merkt sich die eben übernommenen Schritte (ohne Zensurkästen) als Vorlage – Zeiten vom Anfang bzw. vom Ende aus, damit sie auch bei anderen Längen passen.':
        "Conserva i passi appena fatti (senza riquadri di censura) come modello – tempi dall'inizio o dalla fine, così vanno bene anche per altre durate.",
    'Schlägt die Schritte der Vorlage für diesen Schnitt vor – ohne {ki}, kostenlos; erst „Übernehmen“ ändert den Schnitt.':
        'Propone i passi del modello per questo montaggio – senza {ki}, gratis; solo «Applica» cambia il montaggio.',
    'Vorlage löschen':
        'Elimina modello',
    'Entfernt die gewählte Vorlage.':
        'Rimuove il modello scelto.',
    'Bitte einen Namen für die Vorlage eingeben.':
        'Inserisci un nome per il modello.',
    'Nichts, was als Vorlage taugt (Zensurkästen gehören nicht dazu).':
        'Niente che funzioni come modello (i riquadri di censura non ne fanno parte).',
    'Vorlage „{name}“ gespeichert.':
        'Modello «{name}» salvato.',
    'Vorlage „{name}“':
        'Modello «{name}»',
    'Vorlage „{name}“ gelöscht.':
        'Modello «{name}» eliminato.',
    'Schickt dieselben acht Standbilder wie „Export prüfen“ an {ki}; {ki} wählt das beste Vorschaubild und schlägt einen Titel vor. Den Titel übernimmst du selbst, das Vorschaubild wird nur als Bild in „Clips“ gespeichert – nichts wird hochgeladen.':
        "Invia a {ki} gli stessi otto fermi immagine di «Controlla l'esportazione»; {ki} sceglie la miniatura migliore e propone un titolo. Il titolo lo prendi tu, la miniatura viene solo salvata come immagine in «Clips» – non viene caricato nulla.",
    '{ki} sucht unter {n} Standbildern ein Vorschaubild …':
        '{ki} sta scegliendo una miniatura tra {n} fermi immagine …',
    'Als Short-Titel: „{title}“':
        'Come titolo dello short: «{title}»',
    'Übernimmt den Titel als Titel des Shorts (ein Schritt zum Rückgängigmachen). Für YouTube kopierst du ihn selbst.':
        'Prende il titolo come titolo dello short (un passo da annullare). Per YouTube lo copi tu.',
    'Vorschaubild bei {at} speichern':
        'Salva la miniatura a {at}',
    'Speichert dieses Standbild in voller Grösse als PNG in „Clips“ – zensiert wie im Export, mit dem Titel. Hochgeladen wird nichts.':
        "Salva questo fermo immagine a grandezza piena come PNG in «Clips» – censurato come nell'esportazione, con il titolo. Non viene caricato nulla.",
    'Short-Titel übernommen.':
        'Titolo dello short preso.',
    'Vorschaubild':
        'Miniatura',
    'Export prüfen':
        "Controlla l'esportazione",
    'Schickt acht Standbilder des fertigen Schnitts (Bildausschnitt wie im Export, bereits zensierte Bereiche zensiert) an {ki}; {ki} meldet noch lesbare Namen oder Chat und anderes, das so nicht geteilt werden sollte. Ein Klick auf einen Fund springt hin und schlägt einen Zensurkasten vor.':
        "Invia a {ki} otto fermi immagine del montaggio finito (ritagliati come nell'esportazione, aree censurate censurate); {ki} segnala nomi o chat ancora leggibili e qualsiasi altra cosa che non andrebbe condivisa così. Un clic su un risultato salta lì e suggerisce un riquadro di censura.",
    '{ki} prüft {n} Standbilder des fertigen Schnitts …':
        '{ki} sta controllando {n} fermi immagine del montaggio finito …',
    '{n} von {m} Standbildern geprüft.':
        '{n} fermi immagine su {m} controllati.',
    '{ki} hat nichts gefunden, das so nicht geteilt werden sollte.':
        '{ki} non ha trovato nulla che non andrebbe condiviso così.',
    'Springt hin und schlägt einen Zensurkasten für diese Stelle vor.':
        'Salta lì e suggerisce un riquadro di censura per questo punto.',
    'Springt hin.':
        'Salta lì.',
    'Vorschlag bei {at} – „Übernehmen“ verdeckt die Stelle.':
        'Suggerimento a {at} – «Applica» nasconde il punto.',
    'Name lesbar':
        'Nome leggibile',
    'Chat lesbar':
        'Chat leggibile',
    'Auffällig':
        "Salta all'occhio",
    'Text finden':
        'Trova testo',
    'Sucht auf dem Bild am Abspielkopf nach Text (Namen, Chat) – auf diesem PC, nichts wird gesendet. Die Fundstellen erscheinen nummeriert.':
        "Cerca testo (nomi, chat) nell'immagine alla testina – su questo PC, non viene inviato nulla. I risultati compaiono numerati.",
    'Vorschläge übernehmen':
        'Accetta i suggerimenti',
    'Macht aus den nummerierten Fundstellen Zensurkästen (ein Schritt zum Rückgängigmachen).':
        'Trasforma i risultati numerati in riquadri di censura (un passo da annullare).',
    'Vorschläge verwerfen':
        'Scarta i suggerimenti',
    '{ki}: nur Namen':
        '{ki}: solo nomi',
    'Schickt das Standbild (zensierte Bereiche bleiben zensiert) mit den nummerierten Fundstellen an {ki}; {ki} nennt nur die Nummern, die Namen oder Chat zeigen – die übrigen Vorschläge fallen weg.':
        'Invia a {ki} il fermo immagine (le aree censurate restano censurate) con i risultati numerati; {ki} indica solo i numeri che mostrano nomi o chat – gli altri suggerimenti vengono scartati.',
    'Die Texterkennung ist in dieser Installation nicht vorhanden.':
        'Il rilevamento del testo non è disponibile in questa installazione.',
    'Suche Text im Bild …':
        "Ricerca di testo nell'immagine …",
    'Das Bild liess sich nicht nach Text durchsuchen.':
        "Impossibile cercare testo nell'immagine.",
    'Kein Text gefunden, der nicht schon verdeckt ist.':
        'Nessun testo trovato che non sia già nascosto.',
    '{n} Textstellen gefunden – „Übernehmen“ verdeckt sie.':
        '{n} punti con testo trovati – «Applica» li nasconde.',
    '{n} Kästen gesetzt.':
        '{n} riquadri impostati.',
    '{ki} sieht sich {n} Fundstellen an …':
        '{ki} sta esaminando {n} risultati …',
    '{ki} hält keine Fundstelle für einen Namen oder Chat.':
        'Secondo {ki} nessuno dei risultati è un nome o una chat.',
    '{n} Fundstellen zeigen laut {ki} Namen oder Chat.':
        '{n} risultati mostrano nomi o chat, secondo {ki}.',
    'Kasten ab hier':
        'Riquadro da qui',
    'Kasten bis hier':
        'Riquadro fino a qui',
    'Kasten immer':
        'Riquadro sempre',
    'Gilt ab hier':
        'Vale da qui',
    'Gilt bis hier':
        'Vale fino a qui',
    'Gilt immer':
        'Vale sempre',
    'Datei …':
        'Come file …',
    'Wie unter „Format und Qualität“ eingestellt: {format}':
        'Come impostato in «Formato e qualità»: {format}',
    'zu lang (höchstens {limit} min)':
        'troppo lunga (al massimo {limit} min)',
    'Schnell teilen':
        'Condivisione rapida',
    'Namen zensieren, Ton wählen und den Ausschnitt gleich hier exportieren – ohne den grossen Editor.':
        'Nascondi i nomi, scegli l’audio ed esporta l’intervallo direttamente qui – senza l’editor grande.',
    'Namen zensieren':
        'Nascondi nomi',
    'Verdeckt die Kästen im Clip. Ist noch keiner da, kommt einer auf die Survivor-Namen links unten. Im Bild: ziehen verschiebt, am Rand ziehen ändert die Grösse, Entf entfernt.':
        'Copre i riquadri nella clip. Se non ce n’è ancora nessuno, ne viene messo uno sui nomi dei sopravvissuti in basso a sinistra. Nell’immagine: trascina per spostare, trascina il bordo per ridimensionare, Canc rimuove.',
    'Aus = der Clip hat keinen Ton.':
        'Disattivato = la clip non ha audio.',
    '„Namen zensieren“ ist an, aber in diesem Clip ist kein Kasten. Es wurde nichts exportiert. „Ohne Zensur exportieren“ schaltet es aus, auch für YouTube-Uploads.':
        '«Nascondi nomi» è attivo, ma in questa clip non c’è nessun riquadro. Non è stato esportato nulla. «Esporta senza nascondere» lo disattiva, anche per i caricamenti su YouTube.',
    'Kasten auf die Namen setzen':
        'Metti un riquadro sui nomi',
    'Ohne Zensur exportieren':
        'Esporta senza nascondere',
    'Ton beim Abspielen':
        'Audio in riproduzione',
    'Ton der Aufnahme':
        'Audio della registrazione',
    'Der YouTube-Upload ist an: Exporte für YouTube, als Short oder als Datei („Schnell“, „Genau“) werden danach hochgeladen. Exporte für Discord und GIFs nicht.':
        'Il caricamento su YouTube è attivo: le esportazioni per YouTube, come Short o come file («Veloce», «Preciso») vengono poi caricate. Quelle per Discord e le GIF no.',
    'Wofür ist der Clip? Die Wahl bestimmt Format und Grösse.':
        'A cosa serve la clip? La scelta determina formato e dimensione.',
    'Wofür ist der Clip? Die Wahl bestimmt Format und Grösse. Das Programm verschickt nichts.':
        'A cosa serve la clip? La scelta determina formato e dimensione. Il programma non invia nulla.',
    'Exportieren wie zuletzt':
        "Esporta come l'ultima volta",
    'Wofür ist der Clip? Die Wahl bestimmt Format und Grösse. Strg+E nimmt die letzte Wahl. Der Clip kommt in den Ordner „Clips“ neben den Aufnahmen.':
        "A cosa serve la clip? La scelta determina formato e dimensione. Ctrl+E usa l'ultima scelta. La clip va nella cartella «Clips» accanto alle registrazioni.",
    'Schreibt den Schnitt als Clip in den Ordner „Clips“ neben den Aufnahmen – in dem Format, das hier eingestellt ist.':
        'Scrive il montaggio come clip nella cartella «Clips» accanto alle registrazioni, nel formato impostato qui.',
    'Kodiere {file} … {n} %':
        'Codifica di {file} … {n} %',
    'Kopiert: {file} ({mb} MB) – im Chat mit Strg+V einfügen. Die Zwischenablage ist überschrieben.':
        'Copiata: {file} ({mb} MB) – incollala nella chat con Ctrl+V. Gli appunti sono stati sovrascritti.',
    'Gespeichert: {file} ({mb} MB) – nicht kopiert, die Zwischenablage ist belegt.':
        'Salvata: {file} ({mb} MB) – non copiata, gli appunti sono occupati.',
    'geteilt':
        'condivisa',
    'Geteilte ausblenden':
        'Nascondi condivise',
    'An: Clips, die der Editor für Discord exportiert hat, fehlen in der Liste. Sie tragen das Schild „geteilt“ und bleiben im Ordner „Clips“.':
        "Attivo: le clip che l'editor ha esportato per Discord non compaiono nell'elenco. Hanno l'etichetta «condivisa» e restano nella cartella «Clips».",
    'vom letzten Mal':
        "dall'ultima volta",
    "Nur in diesem Clip löschen": "Elimina solo in questa clip",
    "Entfernen, auch für die nächsten Clips.": "Rimuovi, anche per le prossime clip.",
    'Ein gemerkter Kasten stammt aus einer älteren Version – bitte prüfen, ob er hier richtig liegt. Einmal verschoben gilt er für jedes Bildformat.':
        "Un riquadro memorizzato viene da una versione precedente: controlla che qui sia nel punto giusto. Una volta spostato, vale per ogni formato dell'immagine.",
    'Kasten nur in diesem Clip entfernt – beim nächsten ist er wieder da.':
        "Riquadro rimosso solo in questa clip: nella prossima c'è di nuovo.",
    "Kasten entfernt, auch für die nächsten Clips.": "Riquadro rimosso, anche per le prossime clip.",
    'Art (alle Kästen)':
        'Tipo (tutti i riquadri)',
    'Der markierte Kasten gilt erst ab dem Bild am Abspielkopf – z. B. wenn ein Name erst später erscheint.':
        "Il riquadro selezionato vale solo dall'immagine alla testina in poi – ad es. quando un nome compare solo più tardi.",
    'Der markierte Kasten gilt nur bis zum Bild am Abspielkopf.':
        "Il riquadro selezionato vale solo fino all'immagine alla testina.",
    'Der markierte Kasten gilt wieder für die ganze Aufnahme.':
        "Il riquadro selezionato vale di nuovo per l'intera registrazione.",
    'Kasten {n} gilt von {a} bis {b} der Aufnahme.':
        'Il riquadro {n} vale da {a} a {b} della registrazione.',
    'Kasten {n} gilt für die ganze Aufnahme.':
        "Il riquadro {n} vale per l'intera registrazione.",
    'Am Anfang der Aufnahme gibt es kein „bis hier“.':
        "All'inizio della registrazione non c'è un «fino a qui».",
    '{n} davon nur zeitweise.':
        '{n} di essi solo per un certo tempo.',
    'Zurückspringen / Anhalten / Abspielen – L mehrmals: ×2, ×4':
        'Indietro / stop / riproduci – premi di nuovo L: ×2, ×4',
    'Vollbild an / aus':
        'Schermo intero on / off',
    'Clip beginnt / endet am Abspielkopf':
        'La clip inizia / finisce alla testina',
    'S oder Strg+B':
        'S o Ctrl+B',
    'Clip am Abspielkopf teilen':
        'Dividi la clip alla testina',
    'Entf':
        'Canc',
    "Markierten Clip oder Bereich löschen": "Elimina la clip o l’intervallo selezionato",
    'Hinein- / herauszoomen':
        'Zoom avanti / indietro',
    'Strg+0':
        'Ctrl+0',
    'Ganze Zeitleiste zeigen':
        "Mostra l'intera timeline",
    'Auswählen':
        'Seleziona',
    'Bildausschnitt':
        'Ritaglia',
    'Abbrechen, Werkzeug oder Auswahl aufheben – schliesst nie':
        'Annulla, esci dallo strumento o svuota la selezione – non chiude mai',
    'Strg+W':
        'Ctrl+W',
    'Editor schliessen':
        "Chiudi l'editor",
    'Abgebrochen.':
        'Annullato.',
    'Esc schliesst den Editor nicht – schliessen mit × oder Strg+W.':
        "Esc non chiude l'editor – chiudilo con × o Ctrl+W.",
    'Strg+Z / Strg+Y':
        'Ctrl+Z / Ctrl+Y',
    'Rückgängig / Wiederholen':
        'Annulla / ripeti',
    'Strg+S':
        'Ctrl+S',
    'Projekt speichern':
        'Salva progetto',
    'Strg+E':
        'Ctrl+E',
    'Diese Übersicht ein / aus':
        'Questa panoramica on / off',
    'In der Statistik zeigen':
        'Mostra nelle statistiche',
    'Aufnahme dieser Runde öffnen':
        'Apri la registrazione di questo round',
    'Runde markieren: Rolle, Farming, Killer oder Map korrigieren, löschen – oder Rechtsklick. Doppelklick zeigt die Aufnahme.':
        'Seleziona un round: correggi ruolo, farming, Killer o mappa, elimina – oppure clic destro. Il doppio clic mostra la registrazione.',
    'OBS-Passwort ist auf diesem PC/Benutzerkonto nicht lesbar – bitte neu eingeben.':
        'La password di OBS non può essere letta su questo PC/account utente – inseriscila di nuovo.',
    'Als neues Projekt speichern':
        'Salva come nuovo progetto',
    'Autosave aus':
        'Salvataggio automatico off',
    'Bereich übernehmen':
        "Prendi l'intervallo",
    'Bereich übernommen – Strg+Z stellt das Projekt wieder her.':
        'Intervallo preso – Ctrl+Z riporta il progetto.',
    'Das Projekt wurde ausserhalb geändert oder liegt doppelt vor. Deine Fassung liegt unter Sicherungen und lokal.':
        'Il progetto è stato modificato fuori da Fog Scout o esiste due volte. La tua versione è conservata in Sicherungen e in locale.',
    'Die Aufnahme konnte nicht geprüft werden.':
        'Impossibile controllare la registrazione.',
    'Die Aufnahme liegt nur in der Cloud – die Prüfung würde sie ganz herunterladen.':
        'La registrazione è solo nel cloud – controllarla la scaricherebbe tutta.',
    'Die Aufnahme passt nicht zum gespeicherten Projekt (ihr Inhalt ist anders). Es wurde nicht geladen.':
        'La registrazione non corrisponde al progetto salvato (il suo contenuto è diverso). Non è stata caricata.',
    'Die Clips des Projekts waren unlesbar – der Standardclip wird gezeigt.':
        'Le clip del progetto erano illeggibili – viene mostrata la clip predefinita.',
    'Die Projektdatei ist unlesbar und wurde nicht geladen.':
        'Il file del progetto è illeggibile e non è stato caricato.',
    'Die Projektdatei wurde ausserhalb von Fog Scout gelöscht oder verschoben. Dein Stand ist lokal gesichert.':
        'Il file del progetto è stato eliminato o spostato fuori da Fog Scout. Il tuo stato è conservato in locale.',
    'Die Projektdatei wurde umbenannt. Dein Stand ist lokal gesichert.':
        'Il file del progetto è stato rinominato. Il tuo stato è conservato in locale.',
    'Dieses Projekt ist schon in einem anderen Fenster offen – hier wird nichts gespeichert.':
        "Questo progetto è già aperto in un'altra finestra – qui non viene salvato nulla.",
    'Editor-Projekte automatisch speichern':
        "Salva automaticamente i progetti dell'editor",
    'Editor-Projekte nicht gesichert':
        "Progetti dell'editor non messi al sicuro",
    'Editor-Projekte werden noch gesichert …':
        "Messa al sicuro dei progetti dell'editor in corso …",
    'Editor: automatisches Speichern an.':
        'Editor: salvataggio automatico attivo.',
    'Editor: automatisches Speichern aus – Strg+S speichert das Projekt.':
        'Editor: salvataggio automatico disattivato – Ctrl+S salva il progetto.',
    'Eine wählen …':
        'Scegline uno …',
    'Erneut prüfen':
        'Controlla di nuovo',
    'Es gibt ein Projekt zu einer gleichnamigen, aber veränderten Aufnahme.':
        'Esiste un progetto per una registrazione con lo stesso nome che è cambiata.',
    "In diesem Bild ist kein Kasten zu sehen.": "In questa immagine non si vede nessun riquadro.",
    "Dieser Schnitt ist bearbeitet ({n} Clips). Den Bereich aus der Vorschau ({a}–{b}) übernehmen ersetzt ihn.": "Questo montaggio è stato modificato ({n} clip). Prendere l'intervallo dall'anteprima ({a}–{b}) lo sostituisce.",
    "Schnitt behalten": "Mantieni il montaggio",
    'Für diese Aufnahme gibt es ein gespeichertes Projekt ({n} Clips). Den Bereich aus der Vorschau ({a}–{b}) übernehmen ersetzt seine Clips.':
        "Questa registrazione ha un progetto salvato ({n} clip). Prendere l'intervallo dall'anteprima ({a}–{b}) sostituisce le sue clip.",
    'Gespeichertes Projekt gefunden – die Aufnahme wird geprüft.':
        'Trovato un progetto salvato – la registrazione viene controllata.',
    'Kein Projekt':
        'Nessun progetto',
    'Kein Projekt – Strg+S legt ein neues an.':
        'Nessun progetto – Ctrl+S ne crea uno nuovo.',
    'Keine öffnen':
        'Non aprire nessuno',
    'Laden':
        'Carica',
    'Lokal gesicherter Stand eines fehlenden Projekts gefunden.':
        'Trovato uno stato conservato in locale di un progetto mancante.',
    'Mindestens ein Editor-Stand ist weder im Projekt noch lokal gesichert (Speichern hängt oder der Ordner ist nicht erreichbar). Trotzdem beenden? Die ungesicherten Änderungen gehen dann verloren.':
        "Almeno uno stato dell'editor non è né nel suo progetto né conservato in locale (il salvataggio si blocca o la cartella non è raggiungibile). Uscire comunque? Le modifiche non messe al sicuro andranno perse.",
    'Neu beginnen':
        'Ricomincia',
    'Neuerer Stand aus der lokalen Rettungskopie geladen.':
        'Caricato uno stato più recente dalla copia di salvataggio locale.',
    'Neues Projekt':
        'Nuovo progetto',
    'Nicht laden':
        'Non caricare',
    'Nicht schliessen':
        'Non chiudere',
    'Nicht wiederherstellen':
        'Non ripristinare',
    'Nichts tun':
        'Non fare nulla',
    'Ohne Prüfung laden':
        'Carica senza controllare',
    'Projekt aus Fog Scout 1.17 oder älter gefunden (gleicher Name, gleiche Grösse).':
        'Trovato un progetto di Fog Scout 1.17 o precedente (stesso nome, stessa dimensione).',
    'Projekt aus neuerer Version – wird nicht überschrieben':
        'Progetto di una versione più recente – non sovrascritto',
    'Projekt behalten':
        'Mantieni il progetto',
    'Projekt geöffnet – der Bereich aus der Vorschau wurde nicht übernommen.':
        "Progetto aperto – l'intervallo dall'anteprima non è stato preso.",
    'Projekt nicht gespeichert und keine Rettungskopie möglich: {why}':
        'Progetto non salvato e nessuna copia di salvataggio possibile: {why}',
    'Projekt wiederherstellen':
        'Ripristina il progetto',
    'Projekt wird gespeichert …':
        'Salvataggio del progetto …',
    'Projekt wird gesucht …':
        'Ricerca del progetto …',
    'Prüfen':
        'Controlla',
    'Prüft Aufnahme …':
        'Controllo della registrazione …',
    'Prüft Aufnahme … {p} %':
        'Controllo della registrazione … {p} %',
    'Speichern und schliessen':
        'Salva e chiudi',
    'Trotzdem laden':
        'Carica comunque',
    'Trotzdem schliessen':
        'Chiudi comunque',
    'Ungespeicherte Änderungen von {when} gefunden.':
        'Trovate modifiche non salvate del {when}.',
    'Ungespeicherte Änderungen.':
        'Modifiche non salvate.',
    'Update wartet: Editor-Projekte werden gesichert …':
        "L'aggiornamento attende: messa al sicuro dei progetti dell'editor in corso …",
    'Verwerfen und schliessen':
        'Scarta e chiudi',
    'Wiederherstellen':
        'Ripristina',
    'Zu dieser Aufnahme gibt es ein Projekt, das nie vollständig geprüft wurde. Anfang, Ende und Grösse stimmen; ob es die ganze Aufnahme ist, kann Fog Scout nicht bestätigen.':
        "Questa registrazione ha un progetto mai controllato del tutto. Inizio, fine e dimensione corrispondono; se sia l'intera registrazione, Fog Scout non può confermarlo.",
    'Zuordnung nicht geprüft':
        'Assegnazione non controllata',
    '{n} Projektdateien passen zu dieser Aufnahme – keine wurde geöffnet.':
        '{n} file di progetto corrispondono a questa registrazione – nessuno è stato aperto.',
    '● Änderungen':
        '● Modifiche',
    '⚠ Mehrere Projektdateien – Auswahl nötig':
        '⚠ Più file di progetto – scegline uno',
    '⚠ Nicht gespeichert – {why}':
        '⚠ Non salvato – {why}',
    '⚠ Nicht im Projekt gespeichert – lokal gesichert':
        '⚠ Non salvato nel progetto – conservato in locale',
    '⚠ Projekt ausserhalb geändert':
        "⚠ Progetto modificato dall'esterno",
    '⚠ Projektdatei fehlt – Änderungen nur lokal gesichert':
        '⚠ File di progetto mancante – modifiche conservate solo in locale',
    '⚠ Speichern hängt':
        '⚠ Il salvataggio si blocca',
    '✓ Gespeichert {at}':
        '✓ Salvato {at}',
    'Der grosse Editor speichert sein Projekt von selbst (1,5 s nach einer Änderung, nie während du ziehst) – mit Sicherungen und einer lokalen Kopie, falls die Projektdatei nicht schreibbar ist. Aus: nur Strg+S schreibt das Projekt; dazwischen hält der Editor einen lokalen Wiederherstellungsstand.':
        "Il grande editor salva il suo progetto da solo (1,5 s dopo una modifica, mai mentre trascini) – con backup e una copia locale nel caso il file di progetto non possa essere scritto. Off: solo Ctrl+S scrive il progetto; nel frattempo l'editor conserva uno stato di recupero locale.",
    'Auf alle Clips':
        'A tutte le clip',
    'Bild bei {at} der Aufnahme · {length} s ohne Ton':
        'Immagine a {at} della registrazione · {length} s senza audio',
    'Den Ausschnitt am Anfang des Clips in der Vorschau ziehen – dazwischen fährt die Kamera gleichmässig.':
        "Trascina la cornice all'inizio della clip nell'anteprima – nel mezzo la telecamera si muove in modo uniforme.",
    'Den Ausschnitt am Ende des Clips in der Vorschau ziehen.':
        "Trascina la cornice alla fine della clip nell'anteprima.",
    'Der Clip zeigt wieder das ganze Bild.':
        "La clip mostra di nuovo l'intera immagine.",
    'Effekte entfernen':
        'Rimuovi effetti',
    'Ein fester Ausschnitt: Start und Ende gleich – der End-Ausschnitt folgt dem Start.':
        'Una cornice fissa: inizio e fine uguali – la cornice finale segue quella iniziale.',
    'End-Ausschnitt':
        'Cornice finale',
    'Farbe auf alle {n} Clips übernommen.':
        'Colore applicato a tutte le {n} clip.',
    'Heller oder dunkler – nur dieser Clip.':
        'Più chiaro o più scuro – solo questa clip.',
    'Helligkeit, Kontrast und Sättigung dieses Clips wieder wie aufgenommen.':
        'Luminosità, contrasto e saturazione di questa clip di nuovo come registrati.',
    'Hält das Bild am Abspielkopf so lange an wie eingestellt (Taste P) – ohne Ton.':
        "Tiene ferma l'immagine alla testina per il tempo impostato (tasto P) – senza audio.",
    'Kräftigere oder blassere Farben, ganz links schwarz-weiss – nur dieser Clip.':
        'Colori più intensi o più pallidi, tutto a sinistra bianco e nero – solo questa clip.',
    'Mehr oder weniger Kontrast – nur dieser Clip.':
        'Più o meno contrasto – solo questa clip.',
    'Ohne Bewegung':
        'Nessun movimento',
    'Rückwärts':
        "All'indietro",
    'Rückwärts geht bis {n} s je Clip – diesen Clip vorher teilen.':
        "All'indietro funziona fino a {n} s per clip – prima dividi questa clip.",
    'Spielt den Clip rückwärts ab, auch den Ton. Bei dieser Aufnahme höchstens {n} s je Clip (sonst braucht ffmpeg zu viel Arbeitsspeicher).':
        "Riproduce la clip all'indietro, anche l'audio. Per questa registrazione al massimo {n} s per clip (altrimenti ffmpeg richiede troppa memoria).",
    'Standbild am Abspielkopf einfügen':
        'Inserisci un fermo immagine alla testina',
    'Standbild einfügen':
        'Inserisci fermo immagine',
    'Standbild eingefügt: {n} s ohne Ton.':
        'Fermo immagine inserito: {n} s senza audio.',
    'Standbild hier einfügen':
        'Inserisci fermo immagine qui',
    'Standbild – Clip {n} von {total}':
        'Fermo immagine – clip {n} di {total}',
    'Start-Ausschnitt':
        'Cornice iniziale',
    'Wie lange ein Standbild steht – für ein neues, oder für das markierte Standbild.':
        'Quanto dura un fermo immagine – per uno nuovo o per quello selezionato.',
    'Zoom':
        'Zoom',
    'Zoom entfernen':
        'Rimuovi zoom',
    'Zoom: Ausschnitt in der Vorschau ziehen oder an den Ecken grösser/kleiner ziehen – Esc beendet.':
        "Zoom: trascina la cornice nell'anteprima o tira i suoi angoli per ingrandirla/rimpicciolirla – Esc termina.",
    '{n}  Standbild {length} s':
        '{n}  Fermo immagine {length} s',
    'Übernimmt Helligkeit, Kontrast und Sättigung dieses Clips für alle Clips auf der Zeitleiste (ein Schritt, Strg+Z macht ihn rückgängig).':
        'Applica luminosità, contrasto e saturazione di questa clip a tutte le clip della timeline (un passo, Ctrl+Z lo annulla).',
    'Als Short anzeigen':
        'Mostra come short',
    'Beginnt hier':
        'Inizia qui',
    'Der Text erscheint ab dem Abspielkopf {n} s lang unten im Short.':
        'Il testo si vede dalla testina per {n} s in fondo allo short.',
    'Der markierte Untertitel beginnt am Abspielkopf.':
        'Il sottotitolo selezionato inizia alla testina.',
    'Der markierte Untertitel endet am Abspielkopf.':
        'Il sottotitolo selezionato finisce alla testina.',
    'Die Vorschau zeigt das fertige Hochformat mit Titel und Untertiteln – Zeichnungen und Zensur sind im Export drin, hier nicht zu sehen.':
        "L'anteprima mostra il video verticale finito con titolo e sottotitoli – disegni e censura sono nell'esportazione, non mostrati qui.",
    'Dieser Schnitt hat zu viele Teile, Zeichnungen oder Untertitel für einen Export – auf zwei Exporte verteilen.':
        'Questo montaggio ha troppe parti, disegni o sottotitoli per una sola esportazione: dividilo in due esportazioni.',
    'Ein Short ist höchstens {limit} min lang, dieser Schnitt {seconds} s – kürzer schneiden.':
        'Uno short dura al massimo {limit} min, questo montaggio {seconds} s – accorcialo.',
    'Endet hier':
        'Finisce qui',
    'Entfernen':
        'Rimuovi',
    'Entfernt den markierten Untertitel.':
        'Rimuove il sottotitolo selezionato.',
    'Erst den Text des Untertitels eingeben.':
        'Inserisci prima il testo del sottotitolo.',
    'Hochformat 1080×1920 für YouTube Shorts und TikTok, höchstens 3 min':
        'Verticale 1080×1920 per YouTube Shorts e TikTok, al massimo 3 min',
    'Schriftgrösse des Titels.':
        'Dimensione carattere del titolo.',
    'Short / TikTok (9:16)':
        'Short / TikTok (9:16)',
    'Short 1080×1920, {fps} fps':
        'Short 1080×1920, {fps} fps',
    'Text eingeben, dann „Untertitel am Abspielkopf“':
        'Inserisci il testo, poi «Sottotitolo alla testina»',
    'Titel':
        'Titolo',
    'Titel oben (leer = keiner)':
        'Titolo in alto (vuoto = nessuno)',
    'Unscharfer Hintergrund':
        'Sfondo sfocato',
    'Unscharfer Hintergrund: das ganze Spielbild in der Mitte, oben und unten dasselbe Bild unscharf. Zuschnitt: die Mitte (oder der 9:16-Ausschnitt unter Bild) füllt das Hochformat.':
        "Sfondo sfocato: l'intera immagine di gioco al centro, la stessa immagine sfocata sopra e sotto. Ritaglio: il centro (o il ritaglio 9:16 in Immagine) riempie il formato verticale.",
    'Untertitel':
        'Sottotitoli',
    'Untertitel am Abspielkopf':
        'Sottotitolo alla testina',
    'Zuschnitt 9:16':
        'Ritaglio 9:16',
    'gross':
        'grande',
    'klein':
        'piccolo',
    'mittel':
        'medio',
    '⚠ länger als {n} min – so nicht exportierbar':
        '⚠ più lungo di {n} min – non esportabile così',
    '(Datei fehlt – wird nicht exportiert)':
        '(file mancante – non esportato)',
    'Beginnt am Abspielkopf':
        'Inizia alla testina',
    'Der Spielton wird von selbst leiser, solange Musik läuft – „stark“ drückt ihn am meisten. Aus: beide gleich laut wie eingestellt.':
        "L'audio del gioco si abbassa da solo mentre suona la musica – «forte» lo abbassa di più. Off: entrambi al volume impostato.",
    'Der markierte Ton-Clip beginnt am Abspielkopf.':
        'La clip audio selezionata inizia alla testina.',
    'Die Musik wird am Anfang des Clips lauter.':
        "La musica entra in dissolvenza all'inizio della clip.",
    'Die Musik wird zum Ende des Clips leiser.':
        'La musica sfuma verso la fine della clip.',
    'Die Vorschau spielt die Musik mit – Standbilder sind in der Vorschau still, im Export läuft die Musik weiter.':
        "L'anteprima riproduce anche la musica – i fermi immagine sono muti nell'anteprima, nell'esportazione la musica continua.",
    'Eine eigene Ton- oder Videodatei (Musik, Kommentar) am Abspielkopf auf die Spur A2 legen – oder die Datei direkt auf A2 ziehen.':
        'Metti un tuo file audio o video (musica, commento) sulla traccia A2 alla testina – oppure trascina il file su A2.',
    'Höchstens {n} Ton-Clips.':
        'Al massimo {n} clip audio.',
    'Kein Ton in {file}.':
        'Nessun audio in {file}.',
    'Keine Ton- oder Videodatei: {file}':
        'Non è un file audio o video: {file}',
    'Lautstärke':
        'Volume',
    'Lautstärke der ganzen Spur A2.':
        "Volume dell'intera traccia A2.",
    'Lautstärke des Spieltons im fertigen Clip.':
        "Volume dell'audio del gioco nella clip finita.",
    'Lautstärke nur dieses Ton-Clips.':
        'Volume solo di questa clip audio.',
    'Lese {file} …':
        'Lettura di {file} …',
    'Musik aus':
        'Uscita musica',
    'Musik ein':
        'Entrata musica',
    'Musik hinzufügen':
        'Aggiungi musica',
    'Musik hinzufügen …':
        'Aggiungi musica …',
    'Musik oder Kommentar hierher ziehen – oder Rechtsklick „Musik hinzufügen …“':
        'Trascina qui musica o commento – oppure clic destro «Aggiungi musica …»',
    'Nimmt den markierten Ton-Clip von der Spur A2 – die Datei bleibt.':
        'Toglie la clip audio selezionata dalla traccia A2 – il file resta.',
    'Noch keine Musik – Spielton wie aufgenommen.':
        'Ancora nessuna musica – audio del gioco come registrato.',
    'Spielton':
        'Audio del gioco',
    'Spielton unter Musik':
        'Gioco sotto la musica',
    'Ton und Video':
        'Audio e video',
    'Ton-Clip entfernen':
        'Rimuovi clip audio',
    'Ton-Clip {file} entfernt – die Datei bleibt.':
        'Clip audio {file} rimossa – il file resta.',
    'leicht':
        'leggero',
    'stark':
        'forte',
    '{file} liegt auf A2 ab {at} – der Spielton wird darunter leiser.':
        "{file} è su A2 da {at} – l'audio del gioco si abbassa sotto di essa.",
    '{file}: {start} – {end} der Datei, im Clip ab {at}':
        '{file}: {start} – {end} del file, nella clip da {at}',
    '{n} Ton-Clip(s) auf A2.':
        '{n} clip audio su A2.',
    'Als Montage öffnen …':
        'Apri come montaggio …',
    "Anderes Bildformat: Die Zensur-Kästen verdecken hier je zwei Stellen, die der ersten Aufnahme und die umgerechnete – bitte prüfen.":
        "Formato immagine diverso: qui ogni riquadro di censura copre due punti, quello della prima registrazione e quello convertito – controlla.",
    'Andere Grösse ({w}×{h}) – im Export mit schwarzen Rändern eingepasst.':
        "Dimensione diversa ({w}×{h}) – adattata con bordi neri nell'esportazione.",
    'Aufnahme fehlt oder ist nicht lesbar: {file}':
        'Registrazione mancante o illeggibile: {file}',
    'Eine Montage übernimmt keinen Bereich aus der Vorschau.':
        "Un montaggio non prende alcun intervallo dall'anteprima.",
    'Erst wenn das Projekt geladen ist.':
        'Solo quando il progetto è caricato.',
    'Für eine Montage mindestens zwei Videos markieren.':
        'Seleziona almeno due video per un montaggio.',
    'Höchstens {n} Aufnahmen in einer Montage.':
        'Al massimo {n} registrazioni in un montaggio.',
    'Jetzt eine Montage – sie wird unter Clips → Montagen gespeichert. Das Projekt der Runde bleibt, wie es zuletzt gespeichert war.':
        "Ora è un montaggio – viene salvato in Clips → Montagen. Il progetto del round resta com'era all'ultimo salvataggio.",
    'Montage aus {n} Aufnahmen':
        'Montaggio di {n} registrazioni',
    'Montage nicht zu öffnen – ihre erste Aufnahme fehlt: {file}':
        'Impossibile aprire il montaggio – manca la sua prima registrazione: {file}',
    'Montage {date}':
        'Montaggio {date}',
    'Nicht gefunden: {files} – ihre Clips sind rot, Exportieren geht erst, wenn sie entfernt sind.':
        "Non trovati: {files} – le loro clip sono rosse; l'esportazione funziona una volta rimosse.",
    'Nur lesen':
        'Sola lettura',
    'Trotzdem verwenden':
        'Usa comunque',
    'Video nicht lesbar: {file}':
        'Video illeggibile: {file}',
    '{file} ist nicht mehr dieselbe Aufnahme wie beim Speichern.':
        '{file} non è più la stessa registrazione di quando è stato salvato.',
    '{file}: {n} Clip(s) angehängt.':
        '{file}: {n} clip aggiunte.',
    'Audiomediathek':
        'Libreria audio',
    'Audiomediathek im Browser geöffnet – heruntergeladene Titel erscheinen im Abschnitt Ton, sobald du zurück im Editor bist.':
        "Audio Library aperta nel browser – i brani scaricati compaiono nella sezione Audio appena torni nell'editor.",
    'Neu im Download-Ordner – Klick legt sie am Abspielkopf auf A2:':
        'Nuovi nella cartella dei download – un clic lo mette su A2 alla testina:',
    'Öffnet YouTubes Audiomediathek im Browser: kostenlose Musik und Effekte, für Videos freigegeben (keine Content-ID-Ansprüche). Heruntergeladene MP3s erscheinen hier darunter.':
        'Apre la Audio Library di YouTube nel browser: musica ed effetti gratuiti, liberi per i video (nessun reclamo Content ID). Gli MP3 scaricati compaiono qui sotto.',
    'Status, aktuelle Map und deine Runden auf einen Blick':
        'Stato, mappa attuale e i tuoi round in sintesi',
    'Alle Callout-Karten – ansehen, von Hand einblenden, eigene Bilder und Notizen':
        'Tutte le mappe callout – guardale, mostrane una a mano, immagini e note personali',
    'Was im Spiel erscheint, wo und wie gross':
        'Cosa compare nel gioco, dove e quanto grande',
    'Deine Runden, Kills und Wartezeiten – nur auf diesem PC gespeichert':
        'I tuoi round, uccisioni e tempi di attesa – salvati solo su questo PC',
    'Runden, Clips und Screenshots – abspielen, schneiden, aufräumen':
        'Round, clip e screenshot – riproduci, taglia, riordina',
    'Alles, was Fog Scout tut – suchen mit Strg+F':
        'Tutto ciò che fa Fog Scout – cerca con Ctrl+F',
    'Was das Programm gemacht hat – zum Nachlesen und für die Fehlersuche':
        'Cosa ha fatto il programma – da consultare e per la risoluzione problemi',
    'Übersicht öffnen':
        'Apri la panoramica',
    'Funktionen':
        'Funzioni',
    'aktiv':
        'attivo',
    'wartet auf DBD':
        'in attesa di DBD',
    'nimmt auf':
        'in registrazione',
    'verbunden':
        'connesso',
    'verbindet …':
        'connessione …',
    'Fehler – Details im Log':
        'Errore – dettagli nel log',
    'nur unter Windows':
        'Solo Windows',
    'HWiNFO fehlt':
        'HWiNFO mancante',
    'Mediensteuerung nicht verfügbar':
        'Controllo multimediale non disponibile',
    'Anmeldung nötig':
        'Accesso necessario',
    'keine Client-ID':
        'nessun client ID',
    'Suche leeren':
        'Cancella ricerca',
    'Runden · BP/h erst mit Match-Daten':
        'round · BP/h richiede i dati partita',
    'Verbindung prüfen …':
        'Controlla connessione …',
    '{n} Marken':
        '{n} segni',
    '1 Marke':
        '1 segno',
    'Keine Aufnahme passt zu den Filtern oben.':
        'Nessuna registrazione corrisponde ai filtri sopra.',
    'Kein Clip passt zu den Filtern oben.':
        'Nessuna clip corrisponde ai filtri sopra.',
    'Keine Zeilen – das Log ist leer, oder Suche und Kategorien blenden alles aus.':
        'Nessuna riga – il log è vuoto, oppure la ricerca e le categorie nascondono tutto.',
    'OBS nicht verbunden':
        'OBS non connesso',
    'Kills, Entkommen und Bloodpoints zählen hier ohne Custom Games – die Rolle „Custom Games“ zeigt sie.':
        'Qui uccisioni, fughe e Punti Sangue contano senza partite personalizzate – il ruolo «Partite personalizzate» le mostra.',
    'Keine Runden in dieser Auswahl – „Filter zurücksetzen“ zeigt wieder alle.':
        'Nessun round in questa selezione – «Ripristina filtri» li mostra di nuovo tutti.',
    'In dieser Auswahl ist keine Runde einem Match der Stats-Seite zugeordnet – darum fehlen Kills, Entkommen und Bloodpoints.':
        'Nessun round di questa selezione è collegato a una partita della pagina statistiche – per questo mancano uccisioni, fughe e Punti Sangue.',
    'Kills, Entkommen und Bloodpoints kommen von der Stats-Seite – dafür einmal die Match-Daten einrichten.':
        'Uccisioni, fughe e Punti Sangue arrivano dalla pagina statistiche – per questo configura una volta i dati partita.',
    'Nicht gezählt: {n} × Rundenende nicht erkannt (die nächste Map kam, bevor das Ende erkannt wurde). Zuletzt: {map}, {when}.':
        'Non contati: {n} × fine round non rilevata (la mappa successiva è arrivata prima che la fine fosse rilevata). Ultimo: {map}, {when}.',
    '{n} × ohne Fog Scout gespielt, aus den Match-Daten gezählt. „Heute“ zählt sie nicht mit. Farming wird hier an kurzen Serien gegen dieselben Gegner, vollen Punkten und eingetragenen Farming-Gegnern erkannt.':
        '{n} × giocate senza Fog Scout, contate dai dati delle partite. «Oggi» non le conta. Il farming qui si riconosce da serie brevi contro gli stessi avversari, punteggi pieni e partner di farming inseriti.',
    '{n} × Rundenende nicht erkannt, aber mit der Dauer laut Stats-Seite gezählt.':
        '{n} × fine round non rilevata, ma contata con la durata dalla pagina statistiche.',
    '{n} × Map mitten im Match falsch erkannt (laut Stats-Seite lief da schon ein Match) – nicht gezählt. Zuletzt: {map}, {when}.':
        '{n} × mappa letta male a metà partita (la pagina statistiche aveva già una partita in corso) – non contati. Ultimo: {map}, {when}.',
    'Keine Map passt zu „{text}“. Gesucht wird in Map- und Realm-Namen aller Spielsprachen und in Abkürzungen.':
        'Nessuna mappa corrisponde a «{text}». La ricerca guarda i nomi di mappe e Realm in ogni lingua di gioco e le abbreviazioni.',
    'Leert das Suchfeld und zeigt wieder alle Maps.':
        'Svuota il campo di ricerca e mostra di nuovo tutte le mappe.',
    '{ki} hilft nur auf deinen Klick und schlägt nur vor – ausgeführt wird erst, was du bestätigst.\n1. „API-Key holen“ und den Key hier einfügen.\n2. „Guthaben aufladen“ – ein {ki}-Abo gilt hier nicht.\n3. Anhaken, wo {ki} helfen darf.':
        '{ki} aiuta solo con un tuo clic e propone soltanto – nulla viene eseguito finché non confermi.\n1. «Ottieni chiave API» e incolla qui la chiave.\n2. «Aggiungi credito» – un abbonamento {ki} qui non vale.\n3. Spunta dove {ki} può aiutare.',
    'Zeigt in der Musikkarte, was in Spotify als Nächstes kommt. Gelesen wird nur die Warteschlange.\n1. Im Developer-Dashboard „Create app“ anlegen (API „Web API“), als Redirect URI genau {uri}\n2. Die Client-ID hier einfügen.\n3. „Mit Spotify verbinden“.':
        'Mostra nella scheda musica cosa viene dopo in Spotify. Viene letta solo la coda.\n1. «Create app» nella developer dashboard (API «Web API»), con esattamente questo redirect URI: {uri}\n2. Incolla qui il Client ID.\n3. «Connetti a Spotify».',
    'Clips lädt Fog Scout von selbst hoch, Runden nur auf Wunsch – nie während Lobby oder Runde, höchstens 100 am Tag.\n1. In der Google Cloud Console ein Projekt anlegen und „YouTube Data API v3“ aktivieren.\n2. OAuth-Client „Desktop-App“ erstellen und den Zustimmungsbildschirm veröffentlichen.\n3. Die JSON-Datei hier laden, dann „Mit YouTube verbinden“.\nFür Playlists einmal neu verbinden.':
        'Fog Scout carica le clip da solo, i round solo su richiesta – mai in lobby o durante un round, al massimo 100 al giorno.\n1. Crea un progetto nella Google Cloud Console e attiva «YouTube Data API v3».\n2. Crea un client OAuth «App desktop» e pubblica la schermata di consenso.\n3. Carica qui il file JSON, poi «Connetti a YouTube».\nPer le playlist connettiti di nuovo una volta.',
    'Liest Client-ID und Client-Secret aus der Datei „client_secret_….json“, die Google nach dem Anlegen des OAuth-Clients zum Herunterladen anbietet („JSON herunterladen“). Die Datei wird nur gelesen und bleibt, wo sie ist; das Secret landet mit der Windows-Verschlüsselung in den Einstellungen (sonst gilt es nur bis zum Beenden).':
        "Legge client ID e client secret dal file «client_secret_….json» che Google offre da scaricare dopo aver creato il client OAuth («Scarica JSON»). Il file viene solo letto e resta dov'è; il secret va nelle impostazioni con la crittografia di Windows (altrimenti dura solo finché non esci).",
    'Öffnet die Google-Anmeldung im Browser (nur Recht „Videos hochladen“). Danach kommt der Browser auf 127.0.0.1 zurück und das Programm merkt sich die Freigabe mit der Windows-Verschlüsselung auf diesem PC (sonst nur bis zum Beenden). Dafür hört es nur während der Anmeldung einmal auf einem freien Port.':
        "Apre l'accesso Google nel browser (solo il diritto «caricare video»). Il browser torna poi a 127.0.0.1 e il programma conserva il consenso con la crittografia di Windows su questo PC (altrimenti solo finché non esci). Per farlo ascolta una volta su una porta libera, solo durante l'accesso.",
    'Öffnet die Spotify-Anmeldung im Browser. Nach dem Zustimmen kommt der Browser auf 127.0.0.1 zurück und das Programm merkt sich die Freigabe (mit der Windows-Verschlüsselung, nur auf diesem PC – sonst nur bis zum Beenden). Dafür hört es nur während der Anmeldung einmal auf diesem Port.':
        "Apre l'accesso Spotify nel browser. Dopo il tuo consenso, il browser torna a 127.0.0.1 e il programma conserva il consenso (con la crittografia di Windows, solo su questo PC – altrimenti solo finché non esci). Per farlo ascolta una volta su questa porta, solo durante l'accesso.",
    '({how})':
        '({how})',
    '{ki}: API-Key gilt nur bis zum Beenden – die Windows-Verschlüsselung ist nicht verfügbar, darum wird er nicht gespeichert.':
        '{ki}: la chiave API dura solo finché non esci – la crittografia di Windows non è disponibile, quindi non viene salvata.',
    '{ki}: Der gespeicherte Key ist auf diesem PC nicht lesbar – bitte neu eintragen oder „Key löschen“.':
        '{ki}: la chiave salvata non può essere letta su questo PC – inseriscila di nuovo o usa «Elimina chiave».',
    'OBS-Passwort gilt nur bis zum Beenden – die Windows-Verschlüsselung ist nicht verfügbar, darum wird es nicht gespeichert.':
        'La password di OBS dura solo finché non esci – la crittografia di Windows non è disponibile, quindi non viene salvata.',
    'OBS-Passwort ist nicht verschlüsselt gespeichert – die Windows-Verschlüsselung ist nicht verfügbar.':
        'La password di OBS è salvata senza crittografia – la crittografia di Windows non è disponibile.',
    'Spotify: verbunden – nur bis zum Beenden, die Windows-Verschlüsselung ist nicht verfügbar.':
        'Spotify: connesso – solo finché non esci, la crittografia di Windows non è disponibile.',
    'Unverschlüsselt gespeichert (von früher, die Windows-Verschlüsselung ist nicht verfügbar): {names}.':
        'Salvati senza crittografia (da prima, la crittografia di Windows non è disponibile): {names}.',
    'YouTube: Client-Secret gilt nur bis zum Beenden – die Windows-Verschlüsselung ist nicht verfügbar, darum wird es nicht gespeichert.':
        'YouTube: il client secret dura solo finché non esci – la crittografia di Windows non è disponibile, quindi non viene salvato.',
    'YouTube: verbunden – nur bis zum Beenden, die Windows-Verschlüsselung ist nicht verfügbar.':
        'YouTube: connesso – solo finché non esci, la crittografia di Windows non è disponibile.',
    'nur für diese Sitzung – die Windows-Verschlüsselung ist nicht verfügbar':
        'solo per questa sessione – la crittografia di Windows non è disponibile',
    'unverschlüsselt gespeichert (alt)':
        'salvato senza crittografia (vecchio)',
    'verschlüsselt gespeichert':
        'salvato con crittografia',
    'Befehlspalette':
        'Riquadro comandi',
    'Suchen':
        'Cerca',
    'Vorschläge':
        'Suggerimenti',
    'OBS-Verbindung':
        'Connessione OBS',
    'Port und Passwort von OBS stehen unter Verbindungen → OBS.':
        'Porta e password di OBS sono in Connessioni → OBS.',
    'Qualität: {word} – {mbps} Mbit/s bei {size}':
        'Qualità: {word} – {mbps} Mbit/s a {size}',
    'Qualität: Einstellungen prüfen':
        'Qualità: controlla le impostazioni',
    'Qualität: gemessen wird während einer Aufnahme':
        'Qualità: misurata durante la registrazione',
    '{words} (letzte Aufnahme)':
        '{words} (ultima registrazione)',
    'gut':
        'buona',
    'knapp':
        'al limite',
    'matschig':
        'impastata',
    'Einstellungen prüfen':
        'controlla le impostazioni',
    'Qualität verbessern …':
        'Migliora qualità …',
    'OBS-Werte zurücksetzen':
        'Ripristina valori OBS',
    'Aufnahmequalität':
        'Qualità di registrazione',
    'In OBS einstellen':
        'Imposta in OBS',
    'Empfohlen (in OBS einzustellen):':
        'Consigliato (imposta in OBS):',
    'Diese Werte lassen sich nur in OBS selbst einstellen – Fog Scout zeigt, wo.':
        'Questi valori si possono impostare solo in OBS stesso – Fog Scout mostra dove.',
    'Einstellen geht erst nach der Aufnahme.':
        'Le impostazioni si possono cambiare solo dopo la registrazione.',
    'Fog Scout stellt in OBS ein (die alten Werte werden gemerkt):':
        'Fog Scout imposta in OBS (i vecchi valori vengono conservati):',
    'Die OBS-Werte von vor „In OBS einstellen“ wiederherstellen?':
        'Ripristinare i valori di OBS di prima di «Imposta in OBS»?',
    'Nichts einzustellen.':
        'Niente da impostare.',
    'OBS nimmt gerade auf – Qualität erst nach der Aufnahme einstellen.':
        'OBS sta registrando – cambia la qualità dopo la registrazione.',
    'In OBS eingestellt – OBS einmal neu starten, damit alle Werte sicher gelten.':
        'Impostato in OBS – riavvia OBS una volta perché ogni valore abbia sicuramente effetto.',
    'OBS-Einstellungen zurückgesetzt.':
        'Impostazioni OBS ripristinate.',
    'OBS nimmt mit der Qualität „wie Stream“ bzw. „klein“ auf – „Kaum unterscheidbare Qualität“ ist viel schärfer.':
        'OBS registra con la qualità «uguale alla diretta» o «piccola» – «Qualità indistinguibile» è molto più nitida.',
    'OBS skaliert das Bild herunter ({base} → {out}) – das macht es weich.':
        "OBS riduce l'immagine ({base} → {out}) – questo la rende morbida.",
    'OBS nimmt mit {fps} Bildern pro Sekunde auf – 60 wirken in Bewegung viel klarer.':
        'OBS registra a {fps} fotogrammi al secondo – 60 appaiono molto più nitidi in movimento.',
    'Der CPU-Encoder kommt nicht mit (übersprungene Bilder) – den Encoder der Grafikkarte nehmen.':
        "L'encoder CPU non riesce a stare al passo (fotogrammi saltati) – usa l'encoder della scheda grafica.",
    'Die Bitrate ist für dieses Bild zu niedrig – die Ratensteuerung des Encoders auf CQP 18 stellen (siehe Anleitung).':
        "Il bitrate è troppo basso per questa immagine – imposta il controllo della frequenza dell'encoder su CQP 18 (vedi i passi).",
    'Die Bitrate reicht knapp – mit CQP 18 bleibt das Bild auch in schnellen Szenen scharf.':
        "Il bitrate basta appena – con CQP 18 l'immagine resta nitida anche nelle scene veloci.",
    'Ausgabeauflösung = Basisauflösung ({size})':
        'Risoluzione di uscita = risoluzione di base ({size})',
    'Bildrate 60':
        'Frequenza fotogrammi 60',
    'Aufnahmequalität „Kaum unterscheidbare Qualität“':
        'Qualità di registrazione «Qualità indistinguibile»',
    'Aufnahme nicht mehr herunterskalieren':
        'Smetti di ridimensionare la registrazione',
    'OBS → Einstellungen → Ausgabe (Modus „Einfach“) → Aufnahme:':
        'OBS → Impostazioni → Uscita (modalità «Semplice») → Registrazione:',
    'Aufnahmequalität: „Kaum unterscheidbare Qualität, große Dateigröße“':
        'Qualità di registrazione: «Qualità indistinguibile, file di grandi dimensioni»',
    'Encoder: Hardware (NVENC/AMD/QSV), wenn vorhanden':
        'Encoder: hardware (NVENC/AMD/QSV) se disponibile',
    'Aufnahmeformat: MKV oder Hybrid-MP4':
        'Formato di registrazione: MKV o MP4 ibrido',
    'Video: Ausgabeauflösung = Basisauflösung, Bildrate 60':
        'Video: risoluzione di uscita = risoluzione di base, frequenza fotogrammi 60',
    'OBS → Einstellungen → Ausgabe (Modus „Erweitert“) → Reiter „Aufnahme“:':
        'OBS → Impostazioni → Uscita (modalità «Avanzata») → scheda «Registrazione»:',
    'Video-Encoder: NVIDIA NVENC H.264 oder HEVC (nicht „Stream-Encoder verwenden“)':
        'Codificatore video: NVIDIA NVENC H.264 o HEVC (non «Usa il codificatore della diretta»)',
    'Ausgabe neu skalieren: aus':
        "Ridimensiona l'uscita: off",
    'x264: Frequenzsteuerung CRF, Wert 18, Voreinstellung veryfast':
        'x264: controllo frequenza CRF, valore 18, preset veryfast',
    'Frequenzsteuerung: CQP, CQ-Level 18 (HEVC 20)':
        'Controllo frequenza: CQP, livello CQ 18 (HEVC 20)',
    'Voreinstellung: P5: Langsam (gute Qualität), Tuning: Hohe Qualität, Mehrfachdurchlauf: zwei Durchläufe (Viertelauflösung)':
        'Preset: P5: lento (buona qualità), tuning: alta qualità, multipass: due passaggi (risoluzione a un quarto)',
    'Profil: high (HEVC: main), Keyframe-Intervall: 2 s':
        'Profilo: high (HEVC: main), intervallo fotogrammi chiave: 2 s',
    'Danach eine kurze Runde aufnehmen – die Karte zeigt die neue Bitrate.':
        'Poi registra un round breve – la scheda mostra il nuovo bitrate.',
    'Was die Aufnahme unscharf macht und wie OBS am besten eingestellt wird – was eine Anfrage setzen kann (Ausgabeauflösung, Bildrate, einfache Aufnahmequalität), stellt „In OBS einstellen“ ein, die alten Werte werden gemerkt.':
        'Cosa rende sfocata la registrazione e come configurare al meglio OBS – ciò che una richiesta può impostare (risoluzione di uscita, frequenza fotogrammi, qualità di registrazione semplice) lo imposta «Imposta in OBS», i vecchi valori vengono conservati.',
    'Stellt die OBS-Werte von vor „In OBS einstellen“ wieder her.':
        'Ripristina i valori di OBS di prima di «Imposta in OBS».',
    'Clips und Editor':
        'Clip ed editor',
    'Sicherung und Ordner':
        'Backup e cartelle',
    'Wann aufgenommen wird':
        'Quando registrare',
    'Video-Encoder: AMD HW H.264 oder HEVC (nicht „Stream-Encoder verwenden“)':
        'Codificatore video: AMD HW H.264 o HEVC (non «Usa il codificatore della diretta»)',
    'Frequenzsteuerung: CQP, QP-Werte 18 (HEVC 20)':
        'Controllo frequenza: CQP, valori QP 18 (HEVC 20)',
    'Voreinstellung: Qualität':
        'Preset: qualità',
    'Video-Encoder: QuickSync H.264 oder HEVC (nicht „Stream-Encoder verwenden“)':
        'Codificatore video: QuickSync H.264 o HEVC (non «Usa il codificatore della diretta»)',
    'Frequenzsteuerung: ICQ (oder CQP), Wert 18':
        'Controllo frequenza: ICQ (o CQP), valore 18',
    'Target Usage: TU1 bis TU4 – kleiner = bessere Qualität':
        'Target usage: da TU1 a TU4 – più basso = qualità migliore',
    'Video-Encoder: der Grafikkarten-Encoder (NVENC, AMF oder QuickSync), wenn OBS einen anbietet – sonst x264':
        "Codificatore video: l'encoder della scheda grafica (NVENC, AMF o QuickSync) se OBS ne offre uno – altrimenti x264",
    'Video-Encoder: einen eigenen wählen (nicht „Stream-Encoder verwenden“), am besten den der Grafikkarte, wenn OBS einen anbietet':
        'Codificatore video: scegline uno proprio (non «Usa il codificatore della diretta»), meglio quello della scheda grafica se OBS ne offre uno',
    'Frequenzsteuerung: gleichbleibende Qualität (CQP, CQ, ICQ oder CRF) um 18 statt einer festen niedrigen Bitrate':
        'Controllo frequenza: qualità costante (CQP, CQ, ICQ o CRF) intorno a 18 invece di un bitrate fisso basso',
    'Einschätzung aus Bitrate, Auflösung, Bildrate und Codec – Bildinhalt, Bewegung, Encoder-Voreinstellung und Quelle beeinflussen das Ergebnis.':
        "Una stima da bitrate, risoluzione, frequenza fotogrammi e codec – contenuto dell'immagine, movimento, preset dell'encoder e sorgente cambiano il risultato.",
    'Start und Meldungen':
        'Avvio e notifiche',
    'Fog Scout kann mit Windows starten und still im Infobereich (neben der Uhr) warten, bis DBD läuft. Die Lobby-Meldung sagt dir mit einem Ton, wenn ein Match gefunden wurde.':
        "Fog Scout può avviarsi con Windows e aspettare in silenzio nell'area di notifica (accanto all'orologio) finché DBD non è in esecuzione. La notifica della lobby ti avvisa con un suono quando è stata trovata una partita.",
    'Öffnet den Ordner mit Einstellungen, Runden, Log und Sicherungen im Explorer.':
        'Apre in Esplora file la cartella con impostazioni, round, log e backup.',
    'Aus – in Einstellungen → Verbindungen → {ki} „Bilder im Bild-Editor an {ki} schicken“ einschalten und einen API-Key eintragen.':
        "Off – attiva «Invia a {ki} le immagini nell'editor di immagini» in Impostazioni → Connessioni → {ki} e inserisci una chiave API.",
    'Ausschnitt ausserhalb des Bildes':
        "ritaglio fuori dall'immagine",
    'Bereich unkenntlich machen ({x} %, {y} %)':
        "Nascondi un'area ({x} %, {y} %)",
    'Bilder im Bild-Editor an {ki} schicken':
        "Invia a {ki} le immagini nell'editor di immagini",
    'Bilder können Spielernamen zeigen – sie gehen nur auf deinen Klick „Vorschlagen“ an {ki}, verkleinert und nur im Speicher; bereits zensierte Bereiche bleiben zensiert. Statistik-Fragen senden nur Zähler und Quoten je Rolle, Killer, Map, Region und Tageszeit – keine einzelne Runde, keine Namen von Spielern.':
        'Le immagini possono mostrare nomi dei giocatori – vanno a {ki} solo quando fai clic su «Suggerisci», rimpicciolite e solo in memoria; le aree già censurate restano censurate. Le domande sulle statistiche inviano solo conteggi e percentuali per ruolo, Killer, mappa, regione e ora del giorno – nessun singolo round, nessun nome di giocatore.',
    '{ki} hat keine Antwort gegeben.':
        '{ki} non ha dato alcuna risposta.',
    '{ki} zur Statistik fragen: „{q}“':
        'Chiedi a {ki} sulle statistiche: «{q}»',
    '{ki}: Key eingetragen, {ki} ist überall aus.':
        '{ki}: chiave inserita, {ki} è disattivato ovunque.',
    'Das Bild hat sich inzwischen geändert – bitte neu vorschlagen.':
        "Nel frattempo l'immagine è cambiata – chiedi di nuovo un suggerimento.",
    'Das Bild kann Spielernamen zeigen – es geht nur auf Klick an {ki} ({ki_host}), verkleinert und nur im Speicher.':
        "L'immagine può mostrare nomi dei giocatori – va a {ki} ({ki_host}) solo con un clic, rimpicciolita e solo in memoria.",
    'Das Bild lässt sich nicht für {ki} verkleinern.':
        "Impossibile rimpicciolire l'immagine per {ki}.",
    'Das Standbild liess sich nicht lesen – nichts gesendet.':
        'Impossibile leggere il fermo immagine – non è stato inviato nulla.',
    'Die Statistik liess sich nicht zusammenfassen – Details im Log.':
        'Impossibile riassumere le statistiche – dettagli nel log.',
    'Drehung ohne Winkel':
        'rotazione senza angolo',
    'Farbe ohne Werte':
        'colore senza valori',
    'Farbe: Helligkeit {b} %, Kontrast {c} %, Sättigung {s} %':
        'Colore: luminosità {b} %, contrasto {c} %, saturazione {s} %',
    'In der Suche Statistik-Fragen an {ki} stellen':
        'Fai domande a {ki} sulle statistiche nella ricerca',
    'Kasten ausserhalb des Bildes':
        "riquadro fuori dall'immagine",
    'Kippen':
        'Capovolgi verticalmente',
    'Noch keine Runden – {ki} hätte nichts zum Auswerten.':
        'Ancora nessun round – {ki} non avrebbe nulla da guardare.',
    'Zu wenige Runden – {ki} bekommt die Statistik erst ab {n} Runden.':
        'Troppo pochi round – {ki} riceve le statistiche solo da {n} round in su.',
    'Der Update-Ordner ist ein Link – Download abgelehnt.':
        'La cartella degli aggiornamenti è un collegamento – download rifiutato.',
    'YouTube: Anmeldung fehlgeschlagen ({error}) – Client-ID und Client-Secret prüfen und noch einmal „Mit YouTube verbinden“ klicken.':
        'YouTube: accesso non riuscito ({error}) – controlla ID client e client secret e fai clic ancora una volta su «Connetti a YouTube».',
    'Schickt deine Bitte und das Bild, wie es hier zu sehen ist (bereits zensierte Bereiche bleiben zensiert), an {ki}; nichts wird geändert, bevor du übernimmst.':
        "Invia a {ki} la tua richiesta e l'immagine come appare qui (le aree già censurate restano censurate); nulla cambia prima che tu lo applichi.",
    'Schickt die Frage und Zähler/Quoten deiner Runden an {ki} – keine einzelne Runde, keine Namen':
        'Invia a {ki} la domanda e conteggi/percentuali dei tuoi round – nessun singolo round, nessun nome',
    'Schickt zusätzlich das Bild an der Abspielposition (verkleinert, bereits zensierte Bereiche bleiben zensiert) – damit kann {ki} z. B. Namen zensieren. Das Bild kann Spielernamen zeigen.':
        "Invia anche l'immagine alla testina (rimpicciolita, le aree già censurate restano censurate) – così {ki} può, ad esempio, censurare i nomi. L'immagine può mostrare nomi dei giocatori.",
    'Spiegeln':
        'Specchia',
    'Spiegeln ohne Richtung':
        'specchiatura senza direzione',
    'Standbild mitsenden':
        'Invia anche un fermo immagine',
    'Standbilder aus Aufnahmen im Clip-Editor an {ki} schicken':
        "Invia a {ki} fermi immagine dalle registrazioni nell'editor di clip",
    'Um {deg}° drehen':
        'Ruota di {deg}°',
    'Vergisst den Vorschlag; das Bild bleibt, wie es ist.':
        "Dimentica il suggerimento; l'immagine resta com'è.",
    'Zensur nur mit Standbild':
        'censura solo con un fermo immagine',
    'Zensur: {style}':
        'Censura: {style}',
    'Zuschneiden auf {w} × {h} %':
        'Ritaglia a {w} × {h} %',
    'unbekannte Art der Zensur':
        'tipo di censura sconosciuto',
    'unbekannter Schritt':
        'passo sconosciuto',
    'z. B. Spielernamen verpixeln, auf 16:9 zuschneiden, etwas heller':
        "ad es. pixela i nomi dei giocatori, ritaglia a 16:9, un po' più chiara",
    'zu viele Kästen':
        'troppi riquadri',
    'Zeigt im Bild-Editor den Reiter „{ki}“: Du schreibst, was mit dem Bild passieren soll (Namen verpixeln, zuschneiden, heller), und auf „Vorschlagen“ gehen Bitte und Bild verkleinert an {ki}. Das Bild kann Spielernamen zeigen; bereits zensierte Bereiche bleiben zensiert.':
        "Mostra la scheda «{ki}» nell'editor di immagini: scrivi cosa deve succedere all'immagine (pixelare nomi, ritagliare, schiarire) e con «Suggerisci» la tua richiesta e l'immagine rimpicciolita vanno a {ki}. L'immagine può mostrare nomi dei giocatori; le aree già censurate restano censurate.",
    'Erlaubt im grossen Clip-Editor das Häkchen „Standbild mitsenden“: dann geht das Bild an der Abspielposition mit, und {ki} kann z. B. Namen zensieren. Das Bild kann Spielernamen zeigen.':
        "Consente la spunta «Invia anche un fermo immagine» nel grande editor di clip: l'immagine alla testina viene allora inviata insieme e {ki} può, ad esempio, censurare i nomi. L'immagine può mostrare nomi dei giocatori.",
    'Zeigt in der Suche (Strg+F) die Zeile „{ki} zur Statistik fragen“. Gesendet werden deine Frage und Zähler/Quoten deiner Runden je Rolle, Killer, Map, Region und Tageszeit – keine einzelne Runde, keine Namen von Spielern.':
        'Mostra la riga «Chiedi a {ki} sulle statistiche» nella ricerca (Ctrl+F). Vengono inviati la tua domanda e conteggi/percentuali dei tuoi round per ruolo, Killer, mappa, regione e ora del giorno – nessun singolo round, nessun nome di giocatore.',
    'Start: Fenster bereit nach {total} s seit Programmstart (davon {before} s bis Python).':
        "Avvio: finestra pronta {total} s dopo l'avvio del programma (di cui {before} s fino a Python).",
    'Haiku – am günstigsten':
        'Haiku – il più economico',
    'Zuletzt benutzt: {model}.':
        'Ultimo usato: {model}.',
    'Opus – am genauesten':
        'Opus – il più preciso',
    'Sonnet – halber Preis':
        'Sonnet – metà prezzo',
    'Modell':
        'Modello',
    'Kosten (Schätzung nach Listenpreis): diese Sitzung {session} bei {n} Anfragen, diesen Monat {month}. Abgerechnet wird in der {ki_site}.':
        'Costo (stima a prezzo di listino): questa sessione {session} per {n} richieste, questo mese {month}. La fatturazione è nella {ki_site}.',
    '{ki}: Welcher Build läuft am besten?':
        '{ki}: Quale build funziona meglio?',
    '{ki}: Woche zusammenfassen':
        '{ki}: Riassumi la settimana',
    'Fasse meine Woche im Vergleich zur letzten zusammen: was lief besser, was schlechter?':
        'Riassumi la mia settimana rispetto alla precedente: cosa è andato meglio, cosa peggio?',
    'Welche meiner Perks laufen am besten – getrennt nach Killer und Survivor?':
        'Quali dei miei perk funzionano meglio – Killer e Sopravvissuto separatamente?',
    'Fog Scout ist abgestürzt':
        'Fog Scout si è bloccato',
    'Fog Scout wurde am {when} unerwartet beendet. „Diagnose kopieren“ legt einen Bericht mit den Stellen des Absturzes in die Zwischenablage – zum Melden auf GitHub oder im Chat. Der Bericht enthält keine Schlüssel, Titel oder Server-Adressen.':
        'Fog Scout si è chiuso in modo imprevisto il {when}. «Copia diagnostica» mette negli appunti un rapporto con i punti del crash – per segnalarlo su GitHub o in una chat. Il rapporto non contiene chiavi, titoli o indirizzi di server.',
    '{ki} hat keine Stelle gefunden, die heraussticht.':
        '{ki} non ha trovato nessun momento che spicchi.',
    '{ki} sieht sich {n} Standbilder an …':
        '{ki} sta esaminando {n} fermi immagine …',
    'Highlights finden':
        'Trova momenti salienti',
    'Schickt kleine Standbilder des Schnitts (gleichmässig verteilt und an den F8-Marken, bereits zensierte Bereiche zensiert) an {ki}; {ki} nennt bis zu drei Stellen für einen Short. Die Bilder können Spielernamen zeigen.':
        'Invia a {ki} piccoli fermi immagine del montaggio (distribuiti uniformemente e ai segni F8, le aree già censurate restano censurate); {ki} indica fino a tre momenti per uno short. Le immagini possono mostrare nomi dei giocatori.',
    'Schlägt vor, nur diesen Teil zu behalten – erst „Übernehmen“ ändert den Schnitt.':
        'Suggerisce di tenere solo questa parte – solo «Applica» cambia il montaggio.',
    'Namen beim Zuschauen':
        'Nomi in modalità spettatore',
    'Setzt Kästen auf die Namen, wie DBD sie beim Zuschauen zeigt: die Liste links weiter oben und den Namen oben in der Mitte – bei Bedarf verschieben.':
        "Mette riquadri sui nomi come DBD li mostra in modalità spettatore: l'elenco a sinistra, più in alto, e il nome in alto al centro – spostali se serve.",
    'Setzt einen Kasten dorthin, wo DBD im Match die Namen der Survivor zeigt (links unten im Spielbild) – bei Bedarf verschieben.':
        "Mette un riquadro dove DBD mostra i nomi dei Sopravvissuti in partita (in basso a sinistra nell'immagine di gioco) – spostalo se serve.",
    'Aufnahme zeigen':
        'Mostra registrazione',
    'Aufnahme abspielen':
        'Riproduci registrazione',
    'Zu dieser Runde gibt es keine Aufnahme.':
        "Non c'è una registrazione di questo round.",
    'Die Aufnahme dieser Runde ist durch die Filter der Seite Aufnahmen ausgeblendet.':
        'La registrazione di questo round è nascosta dai filtri della pagina Registrazioni.',
    'Sitzungen':
        'Sessioni',
    'Killer/Survivor':
        'Killer/Sopravvissuto',
    '{n} K':
        '{n} K',
    '{n} S':
        '{n} S',
    'Ø Dauer einer Sitzung':
        'Ø durata di una sessione',
    'Ø Runden je Sitzung':
        'Ø round per sessione',
    'Ø Warten':
        'Ø attesa',
    'Eine Sitzung endet nach {n} Minuten ohne Runde. Es gelten die Filter oben – mit einem Rollenfilter zählt eine Sitzung nur die Runden dieser Rolle. Ø Kills, Entkommen und BP laut Stats-Seite. Doppelklick zeigt die Runden der Sitzung unter „Letzte Runden“.':
        'Una sessione finisce dopo {n} minuti senza round. Valgono i filtri sopra – con un filtro ruolo una sessione conta solo i round di quel ruolo. Ø uccisioni, fughe e BP dalla pagina statistiche. Un doppio clic mostra i round della sessione in «Ultimi round».',
    'Blutpunkte-Stand – letzter Wert {per}':
        'Saldo Punti Sangue – ultimo valore {per}',
    'Cap erreicht':
        'Limite raggiunto',
    'Cap in ≈ {n} Runden':
        'Limite tra ≈ {n} round',
    'Cap: {cap}':
        'Limite: {cap}',
    'Noch kein Blutpunkte-Stand gelesen – er kommt aus der Lobby nach der Runde.':
        'Ancora nessun saldo di Punti Sangue letto – arriva dalla lobby dopo il round.',
    '{when}: Stand {bp} BP':
        '{when}: saldo {bp} BP',
    '+{n} Level':
        '+{n} livelli',
    '+{n} P':
        '+{n} P',
    'Eine Zeile oben anklicken, um den Verlauf zu sehen.':
        "Fai clic su una riga sopra per vedere l'andamento.",
    'Keine Matches mit Prestige in dieser Auswahl.':
        'Nessuna partita con prestigio in questa selezione.',
    'Level':
        'Livello',
    'Matches':
        'Partite',
    'Noch kein Prestige in dieser Auswahl – es kommt aus den Match-Daten (Userscript ab Version 3).':
        'Ancora nessun prestigio in questa selezione – arriva dai dati partita (userscript versione 3 o più recente).',
    'Prestige':
        'Prestigio',
    'Eine Zeile anklicken zeigt den Verlauf dieses Charakters. Tempo: Level pro Woche in den letzten {days} Tagen – daraus folgt die Schätzung bis zur nächsten Prestige-Stufe. Gezählt werden nur Charaktere aus deinen Match-Daten.':
        "Clicca una riga per vedere l'andamento di quel personaggio. Ritmo: livelli a settimana negli ultimi {days} giorni – da qui la stima fino al prossimo grado di prestigio. Contano solo i personaggi dei tuoi dati match.",
    'Prestige von {name} {per}':
        'Prestigio di {name} {per}',
    'Zuletzt':
        'Ultima partita',
    'Zuwachs':
        'Guadagno',
    '{when}: Prestige {p} · Level {level}':
        '{when}: prestigio {p} · livello {level}',
    '+{n} weitere':
        '+{n} altri',
    'Charaktere':
        'Personaggi',
    'Höchster':
        'Massimo',
    'Level diese Woche':
        'Livelli questa settimana',
    'Main':
        'Main',
    'Meilenstein: {name} ist jetzt Prestige {p}':
        'Traguardo: {name} ora è prestigio {p}',
    'Nächstes P':
        'Prossimo P',
    'P100 erreicht':
        'P100 raggiunto',
    'Prestige gesamt':
        'Prestigio totale',
    'alle Charaktere':
        'tutti i personaggi',
    'seit Montag':
        'da lunedì',
    '{k} Killer · {s} Survivor':
        '{k} Killer · {s} Sopravvissuto',
    '{name} ist jetzt Prestige {p}':
        '{name} ora è prestigio {p}',
    '{name} · Level {level}':
        '{name} · livello {level}',
    '{n} Level/Woche':
        '{n} livelli/settimana',
    '≈ 1 Tag':
        '≈ 1 giorno',
    '≈ 1 Woche':
        '≈ 1 settimana',
    '≈ {n} Tage':
        '≈ {n} giorni',
    '≈ {n} Wochen':
        '≈ {n} settimane',
    '{n} Charaktere':
        '{n} personaggi',
    'P100':
        'P100',
    '{n}× Killer':
        '{n}× Killer',
    '{n}× Survivor':
        '{n}× Sopravvissuto',
    '{n}× Farming':
        '{n}× farming',
    '{n}× Custom Game':
        '{n}× partita personalizzata',
    '{n}× ohne Rolle':
        '{n}× senza ruolo',
    'Zeigt, was diese Kachel zählt':
        'Mostra cosa conta questo riquadro',
    'Diese Runden sind durch die Filter der Statistik ausgeblendet.':
        'Questi round sono nascosti dai filtri delle statistiche.',
    'Automatisch (zuletzt benutztes Gerät)':
        'Automatico (ultimo dispositivo usato)',
    'Dunkle Fläche hinter den Eingaben':
        'Area scura dietro gli input',
    'EINGABEN':
        'INPUT',
    'Eingaben im Spiel':
        'Input nel gioco',
    'Gamepad':
        'Gamepad',
    'Gerät':
        'Dispositivo',
    'Tastatur und Maus':
        'Tastiera e mouse',
    'Eine halb durchsichtige dunkle Fläche mit runden Ecken hinter den Tasten.':
        "Un'area scura semitrasparente con angoli arrotondati dietro i tasti.",
    'wartet auf eine Runde':
        'in attesa di un round',
    'Eingaben mit der Aufnahme speichern (für den Clip-Editor)':
        "Salva gli input con la registrazione (per l'editor di clip)",
    'Gelesen werden nur W, A, S, D, Q, E, R, Leertaste, Shift, Strg, die Maustasten und ein Gamepad – nur während einer Runde und nur, solange DBD vorne ist. Gesendet wird nichts; gespeichert nur mit dem Häkchen oben, als Datei neben der eigenen Aufnahme.':
        'Vengono letti solo W, A, S, D, Q, E, R, Spazio, Shift, Ctrl, i pulsanti del mouse e un gamepad – solo durante un round e solo mentre DBD è in primo piano. Nulla viene inviato; salvato solo con la casella sopra, come file accanto alla tua registrazione.',
    'Aus der Datei neben der Aufnahme (Overlay › Eingaben › „Eingaben mit der Aufnahme speichern“). Clips aus F8 haben keine.':
        'Dal file accanto alla registrazione (Overlay › Input › «Salva gli input con la registrazione»). Le clip F8 non ne hanno.',
    'Die Karte mit den gedrückten Tasten der Runde kommt ins fertige Video – an der gewählten Ecke, im Takt des Schnitts (Tempo und Rückwärts eingerechnet).':
        "La scheda con i tasti premuti nel round finisce nel video finito – nell'angolo scelto, a tempo con il montaggio (velocità e riproduzione all'indietro comprese).",
    'Dunkle Fläche hinter den Tasten':
        'Area scura dietro i tasti',
    'Ecke':
        'Angolo',
    'Eine halb durchsichtige dunkle Fläche hinter der Karte.':
        "Un'area scura semitrasparente dietro la scheda.",
    'Eingaben im Export zeigen':
        "Input nell'esportazione",
    'Höhe der Karte im Verhältnis zur Bildhöhe.':
        "Altezza della scheda rispetto all'altezza dell'immagine.",
    'Welche Ansicht die Karte zeigt – automatisch das Gerät, das gerade benutzt wurde.':
        'Quale vista mostra la scheda – automaticamente il dispositivo appena usato.',
    'Wo die Karte im Bild liegt.':
        "Dove sta la scheda nell'immagine.",
    '{ki} baut einen Short aus {n} Standbildern …':
        '{ki} sta costruendo uno short da {n} fermi immagine …',
    'Clip um Moment':
        'Clip intorno al momento',
    'Der Schnitt hat sich inzwischen geändert – bitte noch einmal.':
        'Nel frattempo il montaggio è cambiato – riprova.',
    'Der Schnitt wird der markierte Moment ({before} s davor bis {after} s danach).':
        'Il montaggio diventa il momento selezionato (da {before} s prima a {after} s dopo).',
    'Die Bilder liessen sich nicht lesen.':
        'Impossibile leggere le immagini.',
    'F8-Marke':
        'Segno F8',
    'Gerade nicht möglich – erst die laufende Bearbeitung beenden.':
        'Non possibile ora – termina prima la modifica in corso.',
    'Kein Ladebildschirm am Anfang oder Ende gefunden.':
        "Nessuna schermata di caricamento trovata all'inizio o alla fine.",
    'Kein Leerlauf gefunden.':
        'Nessun tratto inattivo trovato.',
    'Ladebildschirm abschneiden':
        'Taglia il caricamento',
    'Leerlauf kürzen':
        'Taglia i tempi morti',
    'Momente':
        'Momenti',
    'Schickt Standbilder an den gefundenen Momenten (aus Tasten, Spielton und F8-Marken, nur als Zahlen) und den Schnitt an {ki}; {ki} schlägt einen ganzen Short vor – Ausschnitt, Zeitlupe, Titel, Untertitel. Erst „Übernehmen“ ändert den Schnitt. Die Bilder können Spielernamen zeigen.':
        'Invia a {ki} fermi immagine nei momenti trovati (da tasti, audio del gioco e segni F8, solo come numeri) e il montaggio; {ki} propone uno short completo – intervallo, rallentatore, titolo, sottotitoli. Solo «Applica» cambia il montaggio. Le immagini possono mostrare nomi dei giocatori.',
    'Schneidet Stellen heraus, an denen mindestens {n} s nichts gedrückt war (aus den Eingaben der Aufnahme) – ein Schritt zum Rückgängigmachen.':
        'Taglia i tratti in cui nulla è stato premuto per almeno {n} s (dagli input della registrazione) – un passo da annullare.',
    'Sehe mir Anfang und Ende an …':
        "Esame dell'inizio e della fine …",
    'Short vorschlagen':
        'Suggerisci uno short',
    'Sieht sich die ersten und letzten {n} s an und schneidet einen schwarzen Anfang oder ein schwarzes Ende weg – ein Schritt zum Rückgängigmachen.':
        'Esamina i primi e gli ultimi {n} s e taglia via un inizio o una fine neri – un passo da annullare.',
    'laut':
        'rumoroso',
    'viele Tasten':
        'molti tasti',
    '{n} Leerlauf-Stelle(n) gekürzt ({seconds} s) – Strg+Z macht es rückgängig.':
        '{n} tratti inattivi tagliati ({seconds} s) – Ctrl+Z lo annulla.',
    '{n} schwarze Stelle(n) abgeschnitten ({seconds} s) – Strg+Z macht es rückgängig.':
        '{n} tratti neri tagliati ({seconds} s) – Ctrl+Z lo annulla.',
    'Anordnen':
        'Disponi',
    'Anordnen aktiv – auch im Spiel: Elemente ziehen · Pfeiltasten = fein (Shift = 10 px) · Tab = nächstes Element · Esc = fertig':
        'Disposizione – anche nel gioco: trascina gli elementi · frecce = di precisione (Shift = 10 px) · Tab = elemento successivo · Esc = fatto',
    'Anordnen: alle Elemente mit der Maus ziehen – in der Vorschau und direkt im Spiel. Strg+Mausrad ändert die Grösse, Esc beendet.':
        "Disponi: trascina ogni elemento col mouse – nell'anteprima e direttamente nel gioco. Ctrl+rotellina cambia la dimensione, Esc termina.",
    'Automatisch: im schwarzen Rand neben dem Spielbild bzw. neben dem DBD-Fenster. Frei platzieren: „Anordnen“ oder eine Schnellposition.':
        "Automatico: nel bordo nero accanto all'immagine di gioco o accanto alla finestra di DBD. Per posizionarlo liberamente: «Disponi» o un posto rapido.",
    'CPU, GPU, RAM':
        'CPU, GPU, RAM',
    'Callout-Karte der Map':
        'La mappa callout della mappa',
    'Die Linien in der Vorschau mit „Anordnen“ ziehen – Karte, Systemwerte, Heute und Musik bleiben im Balken dazwischen.':
        "Trascina le linee nell'anteprima con «Disponi» – mappa, valori di sistema, oggi e musica restano tra di esse nella barra.",
    'Elemente':
        'Elementi',
    'Entsperren: wieder verschiebbar':
        'Sblocca: può essere spostato di nuovo',
    'Fokus':
        'Focus',
    'Frei platzieren: „Anordnen“, eine Schnellposition oder Vorgabe „eigene Position“.':
        "Per posizionarlo liberamente: «Disponi», un posto rapido o l'impostazione «posizione personalizzata».",
    'Gesperrt – erst entsperren':
        'Bloccato – prima sbloccalo',
    'Gilt für alle Elemente':
        'Vale per ogni elemento',
    'Grenzen und Platz':
        'Limiti e spazio',
    'Grenzlinie: ziehen, bis wohin die Elemente im Balken reichen':
        'Linea limite: trascinala fin dove gli elementi nella barra possono arrivare',
    'Grösse und Deckkraft':
        'Dimensione e opacità',
    'Grösse von {name}: Ecke ziehen':
        "Dimensione di {name}: trascina l'angolo",
    'Klick auf ein Element wählt es. Mit „Anordnen“: Element ziehen = verschieben (der gestrichelte Rahmen zeigt, wo es landet), an der Ecke ziehen oder Strg+Mausrad = Grösse, Rechtsklick = Menü. Ende mit „Fertig“ oder Esc.':
        'Un clic su un elemento lo seleziona. Con «Disponi»: trascina un elemento = spostalo (la cornice tratteggiata mostra dove finisce), trascina il suo angolo o Ctrl+rotellina = dimensione, clic destro = menu. Termina con «Fatto» o Esc.',
    'Klick wählt ein Element · „Anordnen“ schaltet das Verschieben ein – hier und im Spiel':
        'Un clic seleziona un elemento · «Disponi» attiva lo spostamento – qui e nel gioco',
    'Klick wählt {name}':
        'Un clic seleziona {name}',
    'Layout für {size}':
        'Layout per {size}',
    'Läuft gerade':
        'In riproduzione',
    'Mitte':
        'centro',
    'Nach {where} legen (mit Rand)':
        'Mettilo {where} (con un margine)',
    'Runden und Zeit heute':
        'Round e tempo di oggi',
    'Schnellposition':
        'Posto rapido',
    'Sperren':
        'Blocca',
    'Sperren: im Modus „Anordnen“ nicht mehr verschiebbar':
        'Blocca: non viene più spostato in «Disponi»',
    'Stil, Abstand, Grenzen':
        'Stile, distanza, limiti',
    'Tasten und Gamepad':
        'Tasti e gamepad',
    'Timer, Bilanz, Server':
        'Timer, bilancio, server',
    'Verhalten':
        'Comportamento',
    'Zeilen':
        'Righe',
    'Zurück an den automatischen Platz (im schwarzen Balken, neben den anderen)':
        'Torna al posto automatico (nella barra nera, accanto agli altri)',
    'eigener Platz':
        'posto proprio',
    'eingerastet':
        'agganciato',
    'graue Linien in den Balken = Grenzen (aus) – eine ziehen schaltet sie ein':
        'linee grigie nelle barre = limiti (off) – trascinarne una li attiva',
    'links Mitte':
        'centro sinistra',
    'oben Mitte':
        'centro in alto',
    'rastet an Mitte, Balken und anderen ein (Alt = frei)':
        'si aggancia al centro, alle barre e agli altri (Alt = libero)',
    'rechts Mitte':
        'centro destra',
    'unten Mitte':
        'centro in basso',
    '{name} entsperrt.':
        '{name} sbloccato.',
    '{name} gesperrt – bleibt beim Anordnen, wo es ist.':
        "{name} bloccato – resta dov'è durante la disposizione.",
    '{name} ist gesperrt – das Schloss in der Liste löst es':
        "{name} è bloccato – il lucchetto nell'elenco lo libera",
    '{name}: ziehen = verschieben · Ecke oder Strg+Mausrad = Grösse · Rechtsklick = Menü':
        '{name}: trascina = sposta · angolo o Ctrl+rotellina = dimensione · clic destro = menu',
    'Üblicher Platz':
        'Posto abituale',
    '„Overlay testen“ zeigt die Karte sofort, mit „Anordnen“ ziehst du sie hin.':
        '«Prova overlay» mostra subito la mappa, con «Disponi» la trascini lì.',
    'Nur die Vorschau: Liste und Einstellungen weg, die Navigation schmal – die ganze Fläche zum Anordnen. Esc oder nochmal klicken beendet es.':
        "Solo l'anteprima: elenco e impostazioni via, la navigazione stretta – tutta l'area per disporre. Esc o un altro clic la termina.",
    'Englisch':
        'Inglese',
    'Deutsch':
        'Tedesco',
    'Französisch':
        'Francese',
    'Spanisch':
        'Spagnolo',
    'Spanisch (Mexiko)':
        'Spagnolo (Messico)',
    'Italienisch':
        'Italiano',
    'Polnisch':
        'Polacco',
    'Portugiesisch (Brasilien)':
        'Portoghese (Brasile)',
    'Türkisch':
        'Turco',
    'Spielsprache selbst erkennen und anhaken':
        'Rileva e spunta da solo la lingua del gioco',
    'Spielsprache {lang} erkannt (Banner „{text}“) – automatisch angehakt.':
        'Lingua del gioco {lang} rilevata (banner «{text}») – spuntata automaticamente.',
    'Läuft DBD in einer Sprache, die hier nicht angehakt ist, und passt ein Map-Banner eindeutig zu einer Map in dieser Sprache, hakt Fog Scout sie selbst an – die Karte erscheint dann schon in derselben Runde. Nur am Rundenstart, nie mitten im Match.':
        "Se DBD è in una lingua non spuntata qui e un banner della mappa corrisponde chiaramente a una mappa in quella lingua, Fog Scout la spunta da solo: la mappa compare già nello stesso round. Solo all'inizio del round, mai a partita in corso.",
    'Russisch':
        'Russo',
    'Chinesisch (vereinfacht)':
        'Cinese (semplificato)',
    'Chinesisch (traditionell)':
        'Cinese (tradizionale)',
    'Japanisch':
        'Giapponese',
    'Koreanisch':
        'Coreano',
    'Zuordnen zu':
        'Assegna a',
    'Gruppieren nach':
        'Raggruppa per',
    'Killer-Perk {n}':
        'Perk del killer {n}',
    'Ein Standbild hat keinen Anfang und kein Ende zum Schneiden – seine Länge stellst du unter „Standbild“ ein oder ziehst seinen Rand.':
        'Un fermo immagine non ha inizio né fine da tagliare – impostane la durata in «Fermo immagine» o trascinane il bordo.',
    '100 % entkommen · leer = weniger als {n} Runden':
        '100 % fuggito · vuoto = meno di {n} round',
    '{row} · {column}: {value} ({n} Runden)':
        '{row} · {column}: {value} ({n} round)',
    'Verbindung und Ergebnis':
        'Connessione e risultato',
    'Verbindung':
        'Connessione',
    'Killer-Runden':
        'Round da killer',
    'Survivor-Runden':
        'Round da sopravvissuto',
    'BP ohne':
        'BP senza',
    'Perk-Paar':
        'Coppia di perk',
    'Form':
        'Forma',
    'Runde der Sitzung':
        'Round della sessione',
    'Ergebnis laut Stats-Seite nach Wochentag und Uhrzeit (Blöcke zu {h} Stunden) – ein Feld braucht mindestens {n} Runden. Darunter dasselbe nach der Stelle der Runde in ihrer Sitzung (eine Sitzung endet nach {m} Minuten ohne Runde): Lässt du nach ein paar Runden nach?':
        'Risultato dalla pagina delle statistiche per giorno della settimana e ora (blocchi di {h} ore) – una casella richiede almeno {n} round. Sotto, lo stesso in base alla posizione del round nella sessione (una sessione finisce dopo {m} minuti senza round): cali dopo qualche round?',
    'Überleben':
        'Sopravvivenza',
    'Ø überlebt':
        'Ø sopravvissuto',
    'Gegnerischer Killer':
        'Killer avversario',
    'Wie viel des Matches du als Survivor erlebt hast: deine Zeit im Match geteilt durch die Gesamtdauer laut Stats-Seite (ab Userscript Version 3). Nur Survivor-Matches, die beide Werte kennen.':
        'Quanta parte della partita hai vissuto da sopravvissuto: il tuo tempo nella partita diviso per la durata totale dalla pagina delle statistiche (dalla versione 3 dello userscript). Solo partite da sopravvissuto con entrambi i valori.',
    'Ping unter {n} ms':
        'Ping sotto {n} ms',
    'Ping {lo}–{hi} ms':
        'Ping {lo}–{hi} ms',
    'Ping über {n} ms':
        'Ping sopra {n} ms',
    'mit Aussetzern':
        'con interruzioni',
    'ohne Aussetzer':
        'senza interruzioni',
    'Killer – Ø Kills nach Wochentag und Uhrzeit':
        'Killer – Ø uccisioni per giorno e ora',
    'Survivor – Anteil entkommen nach Wochentag und Uhrzeit':
        'Sopravvissuto – quota di fughe per giorno e ora',
    'Noch keine Runden mit Ergebnis von der Stats-Seite in dieser Auswahl – Kills und Entkommen kommen von dort (Einstellungen → Match-Daten).':
        'Ancora nessun round con un risultato dalla pagina delle statistiche in questa selezione – uccisioni e fughe arrivano da lì (Impostazioni → Dati partita).',
    '{n}. Runde':
        '{n}° round',
    'ab der {n}. Runde':
        'Dal round {n} in poi',
    "Noch keine Survivor-Matches mit Gesamtdauer in dieser Auswahl – die Stats-Seite liefert sie ab Userscript Version 3 (Einstellungen → Match-Daten → Offizielle Match-Daten → „Skript installieren“).":
        "Ancora nessuna partita da sopravvissuto con durata totale in questa selezione – la pagina delle statistiche la fornisce dalla versione 3 dello userscript (Impostazioni → Dati partita → Dati partita ufficiali → «Installa script»).",
    '{share} des Matches':
        '{share} della partita',
    '{n} Survivor-Matches':
        '{n} partite da sopravvissuto',
    'Killer – Median Wartezeit {per}':
        'Killer – attesa mediana {per}',
    'Survivor – Median Wartezeit {per}':
        'Sopravvissuto – attesa mediana {per}',
    '{when}: Median {time} · {n} Runden':
        '{when}: mediana {time} · {n} round',
    'Keine Wartezeiten dieser Rolle in dieser Auswahl.':
        'Nessun tempo di attesa per questo ruolo in questa selezione.',
    'Zeile FPS (HWiNFO)':
        'Riga FPS (HWiNFO)',
    'Punkte-Ansicht': 'Vista punti',
    'Ringe mit Symbolen': 'Anelli con simboli',
    'Balken': 'Barre',
    'Eine Zeile': 'Una riga',
    'Gezählte Punkte je Kategorie (Score Events)': 'Punti contati per categoria (eventi di punteggio)',
    'Zeigt unter dem Timer die Punkte dieser Runde je Kategorie, gezählt aus den Score Events oben rechts (BRU/DEV/HUN/SAC bzw. OBJ/SUR/ALT/BOL, in Tausend; MAX = Kategorie voll).':
        'Mostra sotto il timer i punti di questa partita per categoria, contati dagli eventi di punteggio in alto a destra (BRU/DEV/HUN/SAC o OBJ/SUR/ALT/BOL, in migliaia; MAX = categoria piena).',
    'Zuletzt auf dieser Map (Datum, Ergebnis)':
        'Ultima volta su questa mappa (data, risultato)',
    'Serie der laufenden Sitzung (ab 3K / Entkommen)':
        'Serie della sessione in corso (da 3K / fuga)',
    'Zuletzt hier: {date} · {result}':
        'Ultima volta qui: {date} · {result}',
    'Zuletzt hier: {date}':
        'Ultima volta qui: {date}',
    '{n} × ENTKOMMEN':
        '{n} × FUGHE',
    'SERIE ':
        'SERIE ',
    'Zeile in den Systemwerten an/aus: die Bilder pro Sekunde, nur wenn HWiNFO sie misst (gelesen aus HWiNFOs Shared Memory, nie aus dem Spiel). Standard aus.':
        'Riga nei valori di sistema on/off: i fotogrammi al secondo, solo se HWiNFO li misura (letti dalla memoria condivisa di HWiNFO, mai dal gioco). Disattivata per impostazione predefinita.',
    'Zeigt unter der Bilanz, wann du zuletzt auf dieser Map warst – mit dem Ergebnis, wenn die Runde mit Daten der Stats-Seite verknüpft ist (Kills bzw. entkommen), sonst nur das Datum.':
        "Mostra sotto il bilancio quando hai giocato l'ultima volta su questa mappa – con il risultato se la partita è collegata ai dati della pagina delle statistiche (kill o fuga), altrimenti solo la data.",
    'Eine Zeile „Serie“ in „Heute“: wie viele Siege (Killer, ab 3 Kills) bzw. Escapes (Survivor) in Folge in der laufenden Sitzung – Farming zählt nicht.':
        'Una riga «Serie» in «Oggi»: quante vittorie (killer, da 3 uccisioni) o fughe (survivor) di fila nella sessione in corso; il farming non conta.',
    # Aufnahmen nachtragen, Marken-Clips, Platz-Prognose, GitHub-Limit
    'GitHub-Limit erreicht – erneut ab {time}':
        'Limite di GitHub raggiunto – riprova dalle {time}',
    'Platz für ca. {n} Runden':
        'Spazio per circa {n} partite',
    'Platz für ca. 1 Runde':
        'Spazio per circa 1 partita',
    'Aufnahmen nachtragen …':
        'Aggiungi registrazioni mancanti …',
    'Aufnahmen nachtragen':
        'Aggiungi registrazioni mancanti',
    'Marken-Clips abbrechen':
        'Interrompi clip dai segni',
    'Marken als einzelne Clips speichern':
        'Salva i segni come clip singole',
    'Während einer Aufnahme wird nichts nachgetragen.':
        'Durante una registrazione non si aggiunge nulla.',
    'Während einer Aufnahme wird nichts nachgetragen – OBS schreibt gerade in den Aufnahmeordner.':
        'Durante una registrazione non si aggiunge nulla – OBS sta scrivendo nella cartella delle registrazioni.',
    'Keine Videos ohne Eintrag gefunden (gesucht: Aufnahmeordner und „Farming“, geschrieben in den letzten {days} Tagen).':
        'Nessun video senza voce trovato (cercato: cartella delle registrazioni e “Farming”, scritti negli ultimi {days} giorni).',
    '{n} Videos ({size}) im Aufnahmeordner stehen in keiner Aufnahme:\n{list}\n\nAls Aufnahmen ohne Map in die Liste übernehmen? Die Dateien werden nicht umbenannt, und Fog Scout räumt sie nie von selbst auf (weder bei Platzmangel noch nach den Farming-Tagen) – löschen kannst nur du sie, auf der Seite Aufnahmen.':
        "{n} video ({size}) nella cartella delle registrazioni non appartengono a nessuna registrazione:\n{list}\n\nAggiungerli all'elenco come registrazioni senza mappa? I file non vengono rinominati e Fog Scout non li elimina mai da solo (né quando manca spazio né dopo i giorni di farming) – solo tu puoi eliminarli, nella pagina Registrazioni.",
    'Nachtragen':
        'Aggiungi',
    'Marken-Clips: {done} von {total} …':
        'Clip dai segni: {done} di {total} …',
    'Marken-Clips werden abgebrochen …':
        'Interruzione delle clip dai segni …',
    'Marken-Clips werden vorbereitet …':
        'Preparazione delle clip dai segni …',
    'Marken-Clips fehlgeschlagen: {error}':
        'Clip dai segni non riuscite: {error}',
    'Marken-Clips: {made} gespeichert, {there} schon vorhanden, {failed} fehlgeschlagen.':
        'Clip dai segni: {made} salvate, {there} già presenti, {failed} non riuscite.',
    'Aufnahmen nachgetragen: {n}':
        'Registrazioni aggiunte: {n}',
    'Nichts nachgetragen – die Dateien sind nicht mehr da oder schon in der Liste.':
        "Nulla aggiunto – i file non ci sono più o sono già nell'elenco.",
    'Sucht im Aufnahmeordner (und in „Farming“) nach Videos der letzten 30 Tage, die in keiner Aufnahme stehen – z. B. OBS-eigene Namen oder Reste nach einem Absturz – und übernimmt sie nach einer Rückfrage als Aufnahmen ohne Map. Nichts wird umbenannt oder gelöscht.':
        'Cerca nella cartella delle registrazioni (e in “Farming”) i video degli ultimi 30 giorni che non appartengono a nessuna registrazione – ad es. nomi propri di OBS o resti dopo un crash – e, dopo una conferma, li aggiunge come registrazioni senza mappa. Nulla viene rinominato o eliminato.',
    'Hält „Marken als einzelne Clips speichern“ nach dem Clip an, der gerade geschnitten wird; fertige Clips bleiben.':
        'Interrompe “Salva i segni come clip singole” dopo la clip in corso; le clip finite restano.',
    'Schneidet zu jeder F8-Marke der Runde einen Clip (Länge wie der Sofort-Clip, bis zur Marke, ohne neu zu kodieren) in den Ordner „Clips“. Marken, deren Clip schon da ist, werden übersprungen.':
        'Taglia una clip per ogni segno F8 della partita (lunga come la clip istantanea, fino al segno, senza ricodifica) nella cartella “Clips”. I segni la cui clip esiste già vengono saltati.',
    'Seit dem Matchbeginn kein Map-Banner erkannt – „Bildschirm scannen“ ({keys}) sucht den Map-Namen auf dem Bildschirm.':
        "Nessun banner della mappa riconosciuto dall'inizio del match – “Scansiona schermo” ({keys}) cerca il nome della mappa sullo schermo.",
    'Seit dem Matchbeginn kein Map-Banner erkannt – „Scannen“ im Steuerfenster sucht den Map-Namen auf dem Bildschirm.':
        "Nessun banner della mappa riconosciuto dall'inizio del match – “Scansiona” nella finestra di controllo cerca il nome della mappa sullo schermo.",
    'Map nicht erkannt':
        'Mappa non riconosciuta',
    'Wartezeit gegen EST.':
        'Attesa rispetto a EST.',
    'Median Abweichung':
        'Scarto mediano',
    'Innerhalb ±1 min':
        'Entro ±1 min',
    'Echte Wartezeit minus die Schätzung „EST.“, die DBD beim Start der Suche zeigt: + = länger gewartet als geschätzt. Nur Runden, deren Suche das Programm gesehen hat.':
        "Attesa reale meno la stima “EST.” che DBD mostra all'inizio della ricerca: + = atteso più del previsto. Solo partite di cui il programma ha visto la ricerca.",
    'Ladezeit':
        'Tempo di caricamento',
    'Ø Ladezeit':
        'Caricamento medio',
    'Von der gefundenen Lobby bis zum Ende des Ladebildschirms (mit dem Warten in der Lobby) – nur wenn das Programm beides gesehen hat. Custom Games haben keine Ladezeit.':
        "Dalla lobby trovata alla fine della schermata di caricamento (inclusa l'attesa in lobby) – solo se il programma ha visto entrambe. Le partite personalizzate non hanno tempo di caricamento.",
    'Noch keine Runde mit Wartezeit und EST. in dieser Auswahl.':
        'Ancora nessuna partita con tempo di attesa ed EST. in questa selezione.',
    'Noch keine Ladezeiten in dieser Auswahl.':
        'Ancora nessun tempo di caricamento in questa selezione.',
    'Hinweis, wenn nach dem Matchbeginn kein Map-Banner erkannt wurde':
        "Avvisa se dopo l'inizio della partita non è stato riconosciuto alcun banner della mappa",
    'Kommt eine Minute nach dem Ladebildschirm kein Map-Banner, sagt Fog Scout einmal je Runde, wie du mit „Bildschirm scannen“ nachhilfst – mit Ton und Meldung, auch wenn DBD im Vordergrund ist; nie in Custom Games.':
        'Se un minuto dopo la schermata di caricamento non arriva il banner della mappa, Fog Scout ti dice una volta per round come aiutare con «Scansiona schermo» – con suono e notifica, anche con DBD in primo piano; mai nelle partite personalizzate.',
    # 1.57: the other survivors' loadouts
    'Als Survivor zeigt Dead by Daylight im Pausenmenü (Esc), was die anderen Survivor mitnehmen. Fog Scout liest das nur aus dem Bild, solange das Menü offen ist (ein paar Blicke je Runde), und zeigt die Perks danach als Raute neben jedem Mitspieler – Item und Add-ons auf Wunsch daneben. Als Killer zeigt das Menü nur die Opfergaben der Survivor – die stehen dann neben ihnen. Nichts wird gespeichert oder gesendet; Spielernamen liest es nur, um gleich aussehende Survivor auseinanderzuhalten, und nur im Arbeitsspeicher. Einmal kurz Esc drücken reicht.':
        "Da sopravvissuto, il menu di pausa di Dead by Daylight (Esc) mostra cosa portano gli altri sopravvissuti. Fog Scout lo legge solo dall'immagine, mentre il menu è aperto (pochi sguardi per round), e poi mostra i perk come rombo accanto a ogni compagno – oggetto e add-on accanto, se vuoi. Da killer il menu mostra solo le offerte dei sopravvissuti – compaiono poi accanto a loro. Nulla viene salvato o inviato; i nomi dei giocatori vengono letti solo per distinguere sopravvissuti dall'aspetto uguale, e solo in memoria. Basta premere Esc una volta.",
    'Im Match einmal Esc drücken – Fog Scout liest die Loadouts der anderen Survivor (als Killer ihre Opfergaben) aus dem Bild des Menüs und zeigt sie danach neben ihnen. Nichts wird gespeichert oder gesendet.':
        "Premi Esc una volta durante la partita – Fog Scout legge i loadout degli altri sopravvissuti (da killer le loro offerte) dall'immagine del menu e poi li mostra accanto a loro. Nulla viene salvato o inviato.",
    'Opfergabe neben den Perks':
        'Offerta accanto ai perk',
    'Item und Add-ons neben den Perks':
        'Oggetto e add-on accanto ai perk',
    'LOADOUTS':
        'LOADOUT',
    'Loadouts':
        'Loadout',
    'Loadouts der Mitspieler':
        'Loadout dei compagni',
    'Loadouts der Mitspieler aus dem Menü gelesen ({n} Perks).':
        'Loadout dei compagni letti dal menu ({n} perk).',
    'Opfergaben der Survivor aus dem Menü gelesen ({n}).':
        'Offerte dei sopravvissuti lette dal menu ({n}).',
    'Neben der Survivor-Liste':
        'Accanto alla lista dei sopravvissuti',
    'Perks der Mitspieler':
        'Perk dei compagni',
    # 1.57.3: the loadouts' look
    'In einer Reihe':
        'In una riga',
    'Bild aus dem Menü (wie im Spiel)':
        'Immagine dal menu (come nel gioco)',
    'Erkannte Perks (eigene Icons)':
        'Perk riconosciuti (icone proprie)',
    'Raute (2×2)':
        'Rombo (2×2)',
    'Unter dem Namen':
        'Sotto il nome',
    'Neben der Liste stehen die Perks als Raute, unter dem Namen in einer Reihe; die Darstellung ist an einer eigenen Position wählbar.':
        'Accanto alla lista i perk sono un rombo, sotto il nome una riga; l\'aspetto si può scegliere in una posizione propria.',
    # 1.57.4: offerings
    'Die Opfergabe als kleines Sechseck neben den Perks, eine verdeckte als „?“. Als Killer zeigen die Loadouts nur die Opfergaben der Survivor – ohne dieses Häkchen dann nichts.':
        "L'offerta come piccolo esagono accanto ai perk, una nascosta come «?». Da killer i loadout mostrano solo le offerte dei sopravvissuti – senza questa spunta niente.",
    'Das Item und seine zwei Add-ons als kleine Felder neben den Perks.':
        "L'oggetto e i suoi due add-on come piccoli riquadri accanto ai perk.",
    # 1.57.49: on / off switches of the overlay elements
    'Ein oder aus':
        'Acceso o spento',
    'Ein – zum Ausschalten klicken':
        'Acceso – clicca per spegnere',
    'Aus – zum Einschalten klicken':
        'Spento – clicca per accendere',
    'Infos im Overlay eingeblendet.':
        "Info mostrate nell'overlay.",
    'Infos im Overlay ausgeblendet.':
        "Info nascoste nell'overlay.",
    'Neustart gerade nicht möglich: eine Runde läuft, OBS nimmt auf oder ein Clip wird gespeichert. Danach noch einmal versuchen.':
        'Riavvio non possibile ora: è in corso una partita, OBS sta registrando o si sta salvando una clip. Riprova dopo.',
    "Aufnahme ist schwarz – nur das Overlay, kein Spielbild ({n}. Runde in Folge): {file}. OBS zeigt DBD nicht mehr: DBD oder OBS neu starten und in DBD unter Grafik „Fenster-Vollbild“ einstellen.":
        "La registrazione è nera – solo l'overlay, nessuna immagine di gioco ({n}ª partita di fila): {file}. OBS non mostra più DBD: riavvia DBD o OBS e in DBD scegli «Schermo intero in finestra» in Grafica.",
    'Aufnahme zeigt nur ein stehendes Bild ({n}. Runde in Folge): {file}. OBS nimmt nicht das laufende Spiel auf – ein hängendes oder ein anderes Fenster (z. B. der Launcher): DBD oder OBS neu starten.':
        "La registrazione mostra solo un'immagine ferma ({n}ª partita di fila): {file}. OBS non registra il gioco in corso – una finestra bloccata o un'altra finestra (ad es. il launcher): riavvia DBD o OBS.",
    'Alle Einstellungen auf die Auslieferung zurücksetzen? Runden, Match-Daten, eigene Bilder und Notizen bleiben; die bisherigen Einstellungen werden vorher unter backup gesichert (ohne Zugangsdaten). Das Programm startet danach neu.':
        'Ripristinare tutte le impostazioni allo stato di consegna? Round, dati partita, immagini personali e note restano; le impostazioni attuali vengono prima salvate in backup (senza credenziali). Il programma si riavvia dopo.',
    'settings.json: unpassende Werte durch Standardwerte ersetzt: {names}.':
        'settings.json: valori non adatti sostituiti con i valori predefiniti: {names}.',
    'Einstellungen auf Standard zurücksetzen? Die alte Datei bleibt als settings.json.broken erhalten. Danach Fog Scout neu starten.':
        'Ripristinare le impostazioni predefinite? Il vecchio file resta come settings.json.broken. Poi avvia di nuovo Fog Scout.',
    'Die Einstellungen konnten nicht zurückgesetzt werden.':
        'Non è stato possibile ripristinare le impostazioni.',
    'Die Einstellungen konnten nicht gesichert werden – nichts zurückgesetzt ({error}).':
        'Non è stato possibile salvare le impostazioni – nulla è stato ripristinato ({error}).',
    'Einstellungen vor dem Zurücksetzen gesichert: {name}':
        'Impostazioni salvate prima del ripristino: {name}',
    'Mit OBS nimmt Fog Scout jede Runde von selbst auf und benennt sie nach Map und Rolle. F8 speichert einen Clip, der Editor schneidet ihn.':
        "Con OBS, Fog Scout registra da solo ogni round e lo nomina con mappa e ruolo. F8 salva una clip, l'editor la taglia.",
    # 1.57.73: the overlay element "Diagramme" (charts.py, app_charts.py)
    'Altruismus':
        'Altruismo',
    'BLOODPOINTS':
        'PUNTI SANGUE',
    'Bilanz auf dieser Map':
        'Bilancio su questa mappa',
    'Bloodpoints bis zur Obergrenze':
        'Punti sangue fino al limite',
    'Brutalität':
        'Brutalità',
    'CPU':
        'CPU',
    'CPU-Last':
        'Carico CPU',
    'DIAGRAMME':
        'GRAFICI',
    'DIESE MAP':
        'QUESTA MAPPA',
    'Deine Runden auf der Map dieser Runde in derselben Rolle: als Killer wie oft 0 bis 4 Kills, als Survivor tot oder entkommen.':
        'I tuoi round sulla mappa di questo round nello stesso ruolo: da killer quante volte 0–4 uccisioni, da sopravvissuto morto o fuggito.',
    'Der zuletzt in der Lobby gelesene Bloodpoint-Stand als Balken bis zur Obergrenze von 5 Millionen.':
        'Il saldo di punti sangue letto per ultimo nella lobby come barra fino al limite di 5 milioni.',
    'Diagramme':
        'Grafici',
    'Die Auslastung des Prozessors in den letzten zehn Minuten.':
        'Il carico del processore negli ultimi dieci minuti.',
    'Die FPS der letzten zehn Minuten – nur, wenn HWiNFO läuft (wie bei den Systemwerten).':
        'Gli FPS degli ultimi dieci minuti – solo se HWiNFO è in esecuzione (come per i valori di sistema).',
    'Die Kills jeder Killer-Runde von heute, die neueste hell – aus den Match-Daten der Stats-Seite.':
        'Le uccisioni di ogni round da killer di oggi, il più recente chiaro – dai dati delle partite della pagina statistiche.',
    'Die Temperatur der Grafikkarte in den letzten zehn Minuten.':
        'La temperatura della scheda video negli ultimi dieci minuti.',
    'Die oben rechts gezählten Punkte je Kategorie deiner Rolle, voll bei 10 000 – braucht das Zählen der Punkte (Einstellungen → Erkennung).':
        'I punti contati in alto a destra per categoria del tuo ruolo, pieni a 10.000 – richiede il conteggio dei punti (Impostazioni → Riconoscimento).',
    'Dunkle Fläche hinter den Diagrammen':
        'Area scura dietro i grafici',
    'Eine halb durchsichtige dunkle Fläche mit runden Ecken hinter den Diagrammen.':
        "Un'area scura semitrasparente con angoli arrotondati dietro i grafici.",
    'LETZTE 10':
        'ULTIMI 10',
    'FPS':
        'FPS',
    'FPS-Verlauf (HWiNFO)':
        'Andamento FPS (HWiNFO)',
    'Letzte 10 Runden (gut, mittel, schlecht)':
        'Ultimi 10 round (bene, medio, male)',
    'GPU':
        'GPU',
    'Grün: als Killer 3 Kills oder mehr bzw. als Survivor entkommen, grau: 2 Kills, rot: weniger bzw. gestorben, leerer Ring: noch ohne Match-Daten.':
        'Verde: da killer 3 uccisioni o più, da sopravvissuto fuggito; grigio: 2 uccisioni; rosso: meno, o morto; cerchio vuoto: ancora senza dati della partita.',
    'Hinterlist':
        'Astuzia',
    'Höchstens {n} Diagramme auf einmal – mehr passt nicht in den Balken.':
        'Al massimo {n} grafici alla volta – di più non entrano nella barra.',
    'Jäger':
        'Cacciatore',
    'KILLS HEUTE':
        'UCCISIONI OGGI',
    'Kills heute je Runde (Killer)':
        'Uccisioni oggi per round (killer)',
    'Kühnheit':
        'Audacia',
    'Opferung':
        'Sacrificio',
    'PUNKTE':
        'PUNTI',
    'Ping, Punkte, Kills …':
        'Ping, punti, uccisioni …',
    'Punkte dieser Runde je Kategorie':
        'Punti di questo round per categoria',
    'RUNDENZEIT':
        'DURATA ROUND',
    'Rundenzeit gegen den Schnitt der Map':
        'Durata del round rispetto alla media della mappa',
    'SUCHE HEUTE':
        'RICERCA OGGI',
    'Schnitt':
        'Media',
    'Suchzeit heute je Runde':
        'Tempo di ricerca oggi per round',
    'Welche Diagramme':
        'Quali grafici',
    'Wie lange die Runde schon läuft, neben der durchschnittlichen Dauer deiner Runden auf dieser Map.':
        'Da quanto dura il round, accanto alla durata media dei tuoi round su questa mappa.',
    'Wie lange die Suche in der Lobby vor jeder Runde heute gedauert hat.':
        'Quanto è durata la ricerca nella lobby prima di ogni round di oggi.',
    'Ziel':
        'Obiettivo',
    'entk.':
        'fugg.',
    'jetzt':
        'ora',
    '{w} von {n}':
        '{w} su {n}',
    'Ø {n}':
        'media {n}',
    'Ø {t}':
        'media {t}',
    # 1.57.74: looks and density of the charts
    'Dichte':
        'Densità',
    'Kartentisch':
        'Tavolo da mappa',
    'Glas':
        'Vetro',
    'Kompakt (eine Zeile je Diagramm)':
        'Compatto (una riga per grafico)',
    'Normal (Diagramm unter dem Titel)':
        'Normale (grafico sotto il titolo)',
    'Aussehen':
        'Aspetto',
    # 1.57.75: views of the system values (sysview)
    'Zeilen (wie bisher)':
        'Righe (come prima)',
    'Kurven (FPS, GPU, CPU)':
        'Curve (FPS, GPU, CPU)',
    'Messleisten':
        'Barre di misura',
    'Zwei Zeilen (kompakt)':
        'Due righe (compatto)',
    'gedrosselt':
        'limitata',
    # 1.57.76: the overview follows the game, columns "Betrieb"
    'Aufnahmen öffnen':
        'Apri registrazioni',
    'Custom Game – Lobby':
        'Partita personalizzata – lobby',
    'Dead by Daylight läuft nicht':
        'Dead by Daylight non è in esecuzione',
    'Fenster':
        'Finestra',
    'Map erkannt':
        'Mappa riconosciuta',
    'Platz':
        'Spazio',
    'Runde beendet':
        'Round terminato',
    'Spielsprachen':
        'Lingue di gioco',
    'Suche läuft':
        'Ricerca in corso',
    'Wartet auf das Map-Banner':
        'In attesa del banner della mappa',
    'heiss':
        'caldo',
    'im grünen Bereich':
        'tutto a posto',
    'keine Werte ohne Spiel':
        'nessun valore senza il gioco',
    'warm':
        'tiepido',
    'Öffnet die Seite Aufnahmen mit deinen Runden, Clips und Screenshots.':
        'Apre la pagina Registrazioni con i tuoi round, clip e screenshot.',
    'Details':
        'Dettagli',
    'Verlauf – Runden pro Stunde':
        "Andamento – round all'ora",
    'Verlauf – Runden pro Tag':
        'Andamento – round al giorno',
    'Verlauf – Runden pro Woche':
        'Andamento – round a settimana',
    'Wann du spielst – Runden nach Wochentag und Uhrzeit':
        'Quando giochi – round per giorno della settimana e ora',
    '{row} · {column}: {n} Runden':
        '{row} · {column}: {n} round',
    '{when}: {n} Runden':
        '{when}: {n} round',
    'Öffnet die ausführliche Ansicht dazu.':
        'Apre la vista dettagliata.',
    'Dunkel (Hens)':
        'Scuro (Hens)',
    'Die dunklen Karten von hens333.com (Lethia und diesermerlin), wie sie dort stehen – gilt auch im Spiel. Eigene Bilder und Maps ohne dunkle Karte nehmen „Dunkel“.':
        'Le mappe scure di hens333.com (Lethia e diesermerlin) così come sono lì – vale anche in gioco. Le immagini proprie e le mappe senza versione scura usano «Scuro».',
    'Öffnet das Log.':
        'Apre il log.',
    'Navigation ausklappen':
        'Apri la navigazione',
    'Navigation einklappen (nur Symbole)':
        'Riduci la navigazione (solo icone)',
    'Zurück zu {page}':
        'Torna a {page}',
    'Öffnet die Seite {page}.':
        'Apre la pagina {page}.',
    'Öffnet den Rechner: Reparatur-, Heil- und andere Zeiten aus Perks, Items und Add-ons.':
        'Apre il calcolatore: tempi di riparazione, cura e altri da competenze, oggetti e accessori.',
    'Schliesst die gewählte Map (Esc).':
        'Chiude la mappa scelta (Esc).',
    'Kacheln':
        'Riquadri',
    'Liste':
        'Elenco',
    'Hell':
        'Chiaro',
    'Über':
        'Informazioni',
    'Über Fog Scout':
        'Informazioni su Fog Scout',
    'Farbthema „Kartentisch“':
        'Tema «Tavolo delle mappe»',
    'Ein eigener Look: dunkelgrüne Flächen, papierfarbene Schrift, bernsteinfarbener Akzent. Ein Farbfeld oben wählt wieder den normalen Look mit dieser Farbe.':
        "Un aspetto a sé: superfici verde scuro, testo color carta, accento ambra. Un riquadro di colore qui sopra riporta l'aspetto normale con quel colore.",
    'Stand der Verbindungen':
        'Stato dei collegamenti',
    'Einrichten':
        'Configura',
    'Map A–Z':
        'Mappa A–Z',
    'Grösste zuerst':
        'Prima i più grandi',
    'Sortierung':
        'Ordinamento',
    'Häufigste Maps – letzte {n} Tage':
        'Mappe più giocate – ultimi {n} giorni',
    'Kills der letzten Killer-Runden':
        'Uccisioni delle ultime partite da killer',
    'Rollen – letzte {n} Tage':
        'Ruoli – ultimi {n} giorni',
    'Wann du spielst – letzte {n} Tage':
        'Quando giochi – ultimi {n} giorni',
    'ohne Rolle':
        'senza ruolo',
    '{when} · {who} · {map}: {n} Kills':
        '{when} · {who} · {map}: {n} uccisioni',
    'Öffnet den Clip im grossen Editor – gleicher Bereich, gleiche Stelle.':
        "Apre la clip nell'editor grande: stesso intervallo, stessa posizione.",
    'Add-on {n}':
        'Accessorio {n}',
    'Beispiel laden':
        'Carica un esempio',
    'Einsetzen':
        'Inserisci',
    'Für alle übernehmen':
        'Usa per tutti',
    'Perk {n}':
        'Competenza {n}',
    'Setzt diesen Perk in den ersten freien Platz des Builds, für den er vorgeschlagen ist.':
        'Mette questa competenza nel primo posto libero della build per cui è proposta.',
    'Füllt den Rechner mit einem üblichen Fall (vier Survivor an den Generatoren gegen einen Killer) – zum Ausprobieren. Die jetzige Auswahl geht dabei verloren.':
        'Riempie il calcolatore con un caso comune (quattro Sopravvissuti ai generatori contro un Killer), per provare. La scelta attuale va persa.',
    'Dreht diese Karte um 90° im Uhrzeigersinn (für die Map gemerkt).':
        'Ruota questa mappa di 90° in senso orario (ricordato per la mappa).',
    'Ein eigenes Bild für diese Map wählen – das mitgelieferte bleibt erhalten.':
        "Scegli un'immagine tua per questa mappa: quella fornita resta.",
    'Öffnet die Statistik.':
        'Apre le statistiche.',
    'Alle zeigen':
        'Mostra tutto',
    'Setzt alle Filter dieser Zeile zurück – alle Aufnahmen bzw. Clips sind wieder zu sehen. Sortierung und Ansicht bleiben.':
        'Azzera tutti i filtri di questa riga: si vedono di nuovo tutte le registrazioni o le clip. Ordinamento e vista restano.',
    'Die Kachel davor abspielen.':
        'Riproduce il riquadro precedente.',
    'Die nächste Kachel abspielen.':
        'Riproduce il riquadro successivo.',
    'Schliesst den Spieler.':
        'Chiude il lettore.',
    'Kein Vorschaubild':
        'Nessuna anteprima',
    'Bild wird erstellt …':
        "Creazione dell'immagine …",
    'Vorschaubild folgt nach der Runde':
        "L'anteprima arriva dopo la partita",
    'Einrichtung fortsetzen':
        'Continua la configurazione',
    'Zurück zum Einrichtungs-Assistenten, an die Stelle, an der du ihn verlassen hast.':
        "Torna alla configurazione guidata, al punto in cui l'hai lasciata.",
    'Zum vorherigen / nächsten Schnitt':
        'Al taglio precedente / successivo',
    'Klicken klappt diesen Abschnitt ein oder aus.':
        'Clic per comprimere o espandere questa sezione.',
    'Klicken und eine Zeit eintippen, Enter springt hin – z. B. 1:23.5, 83, +5 oder -2 (relativ). Esc bricht ab.':
        'Clic e digita un tempo, Invio ci salta – ad es. 1:23.5, 83, +5 o -2 (relativo). Esc annulla.',
    '„{text}“ ist keine Zeit – z. B. 1:23.5, 83 oder +5.':
        '«{text}» non è un tempo – ad es. 1:23.5, 83 o +5.',
    # 1.57.111
    "Timer":
        "Timer",
    "TIMER":
        "TIMER",
    "Timer {n}":
        "Timer {n}",
    "Countdowns per Hotkey":
        "Conti alla rovescia con un tasto",
    "Dunkle Fläche hinter den Timern":
        "Area scura dietro i timer",
    "Eine halb durchsichtige dunkle Fläche mit runden Ecken hinter den Timern.":
        "Un'area scura semitrasparente con angoli arrotondati dietro i timer.",
    "Eigener Timer":
        "Timer personale",
    "Sekunden":
        "Secondi",
    "Timer 1 starten":
        "Avvia timer 1",
    "Timer 2 starten":
        "Avvia timer 2",
    "Timer 3 starten":
        "Avvia timer 3",
    "Timer 4 starten":
        "Avvia timer 4",
    "Timer zurücksetzen":
        "Azzera i timer",
    "Ton, wenn ein Timer abgelaufen ist":
        "Suono quando un timer è scaduto",
    "Spielt den Windows-Hinweiston, sobald ein Timer bei 0:00 ankommt – nur auf diesem PC, nichts geht ans Spiel.":
        "Riproduce il suono di notifica di Windows appena un timer arriva a 0:00 – solo su questo PC, niente va al gioco.",
    "UNHOOK":
        "SGANCIO",
    "Unhook-Schutz (alle Survivor)":
        "Protezione dopo lo sgancio (tutti i Sopravvissuti)",
    "Chase starten/stoppen":
        "Avvia/ferma chase",
    "Chase zurücksetzen":
        "Azzera chase",
    "Chase: andere Seite":
        "Chase: altro lato",
    "GEGNER":
        "AVVERSARIO",
    "ICH":
        "IO",
    "{n} Chases · längste {time}":
        "{n} chase · il più lungo {time}",
    "Ø Chase":
        "Chase medio",
    "Beste Serie mit einem Killer":
        "Miglior serie con un killer",
    "Letzte Runde ({map}) als Niederlage gezählt.":
        "Ultima partita ({map}) contata come sconfitta.",
    "Gemerkt für die letzte Runde ({map}). Farming-Runden und Custom Games zählen aber in keiner Serie.":
        "Annotato per l'ultima partita ({map}). Però i round di farming e le partite personalizzate non contano in nessuna serie.",
    "Letzte Runde ({map}) als Sieg gezählt.":
        "Ultima partita ({map}) contata come vittoria.",
    "Noch keine Runde gespeichert – Sieg/Niederlage zählt erst nach dem Rundenende.":
        "Nessuna partita salvata – vittoria/sconfitta conta solo a fine partita.",
    "Runde gewonnen":
        "Partita vinta",
    "Runde verloren":
        "Partita persa",
    "Serie mit diesem Killer bzw. als Survivor (Sieg ab 3K)":
        "Serie con questo killer o da sopravvissuto (vittoria da 3K)",
    "Sieg-Serie (Killer)":
        "Serie di vittorie (killer)",
    "Sieg-Serie {n}":
        "Serie di vittorie {n}",
    "Zeigt unter dem Timer die aktuelle Serie und den Rekord mit dem Killer dieser Runde bzw. als Survivor – aus den Daten der Stats-Seite oder, solange die fehlen, aus deinen Hotkeys „Runde gewonnen/verloren“.":
        "Mostra sotto il timer la serie attuale e il record con il killer di questa partita o da sopravvissuto – dai dati della pagina delle statistiche o, finché mancano, dai tuoi tasti «Partita vinta/persa».",
    "{n} × SIEG":
        "{n} × VITTORIA",
    "{who}: Serie {n} · Rekord {best}":
        "{who}: serie {n} · record {best}",
    "Die Namen genau wie in OBS. Gewechselt wird nur zwischen diesen beiden Szenen – zeigt OBS gerade eine andere (z. B. eine Pause-Szene), bleibt sie stehen. Geht auch ohne eingeschaltete Aufnahmen.":
        "I nomi esattamente come in OBS. Si passa solo tra queste due scene – se OBS ne mostra un'altra (ad es. una scena di pausa), resta quella. Funziona anche senza registrazioni attive.",
    "OBS-Szene mit dem Spiel wechseln":
        "Cambia la scena di OBS con il gioco",
    "OBS-Szene nicht gewechselt: {error}":
        "Scena di OBS non cambiata: {error}",
    "Schaltet OBS beim Matchbeginn auf deine Match-Szene und danach zurück auf die Lobby-Szene – nur zwischen den beiden Szenen, die du hier nennst.":
        "Passa OBS alla tua scena di partita all'inizio e poi di nuovo alla scena della lobby – solo tra le due scene che indichi qui.",
    "Szene Lobby/Menü":
        "Scena lobby/menu",
    "Szene im Match":
        "Scena in partita",
    "Gewürfelt – {text}":
        "Estratto – {text}",
    "Killer würfeln":
        "Estrai killer",
    "Killer-Perks":
        "Competenze killer",
    "Killer-Perks würfeln":
        "Estrai competenze killer",
    "Killer-Runde: noch {n} von {total} – jeder kommt einmal dran, dann beginnt sie neu.":
        "Giro dei killer: ne restano {n} su {total} – ognuno esce una volta, poi si ricomincia.",
    "Noch nichts gewürfelt.":
        "Ancora nessuna estrazione.",
    "Survivor-Perks":
        "Competenze sopravvissuto",
    "Survivor-Perks würfeln":
        "Estrai competenze sopravvissuto",
    "Wählt zufällig einen Killer – keiner kommt zweimal, bevor alle einmal dran waren. Nur eine Anzeige, im Spiel wird nichts gewählt.":
        "Sceglie un killer a caso – nessuno esce due volte prima che siano usciti tutti. Solo un'indicazione, nel gioco non viene scelto nulla.",
    "Wählt zufällig vier Killer-Perks aus allen Perks des Spiels.":
        "Sceglie a caso quattro competenze killer tra tutte quelle del gioco.",
    "Wählt zufällig vier Survivor-Perks aus allen Perks des Spiels.":
        "Sceglie a caso quattro competenze sopravvissuto tra tutte quelle del gioco.",
    "Würfeln":
        "Estrazione",
    "HAKEN":
        "GANCI",
    "Hook-Stufen der Survivor in der Karte (als Killer)":
        "Fasi di gancio dei sopravvissuti nella scheda (da killer)",
    "Unhook-Timer beim Abhängen automatisch starten":
        "Avvia automaticamente i timer di sgancio allo sgancio",
    "Chase-Uhr bei einem Down automatisch stoppen":
        "Ferma automaticamente il cronometro chase a un atterramento",
    "Dafür liest Fog Scout während der Runde DBDs Survivor-Liste links im Bild: nur Bildschirmpixel dieser Liste (Symbole und Striche, keine Namen), nichts aus dem Spiel selbst. Ein Wechsel zählt nach zwei gleichen Blicken, also nach etwa einer Sekunde. Gilt für DBDs übliche HUD-Grösse.":
        "Per questo Fog Scout legge durante la partita l'elenco dei sopravvissuti di DBD a sinistra nell'immagine: solo pixel dello schermo di quell'elenco (simboli e trattini, nessun nome), nulla dal gioco stesso. Un cambiamento conta dopo due letture uguali, cioè dopo circa un secondo. Vale per la dimensione HUD abituale di DBD.",
    "Zeigt als Killer eine Zeile mit der Hook-Stufe jedes Survivors (0, 1, 2; x = tot), gelesen von den Strichen in DBDs Survivor-Liste.":
        "Da killer mostra una riga con la fase di gancio di ogni sopravvissuto (0, 1, 2; x = morto), letta dai trattini nell'elenco dei sopravvissuti di DBD.",
    "Startet jeden Timer-Platz mit „Unhook-Schutz“, sobald ein Survivor vom Haken kommt – erkannt an DBDs Survivor-Liste, etwa eine Sekunde später.":
        "Avvia ogni slot impostato su «Protezione sgancio» appena un sopravvissuto viene tolto dal gancio – riconosciuto dall'elenco dei sopravvissuti di DBD, circa un secondo dopo.",
    "Stoppt die laufende 1v1-Chase-Uhr, sobald ein Survivor in DBDs Survivor-Liste am Boden liegt – wie der Hotkey „Chase starten/stoppen“.":
        "Ferma il cronometro chase 1v1 in corso appena un sopravvissuto risulta a terra nell'elenco dei sopravvissuti di DBD – come il tasto «Avvia/ferma chase».",
    "1v1":
        "1v1",
    "Chase-Uhr mit Spielstand":
        "Cronometro chase con punteggio",
    "Oben in der Mitte":
        "In alto al centro",
    "SCORE":
        "PUNTI",
    "Namen":
        "Nomi",
    "1v1-Anzeigetafel im Spiel zeigen":
        "Mostra il tabellone 1v1 nel gioco",
    "Anzeigetafel":
        "Tabellone",
    "Aus – der Schalter oben (oder „1v1“ in der Overlay-Liste) schaltet die Chase-Uhr ein.":
        "Spento – l'interruttore sopra (o «1v1» nell'elenco dell'overlay) accende il cronometro chase.",
    "Chase-Uhr für 1v1 – Zeiten, Spielstand und Anzeigetafel im Spiel":
        "Cronometro chase per 1v1 – tempi, punteggio e tabellone nel gioco",
    "Leer = „ICH“ und „GEGNER“. Höchstens 12 Zeichen je Name.":
        "Vuoto = «IO» e «AVVERSARIO». Al massimo 12 caratteri per nome.",
    "Namen, Spielstand, Hotkeys und das automatische Stoppen stehen auf der Seite „1v1“ links in der Navigation.":
        "Nomi, punteggio, tasti rapidi e l'arresto automatico sono nella pagina «1v1» a sinistra nella navigazione.",
    "Platz und Grösse im Overlay …":
        "Posizione e dimensione nell'overlay …",
    "Zeigt die 1v1-Anzeigetafel oben im Spielbild und schaltet die Chase-Uhr mit ihren Hotkeys ein.":
        "Mostra il tabellone 1v1 in alto nell'immagine di gioco e attiva il cronometro chase con i suoi tasti.",
    "Öffnet die Seite Overlay mit dem Element „1v1“ – dort stehen Platz, Grösse und Deckkraft.":
        "Apre la pagina Overlay con l'elemento «1v1» – lì trovi posizione, dimensione e opacità.",
    "Startet die Chase der markierten Seite oder stoppt sie – wie der Hotkey.":
        "Avvia la chase del lato evidenziato o la ferma – come il tasto rapido.",
    "Gibt die Uhr an die andere Seite weiter; eine laufende Chase wird vorher gestoppt.":
        "Passa il cronometro all'altro lato; una chase in corso viene prima fermata.",
    "Setzt beide Zeiten und den Spielstand auf null.":
        "Azzera entrambi i tempi e il punteggio.",
    "Timer im Spiel":
        "Timer nel gioco",
    "1v1-Anzeigetafel":
        "Tabellone 1v1",
    "Countdowns für Unhook-Schutz und Perks – starten, zurücksetzen, Tasten":
        "Conti alla rovescia per protezione dopo lo sgancio e competenze – avvia, azzera, tasti",
    "Countdowns":
        "Conti alla rovescia",
    "Timer-Karte im Spiel zeigen":
        "Mostra la scheda dei timer nel gioco",
    "Aus – der Schalter oben (oder „Timer“ in der Overlay-Liste) schaltet die Timer ein.":
        "Spento – l'interruttore sopra (o «Timer» nell'elenco dell'overlay) accende i timer.",
    "Zeigt die Timer-Karte im Spiel und schaltet die Timer-Hotkeys ein.":
        "Mostra la scheda dei timer nel gioco e attiva i tasti rapidi dei timer.",
    "Startet diesen Timer (neu) – wie sein Hotkey.":
        "Avvia (di nuovo) questo timer – come il suo tasto rapido.",
    "Setzt alle Timer zurück – wie der Hotkey.":
        "Azzera tutti i timer – come il tasto rapido.",
    "Automatik":
        "Automatismi",
    "Erkennung und Aufnahme":
        "Rilevamento e registrazione",
    "Im Spiel sichtbar":
        "Visibile nel gioco",
    "Was jeder Timer zählt, die Tasten, der Ton und das automatische Starten stehen auf der Seite „Timer“ links in der Navigation.":
        "Cosa conta ogni timer, i tasti, il suono e l'avvio automatico sono nella pagina «Timer» a sinistra nella navigazione.",
    "Platz und Aussehen im Overlay …":
        "Posizione e aspetto nell'overlay …",
    "Öffnet die Seite Overlay mit dem Element „Timer“ – dort stehen Platz, Grösse, Deckkraft und Aussehen der Karte.":
        "Apre la pagina Overlay con l'elemento «Timer» – lì trovi posizione, dimensione, opacità e aspetto della scheda.",
    "WIN":
        "VINTO",
    "LOSE":
        "PERSO",
    "W":
        "V",
    "L":
        "P",
    "Runden noch nicht abgeglichen – die Seite zeigt nur die letzten 30":
        "round non ancora sincronizzati – la pagina mostra solo gli ultimi 30",
    "Abgleichen …":
        "Sincronizza …",
    "Abgleichen":
        "Sincronizza",
    "Erinnern, wenn viele Runden noch nicht von der Stats-Seite abgeglichen sind":
        "Ricorda quando molti round non sono ancora sincronizzati dalla pagina statistiche",
    "Die Stats-Seite zeigt nur die letzten 30 Matches – ältere fehlen später für immer. Etwa 15 s nachdem DBD geschlossen wurde, erinnert Fog Scout einmal, wenn seit dem letzten Abgleich 20 oder mehr Runden dazugekommen sind. Nur mit eingerichteten Match-Daten.":
        "La pagina statistiche mostra solo le ultime 30 partite – quelle più vecchie poi mancano per sempre. Circa 15 s dopo la chiusura di DBD, Fog Scout lo ricorda una volta se dall'ultima sincronizzazione si sono aggiunti 20 o più round. Solo con i dati partita configurati.",
    "Öffnet die Stats-Seite im Browser; das Userscript speichert die Matches. Solange DBD läuft, öffnet sie sich nie – dann erst nach dem Spiel.":
        "Apre la pagina statistiche nel browser; lo userscript salva le partite. Non si apre mai mentre DBD è in esecuzione – solo dopo il gioco.",
    "{n} Runden seit dem letzten Abgleich fehlen hier noch – nach dem Spiel die Stats-Seite öffnen (Übersicht → „Abgleichen …“).":
        "Qui mancano ancora {n} round dall'ultima sincronizzazione – dopo il gioco apri la pagina statistiche (Panoramica → «Sincronizza …»).",
    "{n} Runden fehlen noch auf der Stats-Seite – sie zeigt nur die letzten 30. Auf der Übersicht „Abgleichen …“ klicken, damit das Userscript sie speichert.":
        "Mancano ancora {n} round sulla pagina statistiche – mostra solo gli ultimi 30. Clicca «Sincronizza …» nella panoramica, così lo userscript li salva.",
    "Die Stats-Seite öffnet sich nie, während Dead by Daylight läuft. Nach dem Spiel noch einmal auf „Abgleichen …“ klicken – oder in Einstellungen → Match-Daten „Stats-Seite öffnen, wenn DBD beendet wird“ einschalten.":
        "La pagina statistiche non si apre mai mentre Dead by Daylight è in esecuzione. Dopo il gioco clicca di nuovo «Sincronizza …» – oppure attiva «Apri la pagina statistiche quando DBD viene chiuso» in Impostazioni → Dati partita.",
    "Ergebnis von Hand:":
        "Risultato a mano:",
    "Gewonnen":
        "Vinto",
    "Verloren":
        "Perso",
    "Als gewonnen zählen":
        "Conta come vinto",
    "Als verloren zählen":
        "Conta come perso",
    "{n} Runden als gewonnen gezählt.":
        "{n} round contati come vinti.",
    "{n} Runden als verloren gezählt.":
        "{n} round contati come persi.",
    "{n} Runden ohne eigenes Ergebnis.":
        "{n} round senza risultato proprio.",
    "Sieg (von Hand)":
        "Vittoria (a mano)",
    "Niederlage (von Hand)":
        "Sconfitta (a mano)",
    "{result} (laut Liste)":
        "{result} (secondo la lista)",
    "Als Farming-Gegner":
        "Come avversario di farming",
    "Nicht mehr Farming-Gegner":
        "Non più avversario di farming",
    "Zählt die markierten Runden als gewonnen, solange die Stats-Seite kein Ergebnis kennt – für Serien und „Heute“. Noch einmal klicken nimmt es zurück.":
        "Conta i round segnati come vinti finché la pagina statistiche non conosce un risultato – per serie e «Oggi». Un altro clic lo annulla.",
    "Zählt die markierten Runden als verloren, solange die Stats-Seite kein Ergebnis kennt – für Serien und „Heute“. Noch einmal klicken nimmt es zurück.":
        "Conta i round segnati come persi finché la pagina statistiche non conosce un risultato – per serie e «Oggi». Un altro clic lo annulla.",
    "Spielt die Aufnahme der markierten Runde im Standard-Videoplayer ab.":
        "Riproduce la registrazione del round segnato nel lettore video predefinito.",
    "Zeigt die Aufnahme der Runde, aus der dieser Clip stammt, im Reiter „Runden“.":
        "Mostra nella scheda «Round» la registrazione del round da cui proviene questo clip.",
    "Jede Runde mit den markierten Charakteren zählt als Farming-Runde – auch ältere. Die Aufnahmen bleiben, wo sie sind.":
        "Ogni round con i personaggi segnati conta come round di farming – anche quelli più vecchi. Le registrazioni restano dove sono.",
    "Die markierten Charaktere zählen nicht mehr als Farming-Gegner; ihre Runden zählen wieder normal, ausser sie sind aus einem anderen Grund Farming.":
        "I personaggi segnati non contano più come avversari di farming; i loro round tornano normali, salvo che siano farming per un altro motivo.",
    "Schon ausprobiert?":
        "Già provato?",
    "Ansehen":
        "Scopri",
    "Keine Tipps mehr":
        "Niente più suggerimenti",
    "Öffnet die Stelle, an der du diese Funktion einschaltest und einstellst.":
        "Apre il punto in cui attivi e configuri questa funzione.",
    "Diese Funktion nicht mehr vorstellen – als Nächstes kommt die folgende.":
        "Non presentare più questa funzione – segue la prossima.",
    "Die Karte „Schon ausprobiert?“ kommt nicht mehr. Alle Funktionen bleiben, wo sie sind.":
        "La scheda «Già provato?» non comparirà più. Tutte le funzioni restano dove sono.",
    "Zeigt Perks, Items und Add-ons der anderen Survivor neben ihrer Zeile im HUD – gelesen aus dem Pausenmenü, ohne dass Fog Scout eine Taste drückt.":
        "Mostra perk, oggetti e add-on degli altri sopravvissuti accanto alla loro riga nell'HUD – letti dal menu di pausa, senza che Fog Scout prema un tasto.",
    "Timer und Haken-Stufen":
        "Timer e fasi dell'uncino",
    "Vier Countdowns für Decisive Strike, Borrowed Time & Co.; auf Wunsch startet der Unhook-Timer von selbst und als Killer stehen die Haken-Stufen jedes Survivors darunter.":
        "Quattro conti alla rovescia per Decisive Strike, Borrowed Time e simili; se vuoi, il timer di sgancio parte da solo e da killer sotto compaiono le fasi dell'uncino di ogni sopravvissuto.",
    "Jede Runde aufnehmen":
        "Registra ogni round",
    "Diagramme im Spiel":
        "Grafici nel gioco",
    "Eine Chase-Uhr wie beim Fussball: deine Zeit gegen die des Gegners, per Taste gestartet und gewechselt.":
        "Un cronometro della chase come nel calcio: il tuo tempo contro quello dell'avversario, avviato e scambiato con un tasto.",
    "Zeigt, welche Tasten, Maustasten oder Gamepad-Knöpfe gerade gedrückt sind – auch für Aufnahmen und Clips.":
        "Mostra quali tasti, pulsanti del mouse o del gamepad sono premuti in questo momento – anche per registrazioni e clip.",
    "Notizen je Map und Killer":
        "Note per mappa e killer",
    "Ein paar Zeilen zu einer Map oder einem Killer, die im Spiel unter der Karte stehen, sobald die Map erkannt ist.":
        "Qualche riga su una mappa o un killer che compare sotto la mappa nel gioco appena la mappa è riconosciuta.",
    "Strg+F findet Seiten, Einstellungen, Maps und deine letzten Runden – und führt Befehle direkt aus.":
        "Ctrl+F trova pagine, impostazioni, mappe e i tuoi ultimi round – ed esegue subito i comandi.",
    "Map {share} ({right} von {n})":
        "mappa {share} ({right} su {n})",
    "Rolle {share} ({right} von {n})":
        "ruolo {share} ({right} su {n})",
    "Killer {share} ({right} von {n})":
        "killer {share} ({right} su {n})",
    "Richtig erkannt laut Seite: {list}":
        "Riconosciuto correttamente secondo la pagina: {list}",
    "Rundenergebnis aus der Survivor-Liste mitschreiben":
        "Registra il risultato del round dalla lista dei sopravvissuti",
    "alle 2 s ein Blick auf die Liste links; zeigt das Ergebnis unter „Letzte Runden“, bis die Stats-Seite es liefert":
        "uno sguardo alla lista a sinistra ogni 2 s; mostra il risultato in «Ultimi round» finché non arriva dalla pagina statistiche",
    "Fog Scout merkt sich am Rundenende, welche Survivor laut der Liste links tot oder entkommen sind, und zeigt daraus das Ergebnis der Runde („laut Liste“) unter „Letzte Runden“ und in den Serien, bis die Stats-Seite es liefert – die geht immer vor. „Diagnose kopieren“ vergleicht beides. Nur Bildpixel der Liste, nie Namen.":
        "A fine round Fog Scout si ricorda quali sopravvissuti sono morti o fuggiti secondo la lista a sinistra e ne mostra il risultato del round («secondo la lista») in «Ultimi round» e nelle serie finché non arriva dalla pagina statistiche – quella ha sempre la precedenza. «Copia diagnosi» confronta i due. Solo i pixel della lista, mai nomi.",
    "Haken":
        "uncino",
    "abgehängt":
        "sganciato",
    "am Boden":
        "a terra",
    "Treffer":
        "colpito",
    "tot/entkommen":
        "morto/fuggito",
    "Chase-Ende":
        "fine chase",
    "Spielereignis":
        "evento di gioco",
    "N / Shift+N":
        "N / Maiusc+N",
    "Zum nächsten / vorigen Spielereignis (Haken, Down …)":
        "All'evento di gioco successivo / precedente (uncino, a terra …)",
    "Alle Spielereignisse":
        "Tutti gli eventi di gioco",
    "Welche Spielereignisse die Zeitleiste zeigt und N / Shift+N anspringen.":
        "Quali eventi di gioco mostra la timeline e su quali saltano N / Maiusc+N.",
    "Beste Serie":
        "Serie migliore",
    "Aktuelle Serie":
        "Serie attuale",
    "Anzeigen auf":
        "Mostra su",
    "Beim Spiel":
        "Con il gioco",
    "Bildschirm 1":
        "Schermo 1",
    "Bildschirm 2":
        "Schermo 2",
    "Bildschirm 3":
        "Schermo 3",
    "Bildschirm 4":
        "Schermo 4",
    "Bildschirm: zeigt die Karte mit Timer und Zeilen gross auf einem anderen Bildschirm statt im Spiel (von links gezählt; läuft DBD selbst dort oder fehlt er, bleibt die Karte beim Spiel). Eigenes Fenster: alle Elemente stehen in einem normalen Fenster, das du verschieben und in der Grösse ändern kannst – im Spiel erscheint dann nichts; schliesst du es, steht das Overlay wieder beim Spiel.":
        "Schermo: mostra la mappa con timer e righe in grande su un altro schermo invece che nel gioco (contati da sinistra; se DBD gira lì o lo schermo manca, la mappa resta con il gioco). Finestra propria: tutti gli elementi stanno in una normale finestra che puoi spostare e ridimensionare – nel gioco allora non compare nulla; chiudendola l'overlay torna con il gioco.",
    "Overlay im eigenen Fenster: Karte und alle Elemente stehen jetzt dort statt im Spiel.":
        "Overlay in una finestra propria: la mappa e tutti gli elementi ora sono lì invece che nel gioco.",
    "Eigenes Overlay-Fenster geschlossen – das Overlay steht wieder beim Spiel.":
        "Finestra dell'overlay chiusa – l'overlay è di nuovo con il gioco.",
    "Eigenes Fenster (alle Elemente)":
        "Finestra propria (tutti gli elementi)",
    'Für 1920×1080 (Full HD)':
        'Per 1920×1080 (Full HD)',
    'Für 2560×1440 (2K)':
        'Per 2560×1440 (2K)',
    'Für 3440×1440 (Ultrawide)':
        'Per 3440×1440 (ultrawide)',
    'Für 3840×2160 (4K)':
        'Per 3840×2160 (4K)',
    'Neue Auflösung: passende Vorlage nehmen':
        'Nuova risoluzione: usa il modello adatto',
    'Läuft DBD zum ersten Mal in einer anderen Art von Fenster (16:9 statt Ultrawide, 1080p, 2K oder 4K), beginnt diese Grösse mit der passenden Vorlage „Für …“ statt mit dem Layout der vorigen. Eine schon eingerichtete Grösse wird nie überschrieben.':
        'Quando DBD gira per la prima volta in un altro tipo di finestra (16:9 invece di ultrawide, 1080p, 2K o 4K), quella dimensione parte dal modello adatto «Per …» invece che dal layout della precedente. Una dimensione già impostata non viene mai sovrascritta.',
    'DBD-Fenster {size}: Vorlage „{name}“ für diese Auflösung angewendet.':
        'Finestra di DBD {size}: applicato il modello «{name}» per questa risoluzione.',
    'Öffnet ein Fenster, das Schritt für Schritt durch diese Verbindung führt und zeigt, was schon erledigt ist.':
        'Apre una finestra che guida passo per passo in questo collegamento e mostra cosa è già fatto.',
    'Kopiert die Adresse, die im Spotify-Dashboard bei „Redirect URIs“ stehen muss.':
        "Copia l'indirizzo da inserire in «Redirect URIs» nella dashboard di Spotify.",
    'Schliesst dieses Fenster und springt zum Kasten dieser Verbindung in den Einstellungen – dort steht alles, was sie kann.':
        "Chiude questa finestra e passa al riquadro di questo collegamento nelle impostazioni: lì c'è tutto ciò che può fare.",
    '{name} verbinden':
        'Collega {name}',
    'Schritt für Schritt: was erledigt ist, steht rechts. Das Fenster kann offen bleiben, während du im Browser bist.':
        "Passo per passo: a destra c'è scritto cosa è fatto. La finestra può restare aperta mentre sei nel browser.",
    'erledigt':
        'fatto',
    'offen':
        'da fare',
    'Redirect-URI kopieren':
        'Copia Redirect URI',
    'Redirect-URI kopiert.':
        'Redirect URI copiato.',
    'Alle Einstellungen zeigen':
        'Mostra tutte le impostazioni',
    'Im Developer-Dashboard „Create app“ anlegen: Name frei, als API „Web API“ wählen und bei „Redirect URIs“ genau die Adresse unten eintragen.':
        "Nella dashboard sviluppatori scegli «Create app»: nome libero, «Web API» come API e in «Redirect URIs» esattamente l'indirizzo qui sotto.",
    'Die „Client ID“ der App kopieren und hier einfügen.':
        "Copia il «Client ID» dell'app e incollalo qui.",
    'Mit Spotify verbinden – der Browser fragt einmal nach der Freigabe.':
        'Connetti a Spotify: il browser chiede il consenso una volta.',
    'Einschalten: die Musikkarte zeigt dann, was als Nächstes kommt.':
        'Attiva: la scheda della musica mostra poi cosa viene dopo.',
    'In der Google Cloud Console ein Projekt anlegen und „YouTube Data API v3“ aktivieren.':
        'Nella Google Cloud Console crea un progetto e abilita «YouTube Data API v3».',
    'Unter „Anmeldedaten“ einen OAuth-Client vom Typ „Desktop-App“ erstellen, die JSON-Datei herunterladen und hier laden.':
        'In «Credenziali» crea un client OAuth di tipo «App desktop», scarica il file JSON e caricalo qui.',
    'Unter „Zielgruppe“ die App veröffentlichen – sonst läuft die Anmeldung alle 7 Tage ab.':
        "In «Pubblico» pubblica l'app, altrimenti l'accesso scade ogni 7 giorni.",
    'Mit YouTube verbinden – der Browser fragt einmal nach der Freigabe.':
        'Connetti a YouTube: il browser chiede il consenso una volta.',
    'Einschalten: neue Clips werden dann von selbst hochgeladen.':
        'Attiva: i nuovi clip vengono poi caricati da soli.',
    'In der {ki_site} einen API-Key anlegen und kopieren.':
        'Nella {ki_site} crea una chiave API e copiala.',
    'Den Key hier einfügen und prüfen.':
        'Incolla qui la chiave e verificala.',
    'Unten „Alle Einstellungen zeigen“ klicken und im Kasten „{ki}“ anhaken, wobei {ki} helfen darf – jedes Häkchen ist eine eigene Stelle.':
        'Clicca sotto «Mostra tutte le impostazioni» e spunta nel riquadro «{ki}» dove {ki} può aiutare: ogni spunta è un punto a sé.',
    '{done} von {total} Schritten erledigt':
        '{done} passi su {total} fatti',
    'Alle Schritte erledigt.':
        'Tutti i passi fatti.',
    'Unter dem Namen der neuen Datei steht eine Verknüpfung.':
        "Sotto il nome del nuovo file c'è un collegamento.",
    'die Datei ist nicht mehr die, die eingereiht wurde':
        'il file non è più quello messo in coda',
    'der Clip ist vielleicht nicht geschnitten – bitte ansehen und von Hand neu einreihen':
        'la clip forse non è stata tagliata – controllala e rimettila in coda a mano',
    'die Datei ist inzwischen eine andere':
        'nel frattempo il file è un altro',
    'die Datei liegt nicht im Aufnahmeordner':
        'il file non è nella cartella registrazioni',
    'OBS nimmt inzwischen etwas anderes auf – nicht angefasst, die eigene Aufnahme war schon zu Ende':
        'Nel frattempo OBS registra altro – non toccato, la nostra registrazione era già finita',
    'Der Verlauf ist gerade gesperrt – nicht (vollständig) gelöscht. Später noch einmal versuchen.':
        'La cronologia è bloccata in questo momento – non eliminata (del tutto). Riprova più tardi.',
    'Die Kopie in {folder}/ konnte nicht angelegt werden.':
        'Impossibile creare la copia in {folder}/.',
    'Die Einstellungen konnten nicht gespeichert werden – nichts geändert.':
        'Impossibile salvare le impostazioni – nulla è cambiato.',
    'Der Aufnahme-Index ist gerade gesperrt – {file} wird eingetragen, sobald es geht.':
        'L’indice delle registrazioni è bloccato al momento – {file} verrà inserito appena possibile.',
    'Mehr als {n} Untertitel gehen nicht.':
        'Non sono possibili più di {n} sottotitoli.',
    'Der gelesene Text ist zu lang.':
        'Il testo letto è troppo lungo.',
    'Diese Map hat schon {n} eigene Zuordnungen.':
        'Questa mappa ha già {n} assegnazioni personali.',
    'Das Aufnahme-Laufwerk lässt sich nicht lesen – Platte neu anstecken. Bis dahin werden die Runden nicht aufgenommen.':
        "L'unità di registrazione non è leggibile – ricollega il disco. Fino ad allora le partite non vengono registrate.",
    'Aufnahme-Laufwerk fast voll – die Runden werden nicht aufgenommen.':
        'Unità di registrazione quasi piena – le partite non vengono registrate.',
    '{n} Runden in Folge wurden nicht aufgenommen: {why}':
        '{n} partite di fila non sono state registrate: {why}',
    'Die Runde wurde nicht aufgenommen: {why}':
        'La partita non è stata registrata: {why}',
    'Aufnahme-Laufwerk nicht lesbar':
        'Unità di registrazione non leggibile',
    'Aufnahme-Laufwerk fast voll':
        'Unità di registrazione quasi piena',
    'OBS hat die Aufnahme nicht gestartet':
        'OBS non ha avviato la registrazione',
    'OBS hat die Aufnahme vor dem Rundenende beendet':
        'OBS ha terminato la registrazione prima della fine della partita',
    'OBS nimmt nicht mehr auf – von dieser Runde fehlt der Rest oder alles.':
        'OBS non registra più – manca il resto di questa partita o tutta.',
    'Aufnahme-Laufwerk nicht lesbar – nichts gestartet':
        'Unità di registrazione non leggibile – niente avviato',
    'Runde nicht aufgenommen':
        'Partita non registrata',
    'Platte nicht lesbar':
        'Disco non leggibile',
    '{n} Runden fehlen':
        'mancano {n} partite',
    'letzte Runde fehlt':
        "manca l'ultima partita",
    '{n} nicht aufgenommen':
        '{n} non registrate',
    'Du':
        'Tu',
    'Erster Treffer':
        'Primo colpo',
    'Erster Down':
        'Primo a terra',
    'Erster Haken':
        'Primo uncino',
    '{n} erkannt':
        '{n} riconosciuti',
    'Chase-Uhr':
        'Cronometro chase',
    'Rundenbericht':
        'Resoconto del round',
    'Von dieser Runde sind nur die Punkte bekannt.':
        'Di questo round si conoscono solo i punti.',
    '‹ Ältere Runde':
        '‹ Round precedente',
    'Neuere Runde ›':
        'Round successivo ›',
    'In dieser Auswahl ist keine Runde mit Verlauf.':
        'Nessun round di questa selezione ha una cronologia.',
    'Klick auf die Zeitachse oder Doppelklick auf eine Zeile springt in die Aufnahme.':
        'Un clic sulla linea del tempo o un doppio clic su una riga salta nella registrazione.',
    'Zeit':
        'Tempo',
    'Ereignis':
        'Evento',
    'Wer':
        'Chi',
    'Die Stelle ist in dieser Aufnahme nicht bekannt – sie öffnet ohne Sprung.':
        'Questo momento non è noto nella registrazione: si apre senza salto.',
    'Die Ereignisse liest Fog Scout während der Runde aus der Survivor-Liste, die Punkte aus den Einblendungen oben rechts. Was dabei nicht erkannt wurde, fehlt hier; ohne laufende Aufnahme sind die Zeiten auf etwa 2 Sekunden genau. Farming-Runden und Runden vor Version 1.57.145 haben keinen Verlauf. Der rote Balken zeigt die Zeit am Haken, ein höherer Strich mehr Punkte.':
        "Fog Scout legge gli eventi dall'elenco dei survivor durante il round e i punti dai messaggi in alto a destra. Ciò che non è stato riconosciuto qui manca; senza una registrazione in corso i tempi sono precisi a circa 2 secondi. I round di farming e quelli precedenti alla versione 1.57.145 non hanno una cronologia. La barra rossa mostra il tempo sull'uncino, una linea più alta più punti.",
    'Verlauf der Runde':
        'Andamento del round',
    'Zeigt den Verlauf der Runde auf einer Zeitachse: Treffer, Downs, Haken, Rettungen und Punkte. Ein Klick springt in die Aufnahme.':
        'Mostra il round su una linea del tempo: colpi, atterramenti, uncini, salvataggi e punti. Un clic salta nella registrazione.',
    'Zeigt die nächstältere Runde der Auswahl, die einen Verlauf hat.':
        'Mostra il round precedente della selezione che ha una cronologia.',
    'Zeigt die nächstneuere Runde der Auswahl, die einen Verlauf hat.':
        'Mostra il round successivo della selezione che ha una cronologia.',
    'Zeitfenster':
        'Intervallo di tempo',
    'Suche läuft …':
        'Ricerca in corso …',
    'Szenen: {n} · Aufnahmen: {k}':
        'Scene: {n} · registrazioni: {k}',
    '{n} durchsucht':
        '{n} esaminate',
    'mindestens {n}×':
        'almeno {n}×',
    'innerhalb {n} s':
        'entro {n} s',
    'Szene ansehen':
        'Guarda la scena',
    'Stelle':
        'Punto',
    'Szene':
        'Scena',
    'Suche fehlgeschlagen – Details in fogscout.log':
        'Ricerca non riuscita – dettagli in fogscout.log',
    '{n}× {what} in {s} s':
        '{n}× {what} in {s} secondi',
    'die neuesten {n} gezeigt':
        'mostrate le {n} più recenti',
    '{n} ohne Ereignisse':
        '{n} senza eventi',
    'Gesucht wird in den Ereignissen, die Fog Scout während der Aufnahme aus der Survivor-Liste gelesen hat. Was dabei nicht erkannt wurde, findet die Suche nicht. Gezählt werden alle Survivor zusammen. Aufnahmen vor Version 1.57.135 haben keine Ereignisse. Die Suche erstellt keine Clips.':
        "La ricerca esamina gli eventi che Fog Scout ha letto dall'elenco dei survivor durante la registrazione. Ciò che allora non è stato riconosciuto non viene trovato. Tutti i survivor sono contati insieme. Le registrazioni precedenti alla versione 1.57.135 non hanno eventi. La ricerca non crea clip.",
    'Szenen':
        'Scene',
    'Öffnet die Aufnahme ein paar Sekunden vor der markierten Szene.':
        'Apre la registrazione alcuni secondi prima della scena selezionata.',
    'Im Video zeigen:':
        'Mostra nel video:',
    'Aus: Das Element ist nur im Spiel zu sehen, nicht in der Aufnahme. Gilt sofort, auch während einer Aufnahme. Infos, die in der Karte stehen, gehören zur Karte.':
        "Disattivato: l'elemento si vede solo nel gioco, non nella registrazione. Vale subito, anche durante una registrazione. Le informazioni disegnate nella mappa fanno parte della mappa.",
    'In dieser Auswahl ist keine Killer-Runde mit Verlauf.':
        'Nessun round da killer di questa selezione ha una cronologia.',
    'Deine letzten {n} Runden (davor): {times}':
        'I tuoi ultimi {n} round (prima): {times}',
    'Median, {n} Runden · meist {low}–{high}':
        'Mediana, {n} round · di solito {low}–{high}',
    'Killer und Maps mit weniger als {n} Runden stehen nicht in den Tabellen.':
        'I killer e le mappe con meno di {n} round non sono nelle tabelle.',
    'Zeit ab dem Map-Banner, nur normale Killer-Runden mit Verlauf (seit Version 1.57.145). Median heisst: Die Hälfte der Runden war schneller, die andere langsamer – einzelne sehr lange Runden verzerren ihn nicht. Hat Fog Scout in einer Runde etwas übersehen (ein Haken ohne Down davor), zählt die fragliche Zeit nicht mit.':
        "Tempo dal banner della mappa, solo round normali da killer con cronologia (dalla versione 1.57.145). Mediana significa: metà dei round è stata più veloce, l'altra metà più lenta – singoli round molto lunghi non la falsano. Se Fog Scout ha perso qualcosa in un round (un uncino senza un atterramento prima), il tempo dubbio non viene contato.",
    'Aus der YouTube-Warteschlange nehmen':
        'Rimuovi dalla coda di YouTube',
    'YouTube: aus der Warteschlange genommen – {file}':
        'YouTube: rimosso dalla coda – {file}',
    'Der Datenordner {folder} ist eine Verknüpfung auf einen anderen Ordner. Fog Scout läuft mit Administratorrechten und schreibt deshalb nicht hinein.\n\nBitte die Verknüpfung entfernen und die Dateien in einen normalen Ordner an dieser Stelle legen.':
        "La cartella dei dati {folder} è un collegamento a un'altra cartella. Fog Scout viene eseguito con diritti di amministratore e quindi non vi scrive.\n\nRimuovi il collegamento e metti i file in una cartella normale al suo posto.",
    'Die alte Autostart-Aufgabe entfernt nur das Setup oder ein Administrator.':
        'Solo il setup o un amministratore può rimuovere la vecchia attività di avvio automatico.',
    'Festlegen, in welchen Regionen DBD Matches sucht':
        'Scegli in quali regioni DBD cerca le partite',
    'Zur Seite Server: festlegen, in welchen Regionen DBD Matches sucht.':
        'Alla pagina Server: scegli in quali regioni DBD cerca le partite.',
    'PC und Server':
        'PC e server',
    'Region und Ping stammen aus älteren Runden – seit Version 1.57.196 misst Fog Scout den Spielserver nicht mehr.':
        'Regione e ping provengono da round più vecchi – dalla versione 1.57.196 Fog Scout non misura più il server di gioco.',
    'Verknüpfungen eingerichtet – Fog Scout startet ohne Administratorrechte.':
        'Collegamenti creati – Fog Scout si avvia senza diritti di amministratore.',
    'alle erlaubt':
        'tutte consentite',
    '{free} von {total} erlaubt':
        '{free} di {total} consentite',
    'Keine Runden mit Ping oder Aussetzern und einem Ergebnis von der Stats-Seite in dieser Auswahl.':
        'Nessun round con ping o interruzioni e un risultato dalla pagina delle statistiche in questa selezione.',
    'Installiert wird nie, solange DBD läuft. „Automatisch“ startet das nicht signierte Setup von selbst – nur Windows fragt noch nach Administratorrechten. Die Prüfsumme (SHA-256) stammt aus demselben Release: Sie erkennt beschädigte Downloads, kein übernommenes Projekt.':
        'Non si installa nulla mentre DBD è in esecuzione. «Automaticamente» avvia da solo il setup non firmato – solo Windows chiede ancora i diritti di amministratore. Il checksum (SHA-256) proviene dalla stessa release: rileva download danneggiati, non un progetto compromesso.',
    'Startet das Programm bei der Anmeldung im Infobereich.':
        "Avvia il programma nell'area di notifica quando accedi.",
    'Startet DBD und ist OBS nicht erreichbar, startet das Programm OBS einmal minimiert im Infobereich – nur, wenn kein OBS-Fenster offen ist. OBS bleibt offen, wenn DBD beendet wird.':
        "Quando DBD si avvia e OBS non è raggiungibile, il programma avvia OBS una volta, ridotto a icona nell'area di notifica – solo se nessuna finestra di OBS è aperta. OBS resta aperto quando DBD viene chiuso.",
    'Ping = Median zur Server-Region während der Runde, Aussetzer = Lücken im Empfang vom Spielserver – beides nur in Runden bis Version 1.57.195. Ergebnis laut Stats-Seite.':
        'Ping = mediana verso la regione del server durante il round, interruzioni = vuoti nella ricezione dal server di gioco – entrambi solo nei round fino alla versione 1.57.195. Risultato dalla pagina delle statistiche.',
    'Höchstens {n} auf einmal. Die Werte kommen aus dem, was Fog Scout ohnehin misst (Systemwerte, deine Runden und Match-Daten, Punkte, Bloodpoints) – nichts Neues aus dem Spiel, nichts wird gesendet. Zu sehen, solange die Karte zu sehen ist; FPS nur mit HWiNFO.':
        'Al massimo {n} alla volta. I valori vengono da ciò che Fog Scout misura comunque (valori di sistema, i tuoi round e i dati delle partite, punti, punti sangue) – niente di nuovo dal gioco, nulla viene inviato. Visibili finché è visibile la mappa; FPS solo con HWiNFO.',
    'Bis zu sechs kleine Diagramme im Balken: Punkte, Kills heute, die letzten zehn Runden, FPS …':
        'Fino a sei piccoli grafici nella barra: punti, uccisioni di oggi, gli ultimi dieci round, FPS …',
    '{k} als Killer · {s} als Survivor': '{k} da killer · {s} da sopravvissuto',
    '{n} Runden · {four}× 4K': '{n} round · {four}× 4K',
    'noch kein Ergebnis': 'ancora nessun risultato',
    'Killer auf dieser Map': 'Killer su questa mappa',
    'Noch keine Runde auf dieser Map gespielt.': 'Nessun round ancora giocato su questa mappa.',
    'zuletzt am {date}': 'ultima il {date}',
    'Carbon – am genauesten, fast dreimal so teuer wie Helium':
        'Carbon – il più preciso, quasi tre volte il prezzo di Helium',
    'Helium – empfohlen':
        'Helium – consigliato',
    'Flash-Lite – am günstigsten':
        'Flash-Lite – il più economico',
    '{ki}: Das sieht nicht wie ein API-Key aus.':
        '{ki}: non sembra una chiave API.',
    'Abrechnung ist aktiv, ich bin 18 oder älter':
        'La fatturazione è attiva e ho almeno 18 anni',
    'Nur mit einem bezahlten API-Key: Er muss zu einem Google-Projekt mit aktiver Abrechnung gehören, und du musst mindestens 18 Jahre alt sein. Ob die Abrechnung aktiv ist, kann Fog Scout nicht prüfen. Was du in diesem Kasten anhakst, geht damit an {company} ({host}): deine Fragen und Bitten, der Schnitt und Werte deiner Statistik als Zahlen und – wo du Bilder erlaubst – Bilder, die Spielernamen zeigen können. Gesendet wird nur auf deinen Klick, mit deinem eigenen API-Key und auf deine Kosten.':
        'Solo con una chiave API a pagamento: deve appartenere a un progetto Google con fatturazione attiva e devi avere almeno 18 anni. Fog Scout non può verificare se la fatturazione è attiva. Ciò che spunti in questo riquadro va così a {company} ({host}): le tue domande e richieste, il montaggio e i valori delle tue statistiche come numeri e – dove consenti le immagini – immagini che possono mostrare nomi di giocatori. Viene inviato solo al tuo clic, con la tua chiave API e a tue spese.',
    # FSC-0016: the choice of the AI service
    'Gemini nur mit einem bezahlten API-Key (Google-Projekt mit aktiver Abrechnung) und ab 18 Jahren.':
        'Gemini solo con una chiave API a pagamento (progetto Google con fatturazione attiva) e dai 18 anni in su.',
    'KI-Dienst':
        'Servizio IA',
    'Gilt für alle Funktionen in diesem Kasten. Jeder Dienst hat seinen eigenen API-Key, sein Modell und seine Kosten.':
        'Vale per tutte le funzioni in questo riquadro. Ogni servizio ha la propria chiave API, il proprio modello e i propri costi.',
    '{name} benutzen?':
        'Usare {name}?',
    'Was du in diesem Kasten anhakst, geht damit an {company} ({host}): deine Fragen und Bitten, der Schnitt und Werte deiner Statistik als Zahlen und – wo du Bilder erlaubst – Bilder, die Spielernamen zeigen können. Gesendet wird nur auf deinen Klick, mit deinem eigenen API-Key und auf deine Kosten.':
        'Ciò che spunti in questo riquadro va così a {company} ({host}): le tue domande e richieste, il montaggio e i valori delle tue statistiche come numeri e – dove consenti le immagini – immagini che possono mostrare nomi di giocatori. Viene inviato solo al tuo clic, con la tua chiave API e a tue spese.',
    'Einverstanden':
        'Accetto',
    'Den gespeicherten API-Key für {ki} löschen? Beim Anbieter bleibt er gültig, bis du ihn dort widerrufst.':
        'Eliminare la chiave API salvata per {ki}? Presso il fornitore resta valida finché non la revochi lì.',
    '{ki}: Kein gleich teures oder günstigeres Modell verfügbar – angehalten, damit kein teureres benutzt wird. Unter Einstellungen → Verbindungen lässt sich ein anderes Modell wählen.':
        '{ki}: nessun modello di prezzo uguale o inferiore disponibile – fermato, per non usarne uno più caro. In Impostazioni → Connessioni puoi scegliere un altro modello.',
    '{ki}: Bitte zuerst bestätigen, wohin Fragen und Bilder gehen – unter Einstellungen → Verbindungen „Key prüfen“ klicken.':
        '{ki}: conferma prima dove vanno domande e immagini – fai clic su «Verifica chiave» in Impostazioni → Connessioni.',
    'Astra – am genauesten, viermal so teuer wie Sol':
        'Astra – il più preciso, quattro volte il prezzo di Sol',
    'Sol – empfohlen':
        'Sol – consigliato',
    'Terra – halber Preis von Sol':
        'Terra – metà prezzo di Sol',
    'Luna – am günstigsten':
        'Luna – il più economico',
    '{ki}: Mehrere Modelle sind nicht mehr verfügbar – noch einmal versuchen, dann wird das nächste gefragt.':
        '{ki}: diversi modelli non sono più disponibili – riprova, poi viene interpellato il successivo.',
    'Google hat „nicht speichern“ nicht angenommen – angehalten, damit dort nichts gespeichert wird. Speichern lässt Fog Scout nie zu.':
        'Google non ha accettato «non memorizzare» – interrotto, così lì non viene memorizzato nulla. Fog Scout non consente mai la memorizzazione.',
    'Neustart nötig':
        'Riavvio necessario',
    'nicht gespeichert – die Einstellungen liessen sich nicht schreiben, der Key gilt bis zum Beenden':
        'non salvata – non è stato possibile scrivere le impostazioni, la chiave vale fino alla chiusura',
    'Der gelöschte Key davor kann noch in der Datei auf diesem PC stehen – „Key löschen“ versucht es noch einmal, der neue Key bleibt.':
        'La chiave precedente eliminata potrebbe essere ancora nel file su questo PC – «Elimina chiave» riprova, la nuova chiave resta.',
    'Hier steht ein anderes Bild: Die Antwort von {ki} gilt nur für das, nach dem du gefragt hast.':
        "Questa è un'altra immagine: la risposta di {ki} vale solo per quella su cui hai chiesto.",
    'Achtung: „Beim Speichern anwenden“ ist aus – geprüft wurde mit den Zensur-Kästen, der Export verdeckt sie nicht.':
        "Attenzione: «Applica al salvataggio» è disattivato – il controllo è stato fatto con i riquadri di censura, l'esportazione non li copre.",
    'Achtung: {n} Zensur-Kasten/Kästen gelten nicht den ganzen Schnitt lang – geprüft wurde durchgehend verdeckt, im Export ist die Stelle ausserhalb ihrer Zeit zu sehen.':
        "Attenzione: {n} riquadri di censura non valgono per tutto il montaggio – il controllo li ha coperti sempre, nell'esportazione il punto si vede fuori dal loro tempo.",
    'KI-Karte nach dem Ersetzen der Einstellungen':
        'Riquadro IA dopo la sostituzione delle impostazioni',
    'Ohne die Anfragen an ein Modell mit unbekanntem Preis: {n} in dieser Sitzung, {m} in diesem Monat.':
        'Senza le richieste a un modello dal prezzo sconosciuto: {n} in questa sessione, {m} in questo mese.',
    '{ki}: Die Einstellungen wurden ersetzt – bitte zuerst Fog Scout neu starten.':
        '{ki}: le impostazioni sono state sostituite – riavvia prima Fog Scout.',
    'KI-Dienst, Key oder Freigabe haben sich inzwischen geändert – das Ergebnis gilt nicht mehr. Bitte noch einmal fragen.':
        "Nel frattempo il servizio IA, la chiave o l'autorizzazione sono cambiati – il risultato non è più valido. Chiedi di nuovo.",
    'KI-Dienst, Key oder Freigabe haben sich inzwischen geändert – nichts davon benutzt. Bitte noch einmal fragen.':
        "Nel frattempo il servizio IA, la chiave o l'autorizzazione sono cambiati – non è stato usato nulla. Chiedi di nuovo.",
    '{model} – Preis unbekannt':
        '{model} – prezzo sconosciuto',
    'Neueres Modell: {model} (Preis unbekannt – nicht von selbst benutzt). Du kannst es unter „Modell“ selbst wählen.':
        'Modello più recente: {model} (prezzo sconosciuto – non usato automaticamente). Puoi sceglierlo tu in «Modello».',
    'unbekannt':
        'sconosciuto',
    'Kosten: unbekannt – für {model} kennt Fog Scout keinen Preis. Abgerechnet wird in der {ki_site}.':
        'Costo: sconosciuto – Fog Scout non conosce il prezzo di {model}. La fatturazione è nella {ki_site}.',
    'Ohne {n} Anfragen an ein Modell mit unbekanntem Preis.':
        'Senza {n} richieste a un modello dal prezzo sconosciuto.',
    '{ki}: Der Key ist hier gelöscht, aber die Einstellungen liessen sich nicht speichern – er kann noch in der Datei auf diesem PC stehen. Bitte „Key löschen“ noch einmal klicken.':
        '{ki}: la chiave è eliminata qui, ma non è stato possibile salvare le impostazioni – può essere ancora nel file su questo PC. Fai di nuovo clic su «Elimina chiave».',
    "Nicht gespeichert – der bisherige Key gilt weiter.":
        "Non salvata – resta valida la chiave precedente.",
    # FSC-0012: back and forward between the pages
    'Vorwärts':
        'Avanti',
    'Seite zurück':
        'Pagina indietro',
    'Zurück zur Seite und zum Bereich davor (Alt+Links oder die Zurück-Taste der Maus).':
        'Torna alla pagina e alla sezione precedenti (Alt+Freccia sinistra o il tasto Indietro del mouse).',
    'Seite vor':
        'Pagina avanti',
    'Wieder vorwärts, nach einem Zurück (Alt+Rechts oder die Vorwärts-Taste der Maus).':
        'Di nuovo avanti, dopo essere tornati indietro (Alt+Freccia destra o il tasto Avanti del mouse).',
    # FSC-0045
    'Dieses Projekt hat Zoom und Zeichnungen. Frühere Versionen haben die Zeichnungen dabei falsch angezeigt. Bitte prüfe jede Zeichnung vor dem Export.':
        'Questo progetto contiene uno zoom e disegni. Le versioni precedenti mostravano i disegni nel punto sbagliato. Controlla ogni disegno prima di esportare.',
    'Die Vorschläge gehören zu {file} – übernehmen geht nur auf einem Bild dieser Aufnahme.':
        "I suggerimenti appartengono a {file} – si possono accettare solo su un'immagine di questa registrazione.",
    'Dieses Projekt hat Zoom und Zensurkästen. Frühere Versionen haben die Kästen dabei falsch angezeigt. Bitte prüfe jeden Kasten vor dem Export.':
        'Questo progetto contiene uno zoom e riquadri di censura. Le versioni precedenti mostravano i riquadri nel punto sbagliato. Controlla ogni riquadro prima di esportare.',
    'Erneut auf YouTube hochladen …':
        'Carica di nuovo su YouTube …',
    'Erneut auf YouTube hochladen':
        'Carica di nuovo su YouTube',
    'Hochladen':
        'Carica',
    '{file} noch einmal hochladen?\n\nDas alte Video bleibt auf YouTube, falls es noch da ist. Der Upload zählt zum Tageslimit. Ist er fertig, führt der Link hier zum neuen Video.':
        "Caricare di nuovo {file}?\n\nIl vecchio video resta su YouTube, se c'è ancora. Il caricamento conta per il limite giornaliero. Una volta completato, il link qui porta al nuovo video.",
    'Solange YouTube-Uploads warten, bleiben die Tonauswahl für Sofort-Clips und „Nur den hörbaren Ton hochladen“ so, wie sie jetzt sind.':
        'Finché ci sono caricamenti su YouTube in attesa, la scelta dell\'audio per le clip istantanee e "Carica solo l\'audio udibile" restano come sono adesso.',
    'Warteschlange nicht gespeichert ({error}) – bis es klappt, geht nichts hoch':
        'coda non salvata ({error}) – finché non riesce, non viene caricato nulla',
    'Warteschlange nicht lesbar ({error}) – bis es klappt, geht nichts hoch':
        'coda non leggibile ({error}) – finché non riesce, non viene caricato nulla',
    'YouTube: {why}':
        'YouTube: {why}',
    'YouTube nimmt keine Daten mehr an':
        'YouTube non accetta più dati',
    'YouTube: ein Video ist vielleicht schon oben – bitte auf YouTube nachsehen':
        'YouTube: un video forse è già online – controlla su YouTube',
    'wartet auf deine Antwort':
        'in attesa della tua risposta',
    'YouTube bestätigt den Upload nicht':
        'YouTube non conferma il caricamento',
    'die Datei ist gerade nicht lesbar':
        'al momento il file non è leggibile',
    'der Aufnahme-Index ist gerade nicht lesbar':
        'al momento l’indice delle registrazioni non è leggibile',
    'wartet auf den YouTube-Upload oder ist in einem Editor offen':
        'in attesa del caricamento su YouTube o aperto in un editor',
    'die Warteschlange ist gerade nicht lesbar':
        'al momento la coda non è leggibile',
    'Tageskontingent aufgebraucht':
        'quota giornaliera esaurita',
    'YouTube: nicht herausgenommen – {file}: {why}':
        'YouTube: non rimosso dalla coda – {file}: {why}',
    'YouTube: nicht eingereiht – {file}: {why}':
        'YouTube: non messo in coda – {file}: {why}',
    'Wartende YouTube-Uploads':
        'Caricamenti su YouTube in attesa',
    'Es warten noch Uploads von früher ({n}):\n\n{files}\n\nSollen sie zu YouTube hochgeladen werden? Bis zu deiner Antwort geht keiner davon hoch. Für den Ton gilt, was jetzt in den Einstellungen gewählt ist. „Nicht hochladen“ nimmt sie aus der Warteschlange, die Dateien bleiben.':
        'Ci sono ancora caricamenti precedenti in attesa ({n}):\n\n{files}\n\nCaricarli su YouTube? Finché non rispondi non ne viene caricato nessuno. Per l\'audio vale ciò che è scelto ora nelle impostazioni. "Non caricare" li toglie dalla coda, i file restano.',
    '… und {n} weitere':
        '… e altri {n}',
    'Nicht hochladen':
        'Non caricare',
    'YouTube: {n} Uploads von früher aus der Warteschlange genommen.':
        'YouTube: caricamenti precedenti rimossi dalla coda: {n}.',
    'YouTube: {n} Uploads von früher freigegeben.':
        'YouTube: caricamenti precedenti approvati: {n}.',
    'YouTube: Das ist noch nicht gespeichert. Endet Fog Scout vorher, geht {file} nicht hoch.':
        'YouTube: non è ancora salvato. Se Fog Scout si chiude prima, {file} non viene caricato.',
    'YouTube: Das ist noch nicht gespeichert. Endet Fog Scout vorher, steht {file} beim nächsten Start wieder in der Warteschlange.':
        'YouTube: non è ancora salvato. Se Fog Scout si chiude prima, al prossimo avvio {file} è di nuovo in coda.',
    'YouTube: Die Upload-Warteschlange war nicht lesbar und beginnt leer. Die alte Datei liegt als {file} daneben.':
        'YouTube: la coda dei caricamenti non era leggibile e riparte vuota. Il vecchio file resta accanto come {file}.',
    'YouTube: {file} ist vielleicht schon oben – bitte auf YouTube nachsehen. Von selbst lädt Fog Scout das Video nicht noch einmal hoch.':
        'YouTube: {file} forse è già online – controlla su YouTube. Fog Scout non carica di nuovo il video da solo.',
    'YouTube: Die Warteschlange liess sich nicht leeren. Beim nächsten Start fragt Fog Scout, ob ihre Uploads hochgehen.':
        'YouTube: non è stato possibile svuotare la coda. Al prossimo avvio Fog Scout chiede se caricarne i video.',
    'In {files} lässt sich der Ton nicht trennen. Ausgeschaltet, dort aber vielleicht noch zu hören: {sources}.':
        'L’audio di {files} non si può separare. Disattivato, ma lì forse ancora udibile: {sources}.',
    'Trotzdem exportieren':
        'Esporta comunque',
    'Eine Tonspur: {source} ist hier mit drin, obwohl du es sonst ausschaltest.':
        'Una sola traccia audio: qui c’è anche {source}, che di solito disattivi.',
    'Keine eigene Spur in {files}, von dort darum nicht im Clip: {sources}.':
        'Nessuna traccia propria in {files}, quindi da lì non entra nella clip: {sources}.',
    '{files} ist stumm, weil sich der Ton nicht sicher trennen liess. Beim Export wäre er wieder zu hören, auch was für diesen Clip ausgeschaltet war.':
        "{files} è muta perché l'audio non si poteva separare con certezza. Nell'esportazione si sentirebbe di nuovo, anche ciò che era disattivato per questa clip.",
    'Ohne diesen Ton exportieren':
        'Esporta senza questo audio',
    'Exportiert den Clip, die genannten Quellen fehlen darin.':
        'Esporta la clip; le sorgenti indicate non ci saranno.',
    'Sie sind stumm, weil sich der für Clips gewählte Ton nicht sicher trennen lässt – im Editor lässt er sich zurückholen.':
        'Sono mute perché l’audio scelto per le clip non si può separare con certezza – nell’editor si può recuperare.',
    'Sie sind stumm: Keine der für Clips gewählten Tonquellen gibt es in dieser Aufnahme einzeln.':
        'Sono mute: nessuna delle fonti audio scelte per le clip è separata in questa registrazione.',
    'Der Sofort-Clip ist stumm, weil sich der gewählte Ton nicht sicher trennen lässt – im Editor lässt er sich zurückholen.':
        'La clip istantanea è muta perché l’audio scelto non si può separare con certezza – nell’editor si può recuperare.',
    'YouTube: ein stummer Sofort-Clip geht nicht von selbst hoch, nur von Hand.':
        'YouTube: una clip istantanea muta non viene caricata da sola, solo a mano.',
    'Als neue Vorlage speichern':
        'Salva come nuovo preset',
    'Speichert Position und Grösse aller Elemente als neue Vorlage unter dem eingegebenen Namen – danach oben unter „Vorlage“ wählbar. Gibt es den Namen schon, fragt Fog Scout, bevor die alte Vorlage ersetzt wird.':
        'Salva posizione e dimensione di tutti gli elementi come nuovo preset con il nome inserito – poi è selezionabile in alto sotto «Preset». Se il nome esiste già, Fog Scout chiede prima di sostituire il vecchio preset.',
    'Schreibt die jetzige Anordnung – Position und Grösse aller Elemente – in die gewählte eigene Vorlage, nach einer Rückfrage. Nur für eigene Vorlagen: die mitgelieferten bleiben, wie sie sind. Ohne diesen Klick ändert sich eine Vorlage nie.':
        'Scrive la disposizione attuale – posizione e dimensione di tutti gli elementi – nel preset personale scelto, dopo una richiesta di conferma. Solo per i preset personali: quelli forniti restano come sono. Senza questo clic un preset non cambia mai.',
    'Vorlage speichern':
        'Salva preset',
    'Die Vorlage „{name}“ mit der jetzigen Anordnung überschreiben? Was sie bisher enthielt, geht verloren.':
        'Sovrascrivere il preset «{name}» con la disposizione attuale? Ciò che conteneva finora va perso.',
    'Überschreiben':
        'Sovrascrivi',
    'Layout für {size}, automatisch geladen':
        'Layout per {size}, caricato automaticamente',
    'Vorlage: {name}':
        'Preimpostazione: {name}',
    'Keine Vorlage angewendet':
        'Nessun preset applicato',
    'gespeichert':
        'salvato',
    'geändert, nicht gespeichert':
        'modificato, non salvato',
    'geändert':
        'modificato',
    'angewendet':
        'applicato',
    'automatisch angewendet':
        'applicato automaticamente',
    'Eine Vorlage ändert sich nie von selbst – erst „Speichern“ schreibt die jetzige Anordnung hinein.':
        'Un preset non cambia mai da solo – solo «Salva» vi scrive la disposizione attuale.',
    'Gemerkte Fenstergrössen: {n}':
        'Dimensioni della finestra memorizzate: {n}',
    'Ausrichtung':
        'Orientamento',
    'Quer (nebeneinander)':
        'Orizzontale (affiancati)',
    'Hoch (untereinander)':
        'Verticale (uno sotto l’altro)',
    # FSC-0088
    "Neben dem Spielbild ist hier kein schwarzer Rand: An diesem Platz sind die Systemwerte nicht zu sehen. Nimm „Direkt über der Karte“ oder „Eigene Position“.":
        "Qui non c'è una banda nera accanto all'immagine del gioco: in questa posizione i valori di sistema non si vedono. Scegli «Subito sopra la mappa» o «Posizione personalizzata».",
    "ohne schwarzen Rand nicht zu sehen – Platz wählen":
        "non visibile senza banda nera – scegli una posizione",
    "Leiste (eine Zeile oben)": "Barra (una riga in alto)",   # FSC-0089
    "Die Leiste steht oben in der Mitte. „Eigene Position“ stellt sie woanders hin.":
        "La barra sta in alto al centro. «Posizione personalizzata» la mette altrove.",
    "Nichts gelöscht: {file} ist nicht mehr da oder inzwischen eine andere Datei.": "Nessun file eliminato: {file} non c'è più o nel frattempo è un altro file.",
    # FSC-0080: the column on the right of the big editor
    "Text & Zoom": "Testo e zoom",
    "Mehr": "Altro",
    "Namen und anderes im Bild verdecken": "Copre nomi e altro nell'immagine",
    "Text, Pfeile und Formen, dazu die Kamerafahrt": "Testo, frecce e forme, più il movimento di camera",
    "Tonquellen und Musik": "Sorgenti audio e musica",
    "Alle übrigen Funktionen": "Tutte le altre funzioni",
    "Tempo und rückwärts": "Velocità e riproduzione inversa",
    "Helligkeit und Farbe": "Luminosità e colore",
    "Ausschnitt und Blenden": "Ritaglio e dissolvenze",
    "Mehr Material": "Altro materiale",
    "Eingaben einblenden": "Mostra gli input",
    "Finden": "Trova",
    "Marken und Momente": "Marcatori e momenti",
    "KI und Vorlagen": "IA e modelli",
    "Ausgabe": "Uscita",
    "Short mit Untertiteln": "Short con sottotitoli",
    "Format und Qualität": "Formato e qualità",
    "Einen Clip auf der Zeitleiste anklicken.": "Fai clic su una clip nella timeline.",
    "Zu dieser Aufnahme gibt es keine aufgezeichneten Eingaben.": "Per questa registrazione non ci sono input registrati.",
    "Diese Regler gelten für das Format „Short / TikTok (9:16)“.": "Questi comandi valgono per il formato «Short / TikTok (9:16)».",
    "Format „Short / TikTok (9:16)“ einstellen": "Imposta «Short / TikTok (9:16)»",
    "Funktion suchen": "Cerca una funzione",
    "Funktion suchen …": "Cerca funzione …",
    "Findet jede Funktion rechts, auch unter anderen Wörtern (Strg+F).": "Trova ogni funzione a destra, anche con altre parole (Ctrl+F).",
    "Oben anheften: eigener Knopf unter den vier": "Fissa in alto: un pulsante proprio sotto i quattro",
    "Oben nicht mehr anheften": "Non fissare più in alto",
    "Höchstens zwei – zuerst eine andere Nadel lösen.": "Al massimo due: prima togline un'altra.",
    "Marken": "Segni",
    "KI": "IA",
    "Short": "Short",
    "Entfernt alle Kästen dieses Clips (Strg+Z holt sie zurück).": "Rimuove tutti i riquadri di questa clip (Ctrl+Z li ripristina).",
    "Das Format bleibt „Short / TikTok (9:16)“ – ändern unter „Format und Qualität“.":
        "Il formato resta «Short / TikTok (9:16)» – si cambia in «Formato e qualità».",
    "Gilt für Clip {n}.": "Vale per la clip {n}.",
    "Gilt für den Clip unter dem Abspielkopf.": "Vale per la clip sotto l'indicatore di riproduzione.",
    "Ergebnis der Anfrage an {ki}: unter „Mehr“ → „KI und Vorlagen“.":
        "Risultato della richiesta a {ki}: in «Altro» → «IA e modelli».",
    "Vorher prüfen lassen: KI und Vorlagen …": "Prima far controllare: IA e modelli …",
    "Zensur-Kästen aus der Vorschau übernommen: {n}.": "Riquadri di censura ripresi dall'anteprima: {n}.",
    "Bild als Foto speichern": "Salva l'immagine come foto",
    "Bereich herausgeschnitten.": "Intervallo tagliato via.",
    "Das wäre der ganze Schnitt – mindestens ein Stück muss bleiben.": "Sarebbe l’intero montaggio: almeno un pezzo deve restare.",
    "Der Bereich ist zu kurz.": "L’intervallo è troppo breve.",
    "Dieses Tempo hat der Bereich schon, oder er ist zu kurz dafür.": "L’intervallo ha già questa velocità oppure è troppo breve.",
    "Einen Bereich markieren: über die Zeitleiste ziehen (geht auch mit Shift ohne diesen Knopf). Danach rausschneiden, nur ihn behalten oder sein Tempo ändern.": "Segna un intervallo: trascina sulla timeline (funziona anche con Shift, senza questo pulsante). Poi taglialo via, tieni solo quello o cambiane la velocità.",
    "Nur das behalten": "Tieni solo questo",
    "Nur der Bereich ist geblieben.": "È rimasto solo l’intervallo.",
    "Rausschneiden": "Taglia via",
    "Tempo des Bereichs geändert.": "Velocità dell’intervallo modificata.",
    "Tempo ändern": "Cambia velocità",
    "Untertitel darin, die mit weg sind: {n}.": "Sottotitoli al suo interno, eliminati anch’essi: {n}.",
    "gekürzt, wird darum genau geschnitten: Speichern dauert länger": "accorciato, quindi tagliato con precisione: il salvataggio dura di più",
    "Über die Zeitleiste ziehen, um einen Bereich zu markieren.": "Trascina sulla timeline per segnare un intervallo.",
    "Bereich|Zeitleiste": "Intervallo",
    "Nur hier zensieren": "Censura solo qui",
    "Neuen Kasten aufziehen oder „Namen“: Er gilt nur von {a} bis {b} im Clip.": "Disegna un nuovo riquadro o usa «Nomi»: vale solo da {a} a {b} nella clip.",
    "Zensiert nur von {a} bis {b} im Clip.": "Censurato solo da {a} a {b} nella clip.",
    "{n} Kästen, einer je Stelle – einzeln verschieben.": "{n} riquadri, uno per ogni punto: spostali uno a uno.",
    "Dieser Kasten ist schon da und gilt überall.": "Questo riquadro c’è già e vale ovunque.",
    "Hier einfügen": "Inserisci qui",
    "Zensurkasten": "Riquadro di censura",
    "1 Bild zurück": "1 fotogramma indietro",
    "1 Bild vor": "1 fotogramma avanti",
    "Eine Aufnahme aus der Bibliothek links auf die Zeitleiste ziehen: Sie wird angehängt.":
        "Trascina una registrazione dalla libreria a sinistra sulla timeline: viene aggiunta in coda.",
    "Montage": "Montaggio",
    "Weitere Aufnahmen (Montage)": "Altre registrazioni (montaggio)",
    "Zeichen auf der Zeitleiste": "Simboli sulla timeline",
    "Zeichen auf der Zeitleiste erklären, ein/aus.": "Spiega i simboli sulla timeline, sì/no.",
    "{n} Textstellen gefunden – übernehmen oder verwerfen unter „Zensieren“.":
        "{n} punti con testo trovati – accettali o scartali in «Censura».",
    # FSC-0096
    'Kontakt':
        'Contatti',
    'Fragen, Fehler und Ideen: auf Discord an {name} oder auf GitHub.':
        'Domande, errori e idee: su Discord a {name} oppure su GitHub.',
    'Namen kopieren':
        'Copia nome',
    'Discord-Profil öffnen':
        'Apri profilo Discord',
    'Fehler melden':
        'Segnala un errore',
    'Idee oder Feedback':
        'Idea o feedback',
    'Feedback auf GitHub':
        'Feedback su GitHub',
    'Öffnet ein Formular im Browser. Du brauchst dafür ein GitHub-Konto.':
        'Apre un modulo nel browser. Ti serve un account GitHub.',
    'Kopiert: {name}':
        'Copiato: {name}',
    'Kopiert den Discord-Namen. In Discord unter „Freunde hinzufügen“ einfügen.':
        'Copia il nome Discord. In Discord incollalo in «Aggiungi amico».',
    'Öffnet das Discord-Profil im Browser. Du musst dort bei Discord angemeldet sein.':
        "Apre il profilo Discord nel browser. Lì devi aver effettuato l'accesso a Discord.",
    'Öffnet das Formular für Fehler auf GitHub im Browser. Fog Scout sendet selbst nichts. Der Text aus „Diagnose kopieren“ (Seite Log) hilft beim Suchen.':
        'Apre nel browser il modulo GitHub per gli errori. Fog Scout non invia nulla da solo. Il testo di «Copia diagnostica» (pagina Registro) aiuta a trovare la causa.',
    'Öffnet das Formular für Ideen und Feedback auf GitHub im Browser. Fog Scout sendet selbst nichts.':
        'Apre nel browser il modulo GitHub per idee e feedback. Fog Scout non invia nulla da solo.',
    'Diese Aufnahme hat keinen Ton.':
        'Questa registrazione non ha audio.',
    'Dafür in OBS: Einstellungen → Ausgabe → Ausgabemodus „Erweitert“ → Reiter Aufnahme → Audiospur 1 bis 5 anhaken. Das Programm prüft das beim DBD-Start und meldet es auf der Seite „Aufnahmen“; es ändert nichts am OBS-Profil.':
        "Per farlo, in OBS: Impostazioni → Uscita → Modalità di uscita «Avanzata» → scheda Registrazione → spunta le tracce audio da 1 a 5. Il programma lo controlla all'avvio di DBD e lo segnala nella pagina «Registrazioni»; non cambia nulla nel profilo di OBS.",
    'Aufnehmen mit:':
        'Registra con:',
    'Fog Scout (ohne OBS)':
        'Fog Scout (senza OBS)',
    'neu':
        'novità',
    'Fog Scout nimmt selbst auf':
        'Fog Scout registra da solo',
    'Verstanden, einschalten':
        'Ho capito, attiva',
    'Aufgenommen werden das Fenster von Dead by Daylight und alles, was dein PC abspielt, auch Musik. Nur den Ton des Spiels nimmt es auf, wenn du danach unter „Ton“ „DBD“ einschaltest.':
        "Vengono registrati la finestra di Dead by Daylight e tutto ciò che il tuo PC riproduce, musica compresa. Registra solo l'audio del gioco se poi attivi «DBD» in «Suono».",
    'Stimmen: Die Discord-App bleibt draussen, solange du sie nicht einschaltest. Startet sie erst während der Aufnahme, kann kurz jemand zu hören sein. Discord im Browser, TeamSpeak und Ähnliches sind immer mit drauf. Nimm nur auf, wenn alle im Gespräch einverstanden sind, sonst kann es strafbar sein.':
        "Voci: l'app Discord resta fuori finché non la attivi. Se si avvia solo durante la registrazione, qualcuno può sentirsi per un attimo. Discord nel browser, TeamSpeak e simili sono sempre inclusi. Registra solo se tutti nella conversazione sono d'accordo, altrimenti può essere un reato.",
    'Bild: Stelle DBD auf „Fenster-Vollbild“. Im echten Vollbild geht es nicht.':
        'Immagine: imposta DBD su «Schermo intero in finestra». A schermo intero vero e proprio non funziona.',
    'Für F8 und den Vorlauf schreibt Fog Scout laufend in den Aufnahmeordner, solange DBD läuft – vorübergehend bis rund 3,3 GB. Es löscht das selbst wieder.':
        'Per F8 e il pre-roll Fog Scout scrive di continuo nella cartella delle registrazioni mentre DBD è in esecuzione – temporaneamente fino a circa 3,3 GB. Poi li elimina da solo.',
    'Die Videos bleiben in deinem Ordner. Hochgeladen wird nur, wenn du YouTube nutzt.':
        'I video restano nella tua cartella. Viene caricato qualcosa solo se usi YouTube.',
    'Für Clips hattest du nur den Spielton gewählt. Dafür gibt es hier „DBD“ unter „Ton“. Mit PC-Ton: Häkchen unter „Clips“.':
        "Per le clip avevi scelto solo l'audio del gioco. Qui c'è «DBD» in «Suono». Con l'audio del PC: spunta in «Clip».",
    'Der Ton der Discord-App, auf einer eigenen Tonspur. Alle im Gespräch müssen mit der Aufnahme einverstanden sein.':
        "L'audio dell'app Discord, su una traccia propria. Tutti i partecipanti alla conversazione devono acconsentire alla registrazione.",
    "Dein Mikrofon, auf einer eigenen Tonspur. Alle im Gespräch müssen mit der Aufnahme einverstanden sein.":
        "Il tuo microfono, su una traccia propria. Tutti i partecipanti alla conversazione devono acconsentire alla registrazione.",
    "Ausschalten wirkt sofort, einschalten ab der nächsten Aufnahme. Der PC-Ton kommt von allen Ausgabegeräten.":
        "La disattivazione vale subito, l'attivazione dalla prossima registrazione. L'audio del PC viene preso da tutti i dispositivi di uscita.",
    'Nur das DBD-Fenster, ohne Overlay.':
        'Solo la finestra di DBD, senza overlay.',
    'Der PC-Ton im Sofort-Clip und beim Hochladen einer Runde. Darin können auch Musik und Stimmen aus anderen Programmen sein.':
        "L'audio del PC nella clip istantanea e quando si carica un round. Può contenere anche musica e voci di altri programmi.",
    'Sekunden vor der Runde mitspeichern':
        'Salva anche i secondi prima del round',
    'Fog Scout nimmt das DBD-Fenster selbst auf und startet und stoppt je Runde. OBS braucht es dafür nicht.\nNur mit OBS gehen: Szenen wechseln, das Overlay im Video, die Qualität einstellen, Tonquellen einzelner anderer Programme und OBS mitstarten.':
        "Fog Scout registra da solo la finestra di DBD e avvia e ferma la registrazione a ogni round. Non gli serve OBS.\nSolo con OBS: cambiare scena, l'overlay nel video, regolare la qualità, sorgenti audio di singoli altri programmi e avviare anche OBS.",
    'Nimmt nur das DBD-Fenster auf. DBD muss auf „Fenster-Vollbild“ stehen.':
        'Registra solo la finestra di DBD. DBD deve essere su «Schermo intero in finestra».',
    'Während einer Aufnahme lässt sich das nicht umstellen.':
        'Non si può cambiare durante una registrazione.',
    'Gilt ab der nächsten Aufnahme.':
        'Vale dalla prossima registrazione.',
    'Fog Scout startet die Aufnahme am Ladebildschirm oder beim Map-Banner und stoppt sie beim erkannten Rundenende. OBS braucht es dafür nicht.':
        'Fog Scout avvia la registrazione alla schermata di caricamento o al banner della mappa e la ferma quando rileva la fine del round. Non gli serve OBS.',
    'Der Anfang einer Runde kommt mit in die Aufnahme, auch wenn sie erst beim Map-Banner beginnt. Dafür schreibt Fog Scout laufend in den Aufnahmeordner, solange DBD läuft, und löscht selbst, was nicht gebraucht wird.':
        "L'inizio di un round entra nella registrazione anche se questa parte solo al banner della mappa. Per questo Fog Scout scrive di continuo nella cartella delle registrazioni mentre DBD è in esecuzione ed elimina da solo ciò che non serve.",
    'Mit jeder Aufnahme: die gedrückten Tasten der Runde kommen als kleine Datei neben die Aufnahme – der Clip-Editor zeigt sie als Spur und kann die Karte ins Video einbrennen. Die Datei wird mit der Aufnahme verschoben und gelöscht.':
        "Con ogni registrazione: i tasti premuti durante il round finiscono in un piccolo file accanto alla registrazione – l'editor di clip li mostra come traccia e può imprimere la scheda nel video. Il file viene spostato ed eliminato con la registrazione.",
    'Läuft DBD in einem kleinen Fenster (Bild kleiner als 1920×1080 oder schmaler als 16:9), zeigt das Programm im Spiel nichts – wie der Hauptschalter. Map-Erkennung, Statistik und Aufnahmen laufen weiter. Wird das Fenster wieder gross, erscheint das Overlay von selbst. Füllt DBD den ganzen Bildschirm, bleibt es da.':
        "Se DBD gira in una finestra piccola (immagine più piccola di 1920×1080 o più stretta di 16:9), il programma non mostra nulla nel gioco – come l'interruttore generale. Rilevamento mappa, statistiche e registrazioni continuano. Quando la finestra torna grande, l'overlay ritorna da solo. Se DBD riempie tutto lo schermo, resta visibile.",
    'Ordner, in den die Runden kommen – z. B. auf der externen Platte. Gemerkt wird das Laufwerk, nicht der Buchstabe: bekommt die Platte einen anderen, findet das Programm den Ordner trotzdem.':
        "Cartella in cui finiscono i round – ad es. sull'unità esterna. Viene memorizzata l'unità, non la sua lettera: se l'unità ne riceve un'altra, il programma trova comunque la cartella.",
    'Das Map-Banner kommt erst einige Sekunden nach dem Spawn. Mit diesem Häkchen startet die Aufnahme schon, wenn nach der Lobby der Ladebildschirm kommt – ohne Lobby, mit Spawn. Das Banner benennt die Aufnahme danach. Kommt nach dem Laden 3 Minuten lang kein Banner, endet die Aufnahme und heisst „Unbekannte Map“. Führt das Laden zurück in die Lobby, endet sie als „Match nicht gestartet“.':
        'Il banner della mappa arriva qualche secondo dopo lo spawn. Con questa casella la registrazione parte appena compare la schermata di caricamento dopo la lobby – niente lobby, con lo spawn. Il banner dà poi il nome alla registrazione. Senza banner per 3 minuti dopo il caricamento la registrazione termina e si chiama «Mappa sconosciuta». Se il caricamento riporta alla lobby, termina come «Partita non iniziata».',
    'Fog Scout zeigt nur, welche dieser Tasten gerade gedrückt sind: W, A, S, D, Q, E, R, Leertaste, Shift, Strg, die Maustasten und ein Gamepad (Knöpfe, Trigger, Sticks). Gelesen wird nur während einer Runde und nur, solange DBD das aktive Fenster ist – Tippen in anderen Programmen sieht Fog Scout nie. Nichts davon wird geloggt oder gesendet, und nichts geht an das Spiel; mit „Eingaben mit der Aufnahme speichern“ liegen die Tasten einer Runde als Datei neben ihrer Aufnahme (für den Clip-Editor). Eine offizielle Freigabe von Behaviour gibt es für solche Anzeigen nicht; sie geben keinen Spielvorteil.':
        "Fog Scout mostra solo quali di questi tasti sono premuti in questo momento: W, A, S, D, Q, E, R, Spazio, Shift, Ctrl, i pulsanti del mouse e un gamepad (pulsanti, grilletti, levette). Vengono letti solo durante un round e solo mentre DBD è la finestra attiva – Fog Scout non vede mai ciò che scrivi in altri programmi. Nulla viene registrato nel log o inviato, e nulla va al gioco; con «Salva gli input con la registrazione» i tasti di un round vengono conservati come file accanto alla sua registrazione (per l'editor di clip). Behaviour non ha approvato ufficialmente queste visualizzazioni; non danno alcun vantaggio nel gioco.",
    'Hinter dem hörbaren Ton liegt in Aufnahmen und Sofort-Clips jede Quelle noch einmal auf einer eigenen Spur, auch eine abgewählte. An: Hochgeladen wird höchstens eine Tonspur. Bei Clips ist das der Ton, den du beim Abspielen hörst (keiner, wenn du jede Quelle abgeschaltet hast), bei Runden eine Mischung der Quellen, die für Sofort-Clips angehakt sind. Discord und Mikrofon bleiben also darin, wenn du sie dafür gewählt hast. Ist nicht sicher, welche Quelle wo liegt, etwa bei Runden und Clips aus Versionen vor 1.61 oder kurz nach einer Änderung am Ton in OBS, wird nicht hochgeladen und das gesagt. Fog Scout richtet sich nach den Spuren, die bei der Aufnahme gemeldet wurden, den Ton selbst prüft es nicht. Deine Datei bleibt unverändert, eine Kopie dafür wird nach dem Upload gelöscht. Aus: Die Datei geht mit allen Tonspuren hoch.':
        "Dietro l'audio udibile, registrazioni e clip istantanee contengono ogni fonte ancora una volta su una propria traccia, anche quelle escluse. Attivo: viene caricata al massimo una traccia audio. Per le clip è l'audio che senti riproducendole (nessuno se hai disattivato ogni fonte), per i round un mix delle fonti selezionate per le clip istantanee. Discord e microfono sono quindi inclusi se li hai scelti per questo. Se non è certo quale fonte si trovi su quale traccia, ad esempio in round e clip di versioni precedenti alla 1.61 o poco dopo una modifica dell'audio in OBS, non viene caricato nulla e Fog Scout lo dice. Fog Scout si basa sulle tracce indicate durante la registrazione, non controlla l'audio stesso. Il tuo file resta invariato, una copia creata per questo viene eliminata dopo il caricamento. Disattivo: il file viene caricato con tutte le tracce audio.",
    'Mit OBS oder ohne nimmt Fog Scout jede Runde auf, benennt die Datei nach Map und Killer, setzt mit F8 Marken und räumt alte Aufnahmen nach Grösse auf.':
        'Con OBS o senza, Fog Scout registra ogni round, dà al file il nome di mappa e killer, mette segni con F8 e riordina le registrazioni vecchie in base allo spazio.',
    'In deinen Aufnahmen können auch andere zu hören sein – über Discord, das Mikrofon oder den PC-Ton. Sag ihnen bitte vorher Bescheid und nimm nur auf, wenn alle im Gespräch einverstanden sind; vielerorts ist das Pflicht. Das gilt auch für Sofort-Clips (F8) und Uploads zu YouTube.':
        "Nelle tue registrazioni si possono sentire anche altre persone – tramite Discord, il microfono o l'audio del PC. Avvisale prima e registra solo se tutti nella conversazione sono d'accordo; in molti Paesi è obbligatorio. Vale anche per le clip istantanee (F8) e i caricamenti su YouTube.",
    'Discord wieder entfernen: Discord liegt auf einer eigenen Tonspur. Schalte es im Clip-Editor aus und speichere neu – die neue Datei ist dann ohne Discord. Die Aufnahme und der Sofort-Clip selbst behalten den Ton. Was davon zu YouTube geht, steht unter Einstellungen → Verbindungen → YouTube.':
        "Togliere di nuovo Discord: ha una propria traccia audio. Disattivalo nell'editor di clip e salva di nuovo – il nuovo file è senza Discord. La registrazione e la clip istantanea stesse mantengono l'audio. Che cosa va su YouTube si imposta in Impostazioni → Connessioni → YouTube.",
    'Im PC-Ton und im Hintergrund können Musik und Stimmen aus anderen Programmen sein. An Musik können andere Rechte haben.':
        "L'audio del PC e il sottofondo possono contenere musica e voci di altri programmi. Altri possono avere diritti sulla musica.",
    'Der Ton deines Mikrofons im Sofort-Clip. Alle im Gespräch müssen mit der Aufnahme einverstanden sein.':
        "L'audio del tuo microfono nella clip istantanea. Tutti i partecipanti alla conversazione devono acconsentire alla registrazione.",
    'F8 legt die letzten Sekunden als MP4 in den Ordner „Clips“ – Bild ohne Neukodierung, in Sekunden. Spur 1 ist die unten gewählte Tonmischung (spielt überall), dahinter liegen die gewählten Quellen einzeln für den Clip-Editor. Dafür schreibt Fog Scout laufend in den Aufnahmeordner, solange DBD läuft, und löscht selbst, was nicht gebraucht wird. Die Marke in der Rundenaufnahme setzt F8 weiterhin.':
        "F8 mette gli ultimi secondi come MP4 nella cartella «Clips» – l'immagine non viene ricodificata, bastano pochi secondi. La traccia 1 è il mix audio scelto qui sotto (si sente ovunque), dietro ci sono le fonti scelte una per una per l'editor di clip. Per questo Fog Scout scrive di continuo nella cartella delle registrazioni mentre DBD è in esecuzione ed elimina da solo ciò che non serve. F8 continua a mettere il segno nella registrazione del round.",
    'PC-Ton':
        'Audio del PC',
    'Alles andere, was dein PC abspielt, auf einer eigenen Tonspur, ohne DBD und die Discord-App. Auch Musik, Browser und andere Sprachprogramme.':
        "Tutto il resto che il PC riproduce, su una traccia audio separata, senza DBD e l'app Discord. Anche musica, browser e altri programmi vocali.",
    'Der Hintergrund fehlt in der Aufnahme: Windows gibt ihn nicht her, oder zwei Discord-Programme sind offen.':
        'Nella registrazione manca il sottofondo: Windows non lo fornisce, oppure sono aperti due programmi Discord.',
    'Der Ton von DBD fehlt in der Aufnahme: Windows gibt ihn nicht her. Etwas anderes nimmt Fog Scout dafür nicht auf.':
        "Nella registrazione manca l'audio di DBD: Windows non lo fornisce. Fog Scout non registra altro al suo posto.",
    'Nur der Ton von Dead by Daylight.':
        "Solo l'audio di Dead by Daylight.",
    'Nur der Ton von Dead by Daylight, ohne Musik, Browser und andere Programme. Ersetzt „PC-Ton“.':
        "Solo l'audio di Dead by Daylight, senza musica, browser e altri programmi. Sostituisce «Audio del PC».",
    'Nur der Ton von DBD':
        "Solo l'audio di DBD",
    'Windows nimmt dann nur den Ton von Dead by Daylight auf. Musik, Browser und andere Programme fehlen, „PC-Ton“ geht dafür aus.':
        "Windows registra allora solo l'audio di Dead by Daylight. Musica, browser e altri programmi mancano e «Audio del PC» viene disattivato.",
    'Dafür nennt Fog Scout Windows die Prozessnummer hinter dem DBD-Fenster. Es benutzt sie nur für den Ton, nur während es aufnimmt oder die letzten Sekunden mitlaufen, und speichert sie nirgends. Das Spiel wird dabei weder geöffnet noch ausgelesen oder verändert.':
        "Per farlo Fog Scout indica a Windows il numero del processo dietro la finestra di DBD. Lo usa solo per l'audio, solo mentre registra o conserva gli ultimi secondi, e non lo salva da nessuna parte. Il gioco non viene aperto, letto né modificato.",
    'Der Hersteller von Dead by Daylight hat das weder geprüft noch ausdrücklich erlaubt.':
        'Il produttore di Dead by Daylight non lo ha né verificato né espressamente permesso.',
    'Gerade läuft eine Aufnahme: In ihr fehlt ab jetzt der Ton des Spiels. Besser nach der Runde umstellen.':
        "È in corso una registrazione: da ora vi manca l'audio del gioco. Meglio cambiare dopo il round.",
    'Alles, was dein PC abspielt, ohne die Discord-App. Auch Musik, Browser und andere Sprachprogramme.':
        'Tutto ciò che il PC riproduce, senza l’app di Discord. Anche musica, browser e altri programmi vocali.',
    'Discord-Sprachchat. Aus = der Clip hat keinen Discord-Ton.':
        'Chat vocale di Discord. Disattivato = la clip non ha l’audio di Discord.',
    'Dein Mikrofon. Aus = der Clip hat keinen Ton vom Mikrofon.':
        'Il tuo microfono. Disattivato = la clip non ha l’audio del microfono.',
    'Still in dieser Aufnahme: {names}.':
        'Muto in questa registrazione: {names}.',
    'Welche Tonspur was enthält, ist hier nicht bekannt. Zu hören ist die erste.':
        'Qui non si sa che cosa contiene ogni traccia audio. Si sente la prima.',
    'keine der gewählten Tonquellen gibt es in dieser Aufnahme einzeln, zum Beispiel weil sie den PC-Ton statt „DBD“ hat. Ohne das Häkchen „Nur den hörbaren Ton hochladen“ geht sie mit allen Tonspuren hoch':
        "nessuna delle fonti audio scelte è separata in questa registrazione, per esempio perché contiene l'audio del PC invece di «DBD». Senza la spunta su «Carica solo l'audio udibile» viene caricata con tutte le tracce audio",
    'Der Sofort-Clip ist stumm: Keine der dafür gewählten Tonquellen gibt es in dieser Aufnahme einzeln.':
        'La clip istantanea è muta: nessuna delle fonti audio scelte è separata in questa registrazione.',
    'Diese Aufnahme lässt sich nicht pausieren.':
        'Questa registrazione non può essere messa in pausa.',
    'mit dieser Aufnahme gibt es keine Sofort-Clips':
        'con questa registrazione non ci sono clip istantanee',
    'Discord hat hier keine eigene Tonspur: Es geht nur an oder aus.':
        'Discord qui non ha una traccia audio propria: si può solo attivare o disattivare.',
    'Das Spiel hat hier keine eigene Tonspur: Solange es an ist, gilt seine Lautstärke für den ganzen Ton.':
        "Il gioco qui non ha una traccia audio propria: finché è attivo, il suo volume vale per tutto l'audio.",
    'Der Ton lässt sich hier nicht abspielen. Das Bild läuft weiter, der Export ist davon nicht betroffen.':
        "L'audio non può essere riprodotto qui. L'immagine continua, l'esportazione non ne risente.",
    'Die Grafikkarte hat abgebrochen – kodiere {file} mit dem Prozessor …':
        'La scheda grafica ha interrotto – codifica di {file} con il processore …',
    'Kodiere {file} mit dem Prozessor … {n} %':
        'Codifica di {file} con il processore … {n} %',
    'Export mit der Grafikkarte abgebrochen: {why}':
        'Esportazione con la scheda grafica interrotta: {why}',
    'Der Prozessor hat übernommen.':
        'È subentrato il processore.',
    'Aufnahme ist schwarz ({n}. Runde in Folge): {file}. Stelle in DBD unter Grafik „Fenster-Vollbild“ ein.':
        'La registrazione è nera ({n}ª partita di fila): {file}. In DBD scegli «Schermo intero in finestra» in Grafica.',
    'Aufnahme liegt ausserhalb des Aufnahmeordners: {path}':
        'La registrazione è fuori dalla cartella delle registrazioni: {path}',
    'Aufnahme nicht möglich':
        'Registrazione non possibile',
    'Aufnahme nicht möglich: {why}':
        'Registrazione non possibile: {why}',
    'Das Aufnahme-Laufwerk ist fast voll.':
        "L'unità di registrazione è quasi piena.",
    'Das DBD-Fenster ist breiter als 4096 Punkte, so breit nimmt die Grafikkarte nicht auf. Stelle in DBD eine kleinere Auflösung ein.':
        'La finestra di DBD è più larga di 4096 pixel: la scheda grafica non registra immagini così larghe. Imposta in DBD una risoluzione più bassa.',
    'Das Mikrofon fehlt in der Aufnahme: Windows findet keines oder gibt es nicht frei.':
        "Il microfono manca nella registrazione: Windows non ne trova nessuno o non ne consente l'uso.",
    'Der Aufnahmeordner ist nicht erreichbar.':
        'La cartella delle registrazioni non è raggiungibile.',
    'Der Ton des PCs fehlt in der Aufnahme: Windows gibt ihn nicht her.':
        "L'audio del PC manca nella registrazione: Windows non lo fornisce.",
    'Die Aufnahme hat nicht reagiert.':
        'La registrazione non ha risposto.',
    'Die Aufnahme ist abgebrochen. Mehr dazu steht im Log.':
        'La registrazione si è interrotta. Maggiori dettagli nel log.',
    'Die Aufnahme liess sich nicht zusammenfügen. Ihre Teile bleiben im Aufnahmeordner.':
        'Non è stato possibile unire la registrazione in un unico file. Le sue parti restano nella cartella delle registrazioni.',
    'Die letzten Sekunden liessen sich nicht speichern.':
        'Non è stato possibile salvare gli ultimi secondi.',
    'Discord fehlt in der Aufnahme: Es ist nicht offen. Sobald es läuft, wird es aufgenommen.':
        'Discord manca nella registrazione: non è aperto. Verrà registrato appena sarà in esecuzione.',
    'Fog Scout versucht es später noch einmal.':
        'Fog Scout riproverà più tardi.',
    'Windows fehlt ein Teil, den die Aufnahme braucht (Media Foundation).':
        'A Windows manca un componente necessario per registrare (Media Foundation).',
    'Zwei Discord-Programme sind offen. Solange fehlt in der Aufnahme der Ton des PCs. Schliesse eines davon.':
        "Sono aperti due programmi Discord. Finché non ne chiudi uno, nella registrazione manca l'audio del PC.",
    'Aufnahme sieht beschädigt aus ({why}): {file}':
        'La registrazione sembra danneggiata ({why}): {file}',
    'Aufnahme zeigt nur ein stehendes Bild ({n}. Runde in Folge): {file}. Stelle in DBD unter Grafik „Fenster-Vollbild“ ein oder starte DBD neu.':
        'La registrazione mostra solo un\'immagine ferma ({n}ª partita di fila): {file}. In DBD scegli «Schermo intero in finestra» in Grafica o riavvia DBD.',
    'Aufnahmen mit Fog Scout':
        'Registrazioni con Fog Scout',
    'Die Aufnahme läuft nicht mehr – von dieser Runde fehlt der Rest oder alles.':
        'La registrazione si è fermata – manca il resto di questa partita o tutta.',
    'Die Aufnahme war schon zu Ende':
        'La registrazione era già finita',
    'Die Grafikkarte kann dieses Bild nicht aufnehmen.':
        'La scheda grafica non può registrare questa immagine.',
    'Die letzten Sekunden laufen nicht mit: bis zum nächsten DBD-Start keine Sofort-Clips (F8) und kein Vorlauf.':
        'Gli ultimi secondi non vengono conservati: niente clip istantanee (F8) né pre-roll fino al prossimo avvio di DBD.',
    'Die letzten {n} s':
        'Gli ultimi {n} s',
    'Fog Scout läuft als Administrator, so nimmt es nicht auf. Bitte normal starten.':
        'Fog Scout è in esecuzione come amministratore e così non registra. Avvialo normalmente.',
    'Fog Scout nimmt jede Runde auf: Start beim Map-Banner, Stopp beim Rundenende. Aus: keine neue Aufnahme und keine F8-Clips – eine laufende Aufnahme endet normal mit der Runde. Alles Weitere unter Einstellungen → Aufnahmen.':
        'Fog Scout registra ogni round: avvio al banner della mappa, stop alla fine del round. Off: nessuna nuova registrazione e nessuna clip F8 – una registrazione in corso termina col round come al solito. Tutto il resto in Impostazioni → Registrazioni.',
    'Fog Scout nimmt jede Runde von selbst auf und benennt sie nach Map und Rolle. F8 speichert einen Clip, der Editor schneidet ihn.':
        'Fog Scout registra da solo ogni round e lo nomina con mappa e ruolo. F8 salva una clip, l\'editor la taglia.',
    'Kein Bild von DBD. Stelle in DBD unter Grafik „Fenster-Vollbild“ ein.':
        'Nessuna immagine di DBD. In DBD scegli «Schermo intero in finestra» in Grafica.',
    'Neustart gerade nicht möglich: eine Runde oder eine Aufnahme läuft oder ein Clip wird gespeichert. Danach noch einmal versuchen.':
        'Riavvio non possibile ora: è in corso una partita o una registrazione oppure si sta salvando una clip. Riprova dopo.',
    'Noch keine Aufnahmen – aufgenommen wird ab dem nächsten Map-Banner. Runden erscheinen hier, Clips (F8 oder aus dem Editor) im Reiter „Clips“.':
        'Ancora nessuna registrazione – si registra dal prossimo banner della mappa. I round compaiono qui, le clip (F8 o dall\'editor) nella scheda «Clip».',
    'Update gesperrt: eine Aufnahme läuft – der Neustart würde sie beenden. Aufnahme stoppen, dann noch einmal auf „Aktualisieren und neu starten“ klicken.':
        'Aggiornamento bloccato: è in corso una registrazione – il riavvio la interromperebbe. Ferma la registrazione, poi fai di nuovo clic su «Aggiorna e riavvia».',
    'Während einer Aufnahme wird nichts nachgetragen – sie wird gerade in den Aufnahmeordner geschrieben.':
        'Durante una registrazione non si aggiunge nulla – viene scritta in questo momento nella cartella delle registrazioni.',
    'die Aufnahme endete vor dem Rundenende':
        'la registrazione è finita prima della partita',
    'die Aufnahme ist nicht angelaufen':
        'la registrazione non è partita',
    'die Aufnahme liess sich nicht vorbereiten':
        'non è stato possibile preparare la registrazione',
    'die letzten Sekunden laufen gerade nicht mit':
        'gli ultimi secondi al momento non vengono conservati',
    'die letzten Sekunden liessen sich nicht speichern':
        'non è stato possibile salvare gli ultimi secondi',
    'die letzten {n} s für F8 laufen mit':
        'gli ultimi {n} s restano pronti per F8',
    'nicht benutzt':
        'non usato',
    'nicht bereit':
        'non pronto',
    'Keine Aufnahmen – Runden und Clips erscheinen hier, „Importieren“ holt eine andere Videodatei.':
        'Nessuna registrazione – qui compaiono round e clip, «Importa» aggiunge un altro file video.',
    # ---- FSC-0112: the picture source in OBS
    'Bildquelle neu eingepasst: {name} ({old} → {new})': 'Sorgente video riadattata: {name} ({old} → {new})',
    'Das Bild füllt die Aufnahme nicht ganz. In OBS die Quelle „{name}“ anklicken, dann „Bearbeiten → Transformieren → An Bildschirm anpassen“ (Strg+F).':
        "L'immagine non riempie tutta la registrazione. In OBS clicca la sorgente «{name}», poi «Modifica → Trasforma → Adatta allo schermo» (Ctrl+F).",
    # ---- FSC-0110: the pages of the big editor
    'Ab hier':
        'Da qui',
    'Bis hier':
        'Fino a qui',
    'Die Farbe als Zahl, z. B. #ff8800 – Eingabetaste übernimmt sie.':
        'Il colore come numero, ad es. #ff8800 – Invio lo applica.',
    'Diesen Kasten entfernen (Strg+Z holt ihn zurück).':
        'Rimuovi questo riquadro (Ctrl+Z lo ripristina).',
    'Dieser Ton-Clip':
        'Questo clip audio',
    'Eigene Musik (Spur A2)':
        'Musica propria (traccia A2)',
    'Farbton':
        'Tonalità',
    'Freie Farbe':
        'Colore libero',
    'Freie Farbe – ein Klick öffnet die Auswahl darunter, die letzte wird gemerkt.':
        "Colore libero – un clic apre la scelta qui sotto, l'ultimo viene ricordato.",
    'Ganze Aufnahme':
        'Tutta la registrazione',
    'Gefundener Text':
        'Testo trovato',
    'Gespeichert':
        'Salvato',
    'Hinzufügen':
        'Aggiungi',
    'Kasten {n}':
        'Riquadro {n}',
    'Kästen in diesem Clip':
        'Riquadri in questa clip',
    'OBS hat dort nichts aufgenommen. In OBS prüfen: Quelle in der Szene der Aufnahme, nicht stumm, Spur angehakt.':
        'OBS non ha registrato nulla lì. Controlla in OBS: sorgente nella scena della registrazione, non silenziata, traccia spuntata.',
    'Retusche':
        'Ritocco',
    'Speichern = das Projekt zum Weiterbearbeiten (Strg+S): Schnitt, Ausschnitt, Zeichnungen, Zensur und Export-Einstellungen dieser Aufnahme.':
        'Salva = il progetto per continuare a lavorarci (Ctrl+S): montaggio, ritaglio, disegni, censura e impostazioni di esportazione di questa registrazione.',
    'Exportieren = das fertige Video.':
        'Esporta = il video finito.',
    'Sättigung und Helligkeit':
        'Saturazione e luminosità',
    'Zensur ist aus: Die Kästen sind im fertigen Clip nicht drin.':
        'La censura è disattivata: i riquadri non ci sono nella clip finita.',
    'Zuschauen':
        'Spettatore',
    'in OBS aus':
        'disattivata in OBS',
    'keine Quelle':
        'nessuna sorgente',
    'nichts aufgenommen':
        'nulla registrato',
    "Noch nichts geändert – das Projekt entsteht mit der ersten Änderung.":
        "Ancora nessuna modifica – il progetto nasce con la prima modifica.",
    "Auf YouTube hochladen: zuerst in den Einstellungen unter Verbindungen mit YouTube verbinden.": "Carica su YouTube: prima collega YouTube nelle impostazioni, in Connessioni.",
    "Clip teilen": "Condividi clip",
    "Das Video ist auf YouTube, sein Link kommt gleich.": "Il video è su YouTube, il link arriva subito.",
    "Editor": "Editor",
    "Lautstärke: {n} %": "Volume: {n} %",
    "Mehr: Aufnahmen nachtragen …": "Altro: aggiungi registrazioni mancanti …",
    "Nur Spielbild": "Solo gioco",
    "Nur Spielbild: ohne die schwarzen Ränder der Aufnahme. Gilt nur für die Anzeige.": "Solo gioco: senza i bordi neri della registrazione. Vale solo per la visualizzazione.",
    "Qualität und OBS-Werte": "Qualità e valori di OBS",
    "Schon auf YouTube. Link und erneutes Hochladen stehen unter „…“.": "Già su YouTube. Il link e il nuovo caricamento sono sotto «…».",
    "Ton aus / an": "Audio off / on",
    "Wartet schon auf das Hochladen zu YouTube.": "È già in attesa di essere caricato su YouTube.",
    "{n} Aufnahmen markiert": "{n} registrazioni selezionate",
    "{n} Clips markiert": "{n} clip selezionate",
    "Alle zurücksetzen": "Azzera tutti",
    "Anzeige im Spiel": "Visualizzazione nel gioco",
    "Automatik und Farben": "Automatismi e colori",
    "Bei einem Down stoppen": "Ferma a un atterramento",
    "Chase starten": "Avvia chase",
    "Chase stoppen": "Ferma chase",
    "Die längere Chase bekommt den Punkt.": "La chase più lunga prende il punto.",
    "Dort lässt es sich auch mit der Maus verschieben.": "Lì si può anche spostare con il mouse.",
    "Dunkle Fläche": "Area scura",
    "Ein zweiter Druck startet neu. Zeiten der höchsten Stufe laut Dead by Daylight Wiki.": "Una seconda pressione riavvia. Tempi del livello più alto secondo la Dead by Daylight Wiki.",
    "Hook-Stufen zeigen": "Mostra le fasi di gancio",
    "Im Overlay …": "Nell'overlay …",
    "Im Spiel": "Nel gioco",
    "Noch keine Runde – sie steht hier, sobald beide Seiten dran waren.": "Ancora nessun round – appare qui quando entrambi hanno giocato.",
    "Punkt geholt": "Punto preso",
    "Punkt: {name}": "Punto: {name}",
    "Runde {n}": "Round {n}",
    "Seite wechseln": "Cambia lato",
    "Taste für „{action}“": "Tasto per «{action}»",
    "Ton am Ende": "Suono alla fine",
    "Unentschieden": "Pareggio",
    "Unhook automatisch starten": "Avvia lo sgancio in automatico",
    "höchstens 10 s darunter": "al massimo 10 s sotto",
    "ist als Nächstes dran": "tocca dopo",
    "länger als der Gegner": "più lungo dell'avversario",
    "s": "s",
    "weiter darunter": "ancora più sotto",
    # FSC-0095: the guide for the match data
    "Ab jetzt reicht es, nach dem Spielen die Stats-Seite zu öffnen. Unter Einstellungen → Match-Daten kann Fog Scout das übernehmen.":
        "D'ora in poi basta aprire la pagina statistiche dopo aver giocato. In Impostazioni → Dati partita puoi lasciarlo fare a Fog Scout.",
    "Adresse kopieren":
        "Copia indirizzo",
    "Adresse kopiert.":
        "Indirizzo copiato.",
    "Anderer":
        "Altro",
    "Anleitung öffnen":
        "Apri la guida",
    "Auf Tampermonkey klicken und „Berechtigungen“ öffnen.":
        "Fai clic su Tampermonkey e apri «Permessi».",
    "Auf der Seite deinen Browser wählen und die Erweiterung hinzufügen.":
        "Nella pagina scegli il tuo browser e aggiungi l'estensione.",
    "Auf der Stats-Seite anmelden":
        "Accedi alla pagina statistiche",
    "Bei Tampermonkey auf „Details“ klicken.":
        "Accanto a Tampermonkey fai clic su «Dettagli».",
    "Bist du auf der Stats-Seite angemeldet, und zeigt sie Matches?":
        "Hai effettuato l'accesso alla pagina statistiche e vedi le partite?",
    "Das Einrichten dauert ein paar Minuten und ist nur einmal nötig.":
        "La configurazione richiede qualche minuto e si fa una volta sola.",
    "Das Skript liess sich nicht kopieren. Mehr dazu steht im Log.":
        "Impossibile copiare lo script. I dettagli sono nel log.",
    "Das Skript liest nur mit, was die Stats-Seite selbst lädt. Es fragt nichts zusätzlich ab und speichert keine Namen anderer Spieler.":
        "Lo script legge solo ciò che la pagina statistiche carica da sé. Non richiede altro e non salva i nomi di altri giocatori.",
    "Dein Login bleibt im Browser, Fog Scout sieht ihn nie.":
        "Il tuo accesso resta nel browser, Fog Scout non lo vede mai.",
    "Dein Skript ist veraltet. Klick auf „Skript installieren“ und bestätige es in Tampermonkey.":
        "Il tuo script non è aggiornato. Fai clic su «Installa script» e conferma in Tampermonkey.",
    "Den Schalter für Nutzerskripte einschalten („Allow User Scripts“) oder den Entwicklermodus („Developer mode“).":
        "Attiva «Allow User Scripts» (script utente) oppure la modalità sviluppatore («Developer mode»).",
    "Der Ordner, in den dein Browser Downloads speichert. Fog Scout liest dort nur seine eigenen Match-Dateien und löscht sie danach.":
        "La cartella in cui il browser salva i download. Fog Scout vi legge solo i propri file partite e poi li elimina.",
    "Die Adresse kopieren und oben im Browser einfügen: {address}":
        "Copia l'indirizzo e incollalo in alto nel browser: {address}",
    "Die Anleitung zeigt die Schritte für diesen Browser.":
        "La guida mostra i passi per questo browser.",
    "Die Datei liess sich nicht löschen. Du kannst sie selbst entfernen.":
        "Impossibile eliminare il file. Puoi rimuoverlo tu.",
    "Die Seite der Erweiterungen öffnen und Tampermonkey suchen.":
        "Apri la pagina delle estensioni e cerca Tampermonkey.",
    "Die Seite liess sich nicht öffnen. Kopiere die Adresse in deinen Browser.":
        "Impossibile aprire la pagina. Copia l'indirizzo nel tuo browser.",
    "Die Verbindung klappt. Auf der Stats-Seite stehen aber noch keine Matches.":
        "Il collegamento funziona. Ma sulla pagina statistiche non ci sono ancora partite.",
    "Diesen Ordner gibt es gerade nicht: {folder}":
        "Questa cartella al momento non c'è: {folder}",
    "Dieser Ordner lässt sich nicht lesen: {folder}":
        "Impossibile leggere questa cartella: {folder}",
    "Lass Fog Scout neben dem Browser offen. Schliesst du die Anleitung, geht es später beim selben Schritt weiter.":
        "Lascia Fog Scout aperto accanto al browser. Se chiudi la guida, riprendi più tardi dallo stesso passo.",
    "Schliesst die Anleitung. Sie merkt sich, wo du bist.":
        "Chiude la guida. Ricorda a che punto sei.",
    "Ereignisse":
        "Eventi",
    "Notiz":
        "Nota",
    "Datum":
        "Data",
    "Punkte":
        "Punti",
    "Angaben zur Runde":
        "Informazioni sul round",
    "Ein Klick springt kurz davor ins Video.":
        "Un clic porta nel video poco prima.",
    "Einen Schritt zurück.":
        "Un passo indietro.",
    "Es kommt nichts an?":
        "Non arriva nulla?",
    "Es sind schon {n} Matches gespeichert. Die Schritte kannst du trotzdem durchgehen.":
        "Sono già salvate {n} partite. Puoi comunque seguire i passi.",
    "Genaue Kills, Escapes und Bloodpoints":
        "Uccisioni, fughe e bloodpoint esatti",
    "Geschafft":
        "Fatto",
    "Gibt es diesen Schalter nicht: auf der Seite der Erweiterungen den „Entwicklermodus“ einschalten, auf Englisch „Developer mode“.":
        "Se questo interruttore non c'è: nella pagina delle estensioni attiva la modalità sviluppatore, in inglese «Developer mode».",
    "Hilfe von Tampermonkey":
        "Guida di Tampermonkey",
    "In welchen Ordner speichert dein Browser?":
        "In quale cartella salva il tuo browser?",
    "Ist das Skript in Tampermonkey vorhanden, eingeschaltet und ganz eingefügt?":
        "Lo script è presente in Tampermonkey, attivo e incollato per intero?",
    "Ist der Schalter aus Schritt 3 an? Danach die Stats-Seite neu laden.":
        "L'interruttore del passo 3 è attivo? Poi ricarica la pagina statistiche.",
    "Je nach Version des Browsers heissen die Schalter etwas anders.":
        "I nomi degli interruttori cambiano un po' secondo la versione del browser.",
    "Kopiert das Skript in die Zwischenablage.":
        "Copia lo script negli appunti.",
    "Kopiert die Adresse in die Zwischenablage.":
        "Copia l'indirizzo negli appunti.",
    "Kopiert. In Tampermonkey „Neues Skript erstellen“ wählen, alles ersetzen (Strg+A, Strg+V) und mit Strg+S speichern.":
        "Copiato. In Tampermonkey scegli «Crea un nuovo script», sostituisci tutto (Ctrl+A, Ctrl+V) e salva con Ctrl+S.",
    "Match-Daten einrichten":
        "Configura i dati partita",
    "Nichts davon zu finden? Die Hilfe von Tampermonkey zeigt den Weg.":
        "Non trovi nessuno dei due? La guida di Tampermonkey spiega come fare.",
    "Nimm das Konto, mit dem du spielst.":
        "Usa l'account con cui giochi.",
    "Nimm den, mit dem du dich auf der Stats-Seite anmeldest. Die nächsten Schritte passen dann dazu.":
        "Scegli quello con cui accedi alla pagina statistiche. I passi successivi saranno quelli giusti.",
    "Nutzerskripte erlauben. Fragt Firefox schon beim Hinzufügen danach: zustimmen.":
        "Consenti gli script utente. Se Firefox lo chiede già all'aggiunta: accetta.",
    "Ohne diesen Schalter passiert nichts.":
        "Senza questo interruttore non succede nulla.",
    "Ordner wählen …":
        "Scegli cartella …",
    "Schalter im Browser umlegen":
        "Attiva l'interruttore nel browser",
    "Schalter zeigen":
        "Mostra l'interruttore",
    "Schaut wieder in den Download-Ordner von Windows.":
        "Guarda di nuovo nella cartella Download di Windows.",
    "Schon früher einmal eingerichtet? Dann speichert das Skript nur neue Matches. „Alle Matches neu speichern“ holt alle noch einmal.":
        "L'avevi già configurato? Allora lo script salva solo le partite nuove. «Salva di nuovo tutte le partite» le riprende tutte.",
    "Seite konnte nicht geöffnet werden: {error}":
        "Impossibile aprire la pagina: {error}",
    "Serien zählt Fog Scout auch ohne diese Daten. Die genauen Zahlen stehen auf der Stats-Seite von Dead by Daylight. Dein Browser speichert sie in eine Datei, und Fog Scout liest sie.":
        "Fog Scout conta le serie anche senza questi dati. I numeri esatti sono nella pagina statistiche di Dead by Daylight. Il browser li salva in un file e Fog Scout lo legge.",
    "Skript installieren":
        "Installa script",
    "Sobald die Datei da ist, geht es hier von selbst weiter. Fog Scout schaut alle paar Sekunden nach.":
        "Appena arriva il file, qui si prosegue da soli. Fog Scout controlla ogni pochi secondi.",
    "Speichert dein Browser woanders? Fog Scout schaut in diesen Ordner: {folder}":
        "Il browser salva altrove? Fog Scout guarda in questa cartella: {folder}",
    "Tampermonkey hinzufügen":
        "Aggiungi Tampermonkey",
    "Tampermonkey ist eine Erweiterung für den Browser. Sie führt das kleine Skript aus, das deine Matches speichert.":
        "Tampermonkey è un'estensione per il browser. Esegue il piccolo script che salva le tue partite.",
    "Tampermonkey öffnen":
        "Apri Tampermonkey",
    "Warten auf deine Matches":
        "In attesa delle tue partite",
    "Warten, bis deine Matches zu sehen sind. Das Skript speichert sie dann von selbst.":
        "Attendi che compaiano le tue partite. Lo script le salva poi da solo.",
    "Weiter nach dem Spiel: Solange Dead by Daylight läuft, öffnet Fog Scout keine Seite.":
        "Continua dopo il gioco: finché Dead by Daylight è in esecuzione, Fog Scout non apre pagine.",
    "Welchen Browser benutzt du?":
        "Quale browser usi?",
    "Wieder der Download-Ordner":
        "Di nuovo la cartella Download",
    "Zum nächsten Schritt.":
        "Al passo successivo.",
    "Wähle zuerst einen Browser. Danach steht hier, wie es weitergeht.":
        "Scegli prima un browser. Poi qui vedi come continuare.",
    "Öffnet die Anleitung: Schritt für Schritt zu Kills, Entkommen und Bloodpoints in der Statistik.":
        "Apre la guida: passo dopo passo fino a uccisioni, fughe e Punti Sangue nelle statistiche.",
    "Zurück zu Schritt 3.":
        "Torna al passo 3.",
    "{name} ist da, lässt sich aber noch nicht lesen.":
        "{name} è arrivato, ma non si può ancora leggere.",
    "{n} Matches gelesen, davon {new} neu.":
        "Partite lette: {n}, di cui nuove: {new}.",
    "{n} Matches gelesen. Alle waren schon bekannt.":
        "Partite lette: {n}. Erano già tutte note.",
    "Öffnet die Hilfe auf tampermonkey.net in deinem Browser.":
        "Apre la guida su tampermonkey.net nel tuo browser.",
    "Öffnet die Stats-Seite. Das Skript speichert ihre letzten 30 Matches noch einmal.":
        "Apre la pagina statistiche. Lo script salva ancora una volta le ultime 30 partite.",
    "Öffnet sich ein anderer Browser als deiner, kopiere die Adresse dorthin.":
        "Se si apre un browser diverso dal tuo, copia l'indirizzo nel tuo.",
    "Öffnet stats.deadbydaylight.com in deinem Browser.":
        "Apre stats.deadbydaylight.com nel tuo browser.",
    "Öffnet tampermonkey.net in deinem Browser.":
        "Apre tampermonkey.net nel tuo browser.",
    "„Nutzerscripts zulassen“ einschalten, auf Englisch „Allow User Scripts“.":
        "Attiva l'interruttore per gli script utente, in inglese «Allow User Scripts».",
    "„Stats-Seite öffnen“ klicken und dich dort anmelden.":
        "Fai clic su «Apri pagina statistiche» e accedi.",
    "„Tampermonkey öffnen“ klicken.":
        "Fai clic su «Apri Tampermonkey».",
    "„Skript installieren“ klicken.":
        "Fai clic su «Installa script».",
    "Führt Schritt für Schritt durch das Einrichten der Match-Daten. Sie merkt sich, wo du bist.":
        "Guida passo per passo alla configurazione dei dati partita. Ricorda a che punto sei.",
    'Add-ons: alle des gewählten Killers. Berechnet werden die mit Haste, Hindered, Mangled oder Aktionstempo; die Kraft selbst zählt nur dort mit, wo ein gewähltes Add-on sie verstärkt.':
        "Accessori: tutti quelli del killer scelto. Vengono calcolati quelli con Haste, Hindered, Mangled o velocità d'azione; il potere stesso conta solo dove un accessorio scelto lo rafforza.",
    # FSC-0115: the calculator's page
    "Reparieren":
        "Riparazione",
    "Heilen":
        "Cure",
    "Bewegung":
        "Movimento",
    "Vaults":
        "Scavalcamenti",
    "Totems, Tore":
        "Totem, cancelli",
    "Am Haken":
        "Al gancio",
    "Angriffe":
        "Attacchi",
    "Ein Generator, alle zusammen":
        "Un generatore, tutti insieme",
    "wirkt hier nicht":
        "qui non ha effetto",
    "nicht berechnet":
        "non calcolato",
    "kein Einfluss":
        "nessuna influenza",
    "Keine Perks":
        "Nessun perk",
    "Items und Add-ons":
        "Oggetti e accessori",
    "Kicks des Killers":
        "Calci del killer",
    "Add-ons des Killers":
        "Accessori del killer",
    "Dein Ergebnis":
        "Il tuo risultato",
    "Was die grosse Zahl zeigt":
        "Che cosa mostra il numero grande",
    "Gespeicherter Build":
        "Build salvata",
    "Name des Builds":
        "Nome della build",
    "Gespeichert: {name}":
        "Salvata: {name}",
    "Build löschen":
        "Elimina build",
    "„{name}“ aus den gespeicherten Builds löschen?":
        "Eliminare «{name}» dalle build salvate?",
    "Die Balken zählen der Reihe nach. „Was bringt am meisten?“ zeigt dagegen, was ohne das Teil allein anders wäre – darum können sich die Zahlen unterscheiden.":
        "Le barre si sommano una dopo l’altra. «Che cosa incide di più?» mostra invece che cosa cambierebbe togliendo solo quell’elemento: per questo i numeri possono essere diversi.",
    "Was bringt am meisten?":
        "Che cosa incide di più?",
    "Noch nichts gewählt. Was in den Builds steckt, erscheint hier nach seiner Wirkung sortiert.":
        "Ancora niente di scelto. Ciò che è nelle build appare qui, ordinato per effetto.",
    "Meine Builds":
        "Le mie build",
    "Letztes Loadout übernehmen":
        "Usa l'ultimo loadout",
    "So kommt die Zeit zustande":
        "Come si compone il tempo",
    "So kommt das Tempo zustande":
        "Come si compone la velocità",
    "Für alle":
        "Per tutti",
    "Great Checks":
        "Prove ottime",
    "Verfehlt":
        "Fallite",
    "Kicks je Generator":
        "Calci per generatore",
    "Weg nach Kick":
        "Via dopo il calcio",
    "Laufweg":
        "Tragitto",
    "Alle Ergebnisse":
        "Tutti i risultati",
    "In die gewählte Karte laden":
        "Carica nella scheda scelta",
    "In dieser Karte ist noch nichts gewählt.":
        "In questa scheda non è ancora scelto nulla.",
    "Mehr als {n} Builds lassen sich nicht speichern – zuerst einen löschen.":
        "Non si possono salvare più di {n} build: eliminane prima una.",
    "Geladen: {name}":
        "Caricata: {name}",
    "Gelöscht: {name}":
        "Eliminata: {name}",
    "fünf, alle zusammen":
        "cinque, tutti insieme",
    "ein Generator, alle":
        "un generatore, tutti",
    "fünf, jeder allein":
        "cinque, ognuno da solo",
    "Ohne Grundwert gibt es hier nichts, was sich zusammensetzt.":
        "Senza un valore base qui non c'è nulla da comporre.",
    "Perk für {who}, Platz {n}":
        "Perk per {who}, posto {n}",
    "Add-on für {who}, Platz {n}":
        "Accessorio per {who}, posto {n}",
    "Item für {who}":
        "Oggetto per {who}",
    "Zuerst oben den Killer wählen – seine Add-ons stehen dann hier.":
        "Scegli prima il killer qui sopra: i suoi accessori appariranno qui.",
    "Zuerst ein Item wählen – seine Add-ons stehen dann hier.":
        "Scegli prima un oggetto: i suoi accessori appariranno qui.",
    "Für dieses Item gibt es keine Add-ons.":
        "Per questo oggetto non ci sono accessori.",
    "Rechnet mit {n} % Great Skill Checks.":
        "Calcola con il {n} % di prove di abilità ottime.",
    "der Killer kostet":
        "il killer costa",
    "Killer wählen":
        "Scegli il killer",
    "Spart {t} bei „{what}“.":
        "Fa risparmiare {t} su «{what}».",
    "Kostet {t} bei „{what}“.":
        "Costa {t} su «{what}».",
    "Ändert „{what}“ um {t}.":
        "Cambia «{what}» di {t}.",
    "Zählt hier mit, ändert mit diesen Builds aber nichts.":
        "Qui conta, ma con queste build non cambia nulla.",
    "Tokens: {names}":
        "Gettoni: {names}",
    "Build speichern":
        "Salva build",
    "Vergleich merken":
        "Tieni per il confronto",
    "Perks":
        "Perk",
    "Items":
        "Oggetti",
    "Auf ein Feld klicken: hier steht, was es bringt.":
        "Fai clic su un riquadro: qui si legge che cosa porta.",
    "Wirkt nicht auf dieses Ergebnis, sondern in einem anderen Bereich.":
        "Non incide su questo risultato, ma su un altro ambito.",
    "Ohne berechenbare Wirkung.":
        "Senza un effetto calcolabile.",
    "sortiert nach Wirkung auf dein Ergebnis":
        "in ordine di effetto sul tuo risultato",
    "An: nur, was das Ergebnis ändert. Aus: alles, auch was hier nicht wirkt oder nicht berechnet wird.":
        "Attivo: solo ciò che cambia il risultato. Disattivo: tutto, anche ciò che qui non ha effetto o non è calcolato.",
    "Auswahl":
        "Selezione",
    "leer":
        "vuoto",
    "Nichts gefunden.":
        "Nessun risultato.",
    "Zeigt oder verbirgt die gespeicherten Builds: laden, löschen und dem nächsten einen Namen geben. Sie liegen nur auf diesem PC.":
        "Mostra o nasconde le build salvate: caricare, eliminare e dare un nome alla prossima. Restano solo su questo PC.",
    "Übernimmt Perks, Item bzw. Killer und Add-ons aus dem neuesten Match der importierten Match-Daten in den Rechner.":
        "Riporta nel calcolatore perk, oggetto o killer e accessori della partita più recente nei dati importati.",
    "Speichert den Build der gewählten Karte unter dem Namen aus „Meine Builds“; ohne Namen nach seinem Inhalt. Derselbe Name ersetzt den alten Stand.":
        "Salva la build della scheda scelta con il nome scritto in «Le mie build»; senza nome, in base al contenuto. Lo stesso nome sostituisce quella precedente.",
    "Setzt den gespeicherten Build in die gewählte Karte. Einen Killer-Build immer in die Karte des Killers.":
        "Mette la build salvata nella scheda scelta. Una build da killer va sempre nella scheda del killer.",
    "Löscht den gespeicherten Build aus der Liste. Was in den Karten steht, bleibt.":
        "Elimina la build salvata dall'elenco. Ciò che è nelle schede resta.",
    "Hält die jetzige Auswahl (Builds und Annahmen) als Build A fest. Oben und in der Tabelle steht er danach neben allem, was Sie ändern – so lassen sich zwei Builds vergleichen.":
        "Tiene la scelta attuale (build e ipotesi) come build A. In alto e nella tabella resta accanto a tutto ciò che cambi, così si confrontano due build.",
    "Zeigt Schritt für Schritt, was die Builds und der Killer am Ergebnis ändern. Auf oder zu bleibt gemerkt.":
        "Mostra passo per passo come le build e il killer cambiano il risultato. Resta aperto o chiuso come lo lasci.",
    "Setzt das Gezeigte in den gewählten Platz. Geht auch mit einem Doppelklick auf das Feld.":
        "Mette ciò che è mostrato nel posto scelto. Funziona anche con un doppio clic sul riquadro.",
    "Setzt das Gezeigte bei jedem Survivor des Teams ein, der es noch nicht hat und einen freien Platz dafür hat. Ein Item ersetzt das bisherige.":
        "Mette ciò che è mostrato a ogni sopravvissuto della squadra che non lo ha ancora e ha un posto libero. Un oggetto sostituisce quello attuale.",
    "Leert den gewählten Platz. Geht auch mit einem Rechtsklick auf den Platz oder mit Entf.":
        "Svuota il posto scelto. Funziona anche con un clic destro sul posto o con Canc.",
    "Übernimmt den Build der gewählten Karte – Perks, Item, Add-ons – für alle Survivor des Teams.":
        "Usa la build della scheda scelta – perk, oggetto, accessori – per tutti i sopravvissuti della squadra.",
    # FSC-0100: OBS einrichten
    "Von Hand geht es so: in OBS unter Werkzeuge → WebSocket-Servereinstellungen den Server einschalten, dann Port und Passwort hier eintragen.":
        "A mano: in OBS apri Strumenti → Impostazioni server WebSocket e attiva il server, poi inserisci qui porta e password.",
    "Bitte OBS schliessen. Danach geht es von selbst weiter.":
        "Chiudi OBS. Poi si continua da solo.",
    "Bitte jetzt OBS öffnen. Fog Scout verbindet sich dann von selbst.":
        "Ora apri OBS. Fog Scout si collega poi da solo.",
    "OBS antwortet nicht. Bitte OBS einmal schliessen und wieder öffnen.":
        "OBS non risponde. Chiudi OBS e riaprilo.",
    "OBS ist verbunden. Port und Passwort sind übernommen.":
        "OBS è collegato. Porta e password sono state riprese.",
    "Fog Scout läuft als Administrator und ändert dann nichts an OBS.":
        "Fog Scout è in esecuzione come amministratore e in questo caso non modifica nulla in OBS.",
    "OBS nicht gefunden. Du bekommst es kostenlos auf obsproject.com.":
        "OBS non trovato. Lo trovi gratis su obsproject.com.",
    "Dein OBS ist eine portable Version, die Fog Scout nicht einrichten kann.":
        "Il tuo OBS è una versione portatile, che Fog Scout non può configurare.",
    "Der WebSocket-Server von OBS ist ohne Passwort eingestellt. Andere Geräte in deinem Netz könnten OBS damit steuern, darum schaltet Fog Scout ihn nicht ein.":
        "Il server WebSocket di OBS è impostato senza password. Altri dispositivi nella tua rete potrebbero così controllare OBS, perciò Fog Scout non lo attiva.",
    "Fog Scout kann die Einstellungen von OBS nicht sicher ändern.":
        "Fog Scout non può modificare in sicurezza le impostazioni di OBS.",
    "Zu lange auf OBS gewartet. Versuche es noch einmal.":
        "Attesa di OBS troppo lunga. Riprova.",
    "Port oder Passwort wurde inzwischen von Hand geändert, darum wurde nichts übernommen.":
        "Nel frattempo porta o password sono state modificate a mano, perciò non è stato ripreso nulla.",
    "Der WebSocket-Server in OBS ist schon eingeschaltet.":
        "Il server WebSocket in OBS è già attivo.",
    # the page "Einstellungen" (FSC-0118)
    "Zeigt oder verbirgt die Karte.": "Mostra o nasconde la mappa.",
    "Nächste Fassung derselben Map.": "Versione successiva della stessa mappa.",
    "Karte im Spiel mit der Maus ziehen.": "Trascina la mappa nel gioco con il mouse.",
    "Dreht um 90 Grad.": "Ruota di 90 gradi.",
    "Bei Maps mit mehreren Etagen.": "Per le mappe con più piani.",
    "Sucht den Map-Namen sofort.": "Cerca subito il nome della mappa.",
    "Nimmt die Karte weg und sucht neu.": "Toglie la mappa e cerca di nuovo.",
    "Zählt für deine Serie.": "Conta per la tua serie.",
    "Beendet deine Serie.": "Termina la tua serie.",
    "Speichert zugleich den Sofort-Clip.": "Salva anche la clip istantanea.",
    "Auch ausserhalb einer Runde.": "Anche fuori da un round.",
    "Stoppt alle vier.": "Ferma tutti e quattro.",
    "Du wechselst zwischen Killer und Survivor.": "Passi da assassino a sopravvissuto e viceversa.",
    "So sieht Fog Scout aus.": "L'aspetto di Fog Scout.",
    "Was beim Anmelden und Minimieren geschieht.": "Cosa succede all'accesso e quando riduci a icona.",
    "Sicherung": "Copie di sicurezza",
    "Damit nichts verloren geht.": "Così non va perso nulla.",
    "Fog Scout fragt vorher nach.": "Fog Scout chiede prima.",
    "Im Match": "Nella partita",
    "Was Fog Scout vom Bildschirm liest.": "Cosa legge Fog Scout dallo schermo.",
    "Sprache im Spiel": "Lingua nel gioco",
    "Map-Namen": "Nomi delle mappe",
    "Selten nötig.": "Serve di rado.",
    "Nach der Runde": "Dopo il round",
    "Beginn und Ende": "Inizio e fine",
    "Bild und Ton": "Immagine e suono",
    "Was im Video zu sehen und zu hören ist.": "Cosa si vede e si sente nel video.",
    "Mehr mit OBS": "Altro con OBS",
    "Von stats.deadbydaylight.com.": "Da stats.deadbydaylight.com.",
    "Runden, die nicht als normale zählen.": "Round che non contano come normali.",
    "Dienste": "Servizi",
    "Jeder ist freiwillig. Fog Scout läuft auch ohne.": "Ognuno è facoltativo. Fog Scout funziona anche senza.",
    "Gelten auch im Spiel. Zum Ändern die Tasten anklicken und neue drücken.":
        "Valgono anche nel gioco. Per cambiarli, clicca sui tasti e premi quelli nuovi.",
    "Pop-up": "Finestra",
    "Ganze Platte": "Tutto il disco",
    "Sprache / Language": "Lingua / Language",
    "Für Fog Scout. Die Sprache im Spiel steht unter Erkennung.":
        "Per Fog Scout. La lingua del gioco è in Rilevamento.",
    "Hell, dunkel oder fast schwarz für OLED-Bildschirme.": "Chiaro, scuro o quasi nero per schermi OLED.",
    "Für Schalter, Knöpfe und Markierungen.": "Per interruttori, pulsanti ed evidenziazioni.",
    "Dunkelgrüne Flächen, helle Schrift wie Papier, Bernstein als Farbe.":
        "Superfici verde scuro, scritte chiare come carta, ambra come colore.",
    "Für alle Seiten von Fog Scout, nicht für das Overlay im Spiel.":
        "Per tutte le pagine di Fog Scout, non per l'overlay nel gioco.",
    "Anordnung": "Disposizione",
    "Seiten, Reiter und Kästen wieder in der ursprünglichen Reihenfolge.":
        "Pagine, schede e riquadri di nuovo nell'ordine originale.",
    "Startet nach der Anmeldung und wartet unten rechts bei der Uhr.":
        "Si avvia dopo l'accesso e attende in basso a destra vicino all'orologio.",
    "Beim Minimieren zur Uhr": "Riduci vicino all'orologio",
    "Das Fenster verschwindet aus der Taskleiste. Doppelklick auf das Symbol holt es zurück.":
        "La finestra sparisce dalla barra delle applicazioni. Un doppio clic sull'icona la riporta.",
    "Führt noch einmal Schritt für Schritt durch das Wichtigste.":
        "Ti guida di nuovo passo dopo passo tra le cose più importanti.",
    "Version": "Versione",
    "Fragt GitHub, nur bei diesem Klick.": "Chiede a GitHub, solo con questo clic.",
    "Neue Version": "Nuova versione",
    "Installiert wird nie, solange DBD läuft.": "Non installa mai mentre DBD è in esecuzione.",
    "Updates beim Start holen": "Scarica aggiornamenti all'avvio",
    "Nur über die Verknüpfung. Eigene Änderungen werden nie überschrieben.":
        "Solo tramite il collegamento. Le tue modifiche non vengono mai sovrascritte.",
    "Tägliche Kopie": "Copia giornaliera",
    "Runden und Match-Daten, jeweils die letzten 14 Stände.": "Round e dati partita, le ultime 14 copie.",
    "Runden, Match-Daten, Einstellungen und eigene Karten in einer Datei. Ohne Aufnahmen.":
        "Round, dati partita, impostazioni e mappe tue in un file. Senza registrazioni.",
    "In eine Datei speichern oder aus einer Datei laden.": "Salva in un file o carica da un file.",
    "Ordner": "Cartelle",
    "Deine Daten und die mitgelieferten Karten im Explorer.": "I tuoi dati e le mappe incluse in Esplora file.",
    "Fragt vorher nach und legt eine Kopie an.": "Chiede prima e crea una copia.",
    "Runden, Match-Daten, eigene Bilder und Notizen bleiben. Danach startet Fog Scout neu.":
        "Round, dati partita, immagini e note tue restano. Poi Fog Scout si riavvia.",
    "Map automatisch erkennen": "Rileva la mappa da sola",
    "Die passende Karte erscheint, sobald der Map-Name im Spiel steht.":
        "La mappa giusta appare appena il nome compare nel gioco.",
    "Nach der Runde ausblenden": "Nascondi dopo il round",
    "Auch in der Lobby, beim Laden und wenn DBD zu ist.":
        "Anche nella lobby, durante il caricamento e con DBD chiuso.",
    "In Menüs ausblenden": "Nascondi nei menu",
    "Solange im Spiel der Mauszeiger zu sehen ist, zum Beispiel mit Esc.":
        "Finché nel gioco si vede il puntatore, per esempio con Esc.",
    "Punkte mitzählen": "Conta i punti",
    "Zählt die Punkte oben rechts und speichert sie je Kategorie bei der Runde.":
        "Conta i punti in alto a destra e li salva per categoria nel round.",
    "Ergebnis mitschreiben": "Annota il risultato",
    "Merkt sich am Ende, wer entkommen ist, bis die offiziellen Daten da sind.":
        "Ricorda alla fine chi è fuggito, finché non ci sono i dati ufficiali.",
    "Sprachen im Spiel": "Lingue nel gioco",
    "In welchen Sprachen Fog Scout Map-Namen sucht.": "Le lingue in cui Fog Scout cerca i nomi delle mappe.",
    "Sprache selbst erkennen": "Rileva la lingua da sola",
    "Steht das Spiel auf einer anderen Sprache, kommt sie von selbst dazu.":
        "Se il gioco è in un'altra lingua, viene aggiunta da sola.",
    "Auch erkennen, wenn etwas über DBD liegt": "Rileva anche se qualcosa copre DBD",
    "Zum Beispiel ein Browserfenster. Nur solange DBD im Hintergrund ist.":
        "Per esempio una finestra del browser. Solo con DBD in secondo piano.",
    "Wie oft nachsehen": "Quanto spesso guardare",
    "Mehr Blicke erkennen die Map etwas früher und brauchen mehr Leistung.":
        "Più sguardi trovano la mappa un po' prima e richiedono più potenza.",
    "Verdecktes Fenster, wie oft nachgesehen wird": "Finestra coperta, quanto spesso guardare",
    "Mit Ton, damit du in der Wartezeit etwas anderes tun kannst.": "Con un suono, così nell'attesa puoi fare altro.",
    "READY nicht vergessen": "Non dimenticare PRONTO",
    "Wenn der Countdown abläuft und du noch nicht bereit bist.":
        "Quando il conto alla rovescia sta per finire e non sei ancora pronto.",
    "Runde ohne Blutpunkte": "Round senza punti sangue",
    "Dein Bestand ist nach der Runde gleich, das Limit ist wohl erreicht.":
        "Dopo il round ne hai quanti prima, quindi il limite è probabilmente raggiunto.",
    "Eine Minute nach Beginn stand noch kein Map-Name im Bild.":
        "Un minuto dopo l'inizio non c'era ancora il nome della mappa.",
    "Bilanz der Sitzung": "Numeri della sessione",
    "Runden, Spielzeit und Kills, sobald du DBD beendest.": "Round, tempo di gioco e uccisioni appena chiudi DBD.",
    "Match-Daten holen": "Recupera i dati partita",
    "Wenn viele Runden noch nicht mit der Stats-Seite abgeglichen sind.":
        "Quando molti round non sono ancora sincronizzati con la pagina statistiche.",
    "Match-Daten eingelesen": "Dati partita letti",
    "Wie viele Matches dazukamen und dass die Datei gelöscht ist.":
        "Quante partite si sono aggiunte e che il file è stato eliminato.",
    "Nur wenn DBD im Hintergrund ist": "Solo con DBD in secondo piano",
    "Solange du im Spiel bist, bleibt es still.": "Finché sei nel gioco resta in silenzio.",
    "Meldung ausprobieren": "Prova una notifica",
    "Im Spiel erscheint ein eigenes Fenster unten rechts, sonst eine Meldung von Windows.":
        "Nel gioco appare una finestra in basso a destra, altrimenti una notifica di Windows.",
    "Aufnehmen mit": "Registra con",
    "OBS bietet mehr Auswahl, Fog Scout braucht kein zweites Programm.":
        "OBS offre più scelta, Fog Scout non richiede un secondo programma.",
    "Startet und stoppt von selbst.": "Si avvia e si ferma da sola.",
    "Ordner für Aufnahmen": "Cartella delle registrazioni",
    "Ist er voll, gehen die ältesten Aufnahmen zuerst.": "Quando è piena, si eliminano prima le più vecchie.",
    "Schon beim Laden beginnen": "Inizia già al caricamento",
    "Der Anfang der Runde ist sicher drauf, dazu der Ladebildschirm.":
        "L'inizio del round c'è di sicuro, insieme alla schermata di caricamento.",
    "Nach dem Ende weiter aufnehmen": "Continua dopo la fine",
    "So ist das Ergebnis noch zu sehen.": "Così si vede ancora il risultato.",
    "Sekunden davor mitspeichern": "Salva anche i secondi prima",
    "Nimmt mit, was kurz vor der Aufnahme war.": "Include ciò che è successo poco prima della registrazione.",
    "Nur das DBD-Fenster": "Solo la finestra di DBD",
    "Ohne Discord, Benachrichtigungen und andere Fenster.": "Senza Discord, notifiche e altre finestre.",
    "Overlay ins Video": "Overlay nel video",
    "Wähle, was davon im Video zu sehen ist.": "Scegli quali parti si vedono nel video.",
    "Stellt OBS ein, sobald DBD startet.": "Imposta OBS appena si avvia DBD.",
    "Sofort-Clip mit F8": "Clip istantanea con F8",
    "Speichert die letzten Sekunden als eigenes Video.": "Salva gli ultimi secondi come video a parte.",
    "Editor-Projekte von selbst speichern": "Salva da soli i progetti dell'editor",
    "Ausgeschaltet speichert nur Strg+S.": "Se disattivato, salva solo Ctrl+S.",
    "Farming-Runden getrennt ablegen": "Tieni separati i round di farming",
    "Behaltene Aufnahmen und solche mit einer Marke bleiben.": "Quelle tenute e quelle con un segno restano.",
    "OBS mit DBD starten": "Avvia OBS con DBD",
    "Falls es noch nicht läuft. OBS öffnet sich minimiert.":
        "Se non è già in esecuzione. OBS si apre ridotto a icona.",
    "Zwischenspeicher nur beim Spielen": "Buffer di replay solo mentre giochi",
    "Startet den Wiederholungspuffer von OBS mit DBD und stoppt ihn danach. F8 braucht ihn.":
        "Avvia il buffer di replay di OBS con DBD e poi lo ferma. F8 ne ha bisogno.",
    "Szene mit dem Spiel wechseln": "Cambia scena con il gioco",
    "Zum Beispiel mit Kamera in der Lobby und ohne im Match.":
        "Per esempio con la webcam nella lobby e senza nella partita.",
    "Zugang zu OBS": "Accesso a OBS",
    "OBS mitstarten, Zwischenspeicher, Szenen wechseln": "Avvio di OBS, buffer di replay, cambio scena",
    "Abgleich": "Sincronizzazione",
    "Stats-Seite nach dem Spielen öffnen": "Apri la pagina statistiche dopo aver giocato",
    "Holt die letzten 30 Matches, sobald du DBD beendest. Nie während des Spiels.":
        "Recupera le ultime 30 partite appena chiudi DBD. Mai durante il gioco.",
    "Im Browser einrichten": "Configura nel browser",
    "Einmal nötig, damit die Seite deine Matches speichert.":
        "Serve una volta, perché la pagina salvi le tue partite.",
    "Ohne Crossplay ist Farming": "Senza crossplay è farming",
    "Runden, bei denen Crossplay in der Lobby aus war.": "Round con il crossplay disattivato nella lobby.",
    "Alle Runden auf diesem Server": "Tutti i round su questo server",
    "Zählen ebenfalls als Farming.": "Contano anch'essi come farming.",
    "Farming-Gegner": "Avversari di farming",
    "Rechtsklick auf einen Charakter unter Statistik › Gegner.":
        "Clic destro su un personaggio in Statistiche › Avversari.",
    "Alle Matches neu holen": "Recupera di nuovo tutte le partite",
    "Die letzten 30, zum Beispiel nach einer Neuinstallation.":
        "Le ultime 30, per esempio dopo una nuova installazione.",
    "Für die Fehlersuche: nur Feldnamen, keine Werte.":
        "Per la ricerca di errori: solo nomi dei campi, nessun valore.",
    "Neu holen, Aufbau speichern": "Recuperare di nuovo, salvare la struttura",
    "Nimmt deine Runden auf.": "Registra i tuoi round.",
    "Zeigt in der Musikkarte, was als Nächstes kommt.": "Mostra nella scheda musica cosa viene dopo.",
    "Lädt deine Clips hoch, Runden nur auf Wunsch.": "Carica le tue clip, i round solo se vuoi.",
    "Hilft in der Suche und in den Editoren, nur auf deinen Klick.":
        "Aiuta nella ricerca e negli editor, solo con un tuo clic.",
    "Spielserver": "Server di gioco",
    "Welche Regionen DBD für dich nehmen darf, mit Ping.": "Quali regioni può usare DBD per te, con il ping.",
    "Alle Tasten zurücksetzen": "Ripristina tutti i tasti",
    "Setzt alle auf die Belegung vom ersten Start.": "Riporta tutti ai tasti del primo avvio.",
    "Fragen und Ideen": "Domande e idee",
    "Starten": "Avvia",
    "Jetzt suchen": "Cerca ora",
    "Sichern …": "Salva …",
    "Wiederherstellen …": "Ripristina …",
    "Importieren …": "Importa …",
    "Daten öffnen": "Apri dati",
    "Karten öffnen": "Apri mappe",
    "Löschen …": "Elimina …",
    "Zurücksetzen …": "Ripristina …",
    "{n} pro Sekunde": "{n} al secondo",
    "Testen": "Prova",
    "Ändern …": "Cambia …",
    "Skript kopieren": "Copia script",
    "Öffnen": "Apri",
    "Meldungen": "Notifiche",
    "Mit der Runde zu einer Datei verbinden": "Unisci al round in un solo file",
    "Sonst liegt der Anfang als eigene Datei daneben.": "Altrimenti l'inizio resta accanto come file a parte.",
    "Im Video zeigen": "Mostra nel video",
    "Aufnehmen": "Registra",
    "Jede Quelle auf eigener Tonspur": "Ogni fonte su una traccia propria",
    "So kannst du später im Clip-Editor zum Beispiel Discord ausschalten.":
        "Così nell'editor clip puoi disattivare per esempio Discord.",
    "Kurze Meldung zeigen": "Mostra una breve notifica",
    "Unten rechts, auch im Spiel, ohne Ton.": "In basso a destra, anche nel gioco, senza suono.",
    "Zugang": "Accesso",
    "„Als nächstes“ zeigen": "Mostra «Prossimi brani»",
    "Unter oder neben dem laufenden Lied.": "Sotto o accanto al brano in corso.",
    "Einmal einrichten": "Da configurare una volta",
    "Clips von selbst hochladen": "Carica le clip da sole",
    "Wer sie sehen darf": "Chi può vederle",
    "In Playlists einsortieren": "Aggiungi alle playlist",
    "Danach einmal neu verbinden.": "Poi ricollegati una volta.",
    "Dienst": "Servizio",
    "Jeder hat seinen eigenen Schlüssel, sein Modell und seine Kosten.":
        "Ognuno ha la sua chiave, il suo modello e i suoi costi.",
    "Fragen in der Suche": "Domande nella ricerca",
    "Fragen zur Statistik": "Domande sulle statistiche",
    "Vorschläge im Clip-Editor": "Suggerimenti nell'editor clip",
    "Dabei Standbilder mitschicken": "Invia anche fermi immagine",
    "Vorschläge im Bild-Editor": "Suggerimenti nell'editor immagini",
    "Was gesendet wird": "Cosa viene inviato",
    "Kosten": "Costi",
    "Alle im Gespräch müssen mit der Aufnahme einverstanden sein.":
        "Tutti nella conversazione devono accettare la registrazione.",
    "In Lobby und Menü": "In lobby e menu",
    "Dashboard öffnen": "Apri dashboard",
    "Trennen": "Disconnetti",
    "Datei laden …": "Carica file …",
    "Schlüssel (API-Key)": "Chiave (API key)",
    "Übriger PC-Ton": "Altro suono del PC",
    "Alles zusammen": "Tutto insieme",
    "Ein": "Attivo",
    "heute": "oggi",
    "nichts": "nulla",
    "gestern": "ieri",
    "{n} von {total} Meldungen sind ein.": "{n} notifiche su {total} sono attive.",
    "Kostenlos und offen, ein Fan-Projekt.": "Gratuito e aperto, un progetto di fan.",
    "{used} belegt, {free} frei. Voll? Dann gehen die ältesten.":
        "{used} occupati, {free} liberi. Pieno? Si eliminano le più vecchie.",
    "zuletzt {day}": "ultima {day}",
    "keine": "nessuna",
    "ein": "attivo",
    "Maps werden von selbst erkannt.": "Le mappe vengono rilevate da sole.",
    "Maps werden nicht von selbst erkannt.": "Le mappe non vengono rilevate da sole.",
    "{n} fehlen": "{n} da fare",
    "{n} offen": "{n} senza risultato",
    "Noch keine offiziellen Match-Daten.": "Ancora nessun dato ufficiale delle partite.",
    "{n} von {total} Diensten verbunden, Spielserver: {words}.":
        "{n} servizi su {total} connessi, server di gioco: {words}.",
    "{n} von {total} Diensten verbunden.": "{n} servizi su {total} connessi.",
    "{n} von {total} Hotkeys belegt, keiner doppelt.": "{n} hotkey su {total} assegnate, nessuna doppia.",
    "{n} von {total} Hotkeys belegt, {double} doppelt.": "{n} hotkey su {total} assegnate, {double} doppie.",
    "Letzte Aufnahme": "Ultima registrazione",
    "alles abgeglichen": "tutto sincronizzato",
    "{n} Runden seit dem letzten Abgleich.": "{n} round dall'ultima sincronizzazione.",
    "Alle Runden sind abgeglichen.": "Tutti i round sono sincronizzati.",
    "Ohne": "Nessuno",
    "Belegt": "Assegnate",
    "Ohne Taste": "Senza tasto",
    "Doppelt": "Doppie",
    "Nur solange DBD vorne ist": "Solo con DBD in primo piano",
    "Mehr dazu": "Altro",
    "Zuklappen": "Chiudi",
    "{n} geändert": "{n} modificate",
    "In Einstellungen suchen": "Cerca nelle impostazioni",
    "Zeigt nur, was du anders eingestellt hast als beim ersten Start":
        "Mostra solo ciò che hai impostato diversamente dal primo avvio",
    "Weitere zeigen": "Mostra altro",
    "Suche": "Ricerca",
    "Geändert": "Modificate",
    "{n} Einstellungen, ein Klick links öffnet wieder einen Bereich.":
        "{n} impostazioni, un clic a sinistra riapre un'area.",
    "Wofür": "A cosa serve",
    "Zustand": "Stato",
    "Auf Standard: {value}": "Predefinito: {value}",
    "Deine Belegung": "I tuoi tasti",
    "Alles wie beim ersten Start.": "Tutto come al primo avvio.",
    "Noch keine Aufnahme. Die nächste erscheint hier.": "Ancora nessuna registrazione. La prossima appare qui.",
    "Stand": "Situazione",
    "Anders als beim ersten Start": "Diverso dal primo avvio",
    "Runde": "Round di gioco",
    # the page "Einstellungen" (FSC-0118)
    "Programmstart": "Avvio",
    "Runden werden nicht aufgenommen.": "I round non vengono registrati.",
    "Jede Runde wird mit {name} aufgenommen, {size} frei.": "Ogni round viene registrato con {name}, {size} liberi.",
    "Jede Runde wird mit {name} aufgenommen.": "Ogni round viene registrato con {name}.",
    "Fog Scout {version}, letzte Sicherung {day}.": "Fog Scout {version}, ultimo backup {day}.",
    "Fog Scout {version}, noch keine Sicherung.": "Fog Scout {version}, ancora nessun backup.",
    # FSC-0097: one rule for every streak
    "Serie {n}":
        "Serie {n}",
    "{n} vom Bildschirm oder von Hand":
        "{n} dallo schermo o a mano",
    "keine Killer-Runden mit Ergebnis":
        "nessun round da Killer con risultato",
    "keine Survivor-Runden mit Ergebnis":
        "nessun round da Sopravvissuto con risultato",
    "zählt nicht (von Hand)":
        "non conta (a mano)",
    "wahrscheinlich {result}":
        "probabilmente {result}",
    "{result} (laut Ergebnis)":
        "{result} (secondo la schermata)",
    # FSC-0097: the overview asks for an unclear result
    "1 Runde braucht dein Ergebnis":
        "1 round aspetta il tuo risultato",
    "{n} Runden brauchen dein Ergebnis":
        "{n} round aspettano il tuo risultato",
    "Alle ansehen":
        "Mostra tutti",
    "Die Runde zählt in keiner Serie. Ändern kannst du das unter Statistik → Letzte Runden.":
        "Il round non conta in nessuna serie. Puoi cambiarlo in Statistiche → Ultimi round.",
    "Ergebnis nicht gespeichert, die Datei ist gerade gesperrt. Bitte noch einmal klicken.":
        "Risultato non salvato, il file è bloccato in questo momento. Fai clic di nuovo.",
    "Ergebnis unbekannt":
        "risultato sconosciuto",
    "Letzte Antwort zurückgenommen.":
        "Ultima risposta annullata.",
    "Nein, gewonnen":
        "No, vinto",
    "Nein, verloren":
        "No, perso",
    "Nicht zählen":
        "Non contare",
    "Nimmt deine letzte Antwort zurück: {round}":
        "Annulla la tua ultima risposta: {round}",
    "Zeigt alle offenen Runden markiert unter Statistik → Letzte Runden.":
        "Mostra tutti i round senza risultato, evidenziati in Statistiche → Ultimi round.",
    "Zählt die Runde in den Serien als gewonnen, bis die Stats-Seite sie kennt.":
        "Conta il round come vinto nelle serie finché la pagina statistiche non lo conosce.",
    "Zählt die Runde in den Serien als verloren, bis die Stats-Seite sie kennt.":
        "Conta il round come perso nelle serie finché la pagina statistiche non lo conosce.",
    "als gewonnen gezählt":
        "contato come vinto",
    "als verloren gezählt":
        "contato come perso",
    "wird nicht gezählt":
        "non conta",
    "gewonnen":
        "vinto",
    "verloren":
        "perso",
    "noch {n} offen":
        "altri {n} senza risultato",
    # FSC-0100: der Knopf
    "OBS einrichten":
        "Configura OBS",
    "obsproject.com öffnen":
        "Apri obsproject.com",
    "Schaltet in OBS den WebSocket-Server ein und übernimmt Port und Passwort. Nur auf deinen Klick.":
        "Attiva il server WebSocket in OBS e riprende porta e password. Solo con un tuo clic.",
    "Fog Scout schaltet in OBS den WebSocket-Server ein und übernimmt Port und Passwort. OBS muss dafür einmal geschlossen sein.":
        "Fog Scout attiva il server WebSocket in OBS e riprende porta e password. Per farlo OBS deve essere chiuso una volta.",
    "Hört auf zu warten. Deine bisherigen Werte bleiben.":
        "Smette di aspettare. I tuoi valori precedenti restano.",
    "Öffnet die Download-Seite von OBS im Browser. Fog Scout lädt und installiert nichts.":
        "Apre nel browser la pagina di download di OBS. Fog Scout non scarica e non installa nulla.",
    # FSC-0100: kurze Pause
    "Einen Moment …":
        "Un momento …",
    "Im Browser öffnet sich ein Tab von Tampermonkey. Dort auf „Installieren“ klicken.":
        "Nel browser si apre una scheda di Tampermonkey. Lì fai clic su «Installa».",
    "Zeigt der Browser nur Text? Dann fehlt Tampermonkey oder der Schalter ist aus. Geh zurück zu Schritt 2 oder 3.":
        "Il browser mostra solo testo? Allora manca Tampermonkey o l'interruttore è spento. Torna al passo 2 o 3.",
    "Klappt das nicht, oder öffnet sich ein anderer Browser als deiner? Dann nimm „Skript kopieren“.":
        "Non funziona, o si apre un browser diverso dal tuo? Allora usa «Copia script».",
    "Lösch danach in Tampermonkey das alte Skript „DbD Map Scout – match export“, sonst speichern beide.":
        "Poi elimina in Tampermonkey il vecchio script «DbD Map Scout – match export», altrimenti salvano entrambi.",
    "Die Seite liess sich nicht öffnen. Nimm „Skript kopieren“.":
        "Impossibile aprire la pagina. Usa «Copia script».",
    "Öffnet das Skript in deinem Browser, von der Seite von Fog Scout auf GitHub.":
        "Apre lo script nel tuo browser, dalla pagina di Fog Scout su GitHub.",
    "Im Browser öffnet sich ein Tab von Tampermonkey. Dort auf „Installieren“ klicken. Zeigt der Browser nur Text, fehlt Tampermonkey oder der Schalter für Nutzerskripte ist aus. Die Anleitung unter Einstellungen → Match-Daten hilft weiter.":
        "Nel browser si apre una scheda di Tampermonkey. Lì fai clic su «Installa». Se il browser mostra solo testo, manca Tampermonkey o l'interruttore per gli script utente è spento. Ti aiuta la guida in Impostazioni → Dati partita.",
    "Öffnet das Skript in deinem Browser, von der Seite von Fog Scout auf GitHub. Tampermonkey fragt dann, ob du es installieren willst. Fog Scout lädt es nie selbst. Solange DBD läuft, öffnet sich nichts.":
        "Apre lo script nel tuo browser, dalla pagina di Fog Scout su GitHub. Tampermonkey chiede poi se vuoi installarlo. Fog Scout non lo scarica mai da sé. Finché DBD è in esecuzione non si apre nulla.",
    "Eine Station zurück (Pfeil nach links).":
        "Una tappa indietro (freccia sinistra).",
    "Weiter (Eingabe oder Pfeil nach rechts).":
        "Avanti (Invio o freccia destra).",
    "Beendet die Einführung (Esc).":
        "Termina l'introduzione (Esc).",
    "Einführung geschlossen: Fehler an der Station {name}":
        "Introduzione chiusa: errore alla tappa {name}",
    "Einführung: Ziel der Station {name} nicht gefunden – die Karte steht in der Mitte.":
        "Introduzione: elemento della tappa {name} non trovato – la scheda è al centro.",
    "Willkommen bei Fog Scout":
        "Benvenuto in Fog Scout",
    "In rund zwei Minuten siehst du, was das Programm für dich macht. An deinen Einstellungen ändert sich dabei nichts.":
        "In circa due minuti vedi che cosa fa il programma per te. Le tue impostazioni non cambiano.",
    "Los geht’s":
        "Iniziamo",
    "Das meiste passiert von selbst":
        "Quasi tutto avviene da solo",
    "Starte einfach DBD. Fog Scout erkennt die Map, zeigt dir die Karte im Spiel und blendet sie nach der Runde wieder aus. Hier siehst du, was gerade läuft.":
        "Avvia semplicemente DBD. Fog Scout riconosce la mappa, ti mostra la cartina nel gioco e la nasconde dopo il round. Qui vedi che cosa succede in questo momento.",
    "Du bestimmst, was im Spiel erscheint":
        "Decidi tu che cosa appare nel gioco",
    "In dieser Reihe schaltest du die Elemente ein und aus. Mit „Anordnen“ schiebst du sie dorthin, wo du sie haben willst.":
        "In questa riga attivi e disattivi gli elementi. Con «Disponi» li sposti dove li vuoi.",
    "Alle Karten zum Nachschauen":
        "Tutte le mappe da consultare",
    "Ein Klick auf eine Map öffnet die grosse Ansicht. Du kannst Favoriten setzen, Notizen schreiben und eigene Kartenbilder hinzufügen.":
        "Un clic su una mappa apre la vista grande. Puoi scegliere le preferite, scrivere note e aggiungere immagini tue.",
    "Starke Szene? Drück {key}":
        "Bella scena? Premi {key}",
    "{key} merkt sich die Stelle in der Aufnahme und speichert auf Wunsch gleich die letzten Sekunden als Clip. {recording}":
        "{key} segna il punto nella registrazione e, se vuoi, salva subito gli ultimi secondi come clip. {recording}",
    "Starke Szene? Merk sie dir":
        "Bella scena? Segnala",
    "Eine Taste merkt sich die Stelle in der Aufnahme und speichert auf Wunsch gleich die letzten Sekunden als Clip. Gewählt ist noch keine, das geht unter Einstellungen → Hotkeys. {recording}":
        "Un tasto segna il punto nella registrazione e, se vuoi, salva subito gli ultimi secondi come clip. Non ne hai ancora scelto uno: puoi farlo in Impostazioni → Hotkey. {recording}",
    "Die Aufnahme ist noch aus, einschalten kannst du sie unter Einstellungen → Aufnahmen.":
        "La registrazione è ancora disattivata: puoi attivarla in Impostazioni → Registrazioni.",
    "Fog Scout nimmt deine Runden selbst auf.":
        "Fog Scout registra i tuoi round da solo.",
    "Deine Runden nimmt OBS auf, Fog Scout sagt ihm wann.":
        "I tuoi round li registra OBS, Fog Scout gli dice quando.",
    "Clips schnell teilen":
        "Condividi le clip in fretta",
    "Mit „Schnell teilen“ kürzt du einen Clip, verdeckst die Namen und speicherst ihn. Den grossen Editor brauchst du dafür nicht.":
        "Con «Condivisione rapida» accorci una clip, copri i nomi e la salvi. L'editor grande non serve.",
    "Sieh, wie es läuft":
        "Guarda come sta andando",
    "Runden, Maps, Wartezeiten und Serien zählt Fog Scout selbst. Für genaue Kills und Escapes kannst du deine Match-Daten dazunehmen. Das richtest du später unter „Hilfe“ ein.":
        "Fog Scout conta da solo round, mappe, tempi di attesa e serie. Per uccisioni e fughe esatte puoi aggiungere i tuoi dati partita. Li configuri più tardi in «Aiuto».",
    "Nicht gefunden? Such danach":
        "Non lo trovi? Cercalo",
    "Strg+F findet jede Einstellung, jede Seite und jede Map.":
        "Ctrl+F trova ogni impostazione, ogni pagina e ogni mappa.",
    "Das war’s schon":
        "Tutto qui",
    "Unter „Hilfe“ unten links startest du diese Einführung jederzeit neu. Dort findest du auch die Anleitung für die Match-Daten und das Handbuch. {pages}":
        "In «Aiuto», in basso a sinistra, puoi riavviare questa introduzione quando vuoi. Lì trovi anche la guida per i dati partita e il manuale. {pages}",
    "Kurze Einführung":
        "Breve introduzione",
    "Hilfe":
        "Aiuto",
    "Einführung, Handbuch, Einrichtung und Kontakt.":
        "Introduzione, manuale, configurazione e contatti.",
    "Einführung starten":
        "Avvia l'introduzione",
    "In rund zwei Minuten durch das Wichtigste.":
        "Le cose più importanti in circa due minuti.",
    "Für genaue Kills, Escapes und Bloodpoints.":
        "Per uccisioni, fughe e bloodpoint esatti.",
    "Einrichtung nochmals starten":
        "Riavvia la configurazione",
    "Sprache, Overlay, Hotkeys und mehr.":
        "Lingua, overlay, hotkey e altro.",
    "Handbuch":
        "Manuale",
    "Alles im Einzelnen, auf GitHub im Browser.":
        "Tutto nei dettagli, su GitHub nel browser (in inglese).",
    "Fragen, Fehler und Ideen.":
        "Domande, errori e idee.",
    "Die Seite liess sich nicht öffnen. Hier findest du sie: {url}":
        "Impossibile aprire la pagina. La trovi qui: {url}",
    "Bewegung im Fenster":
        "Movimento nella finestra",
    "Für die kleinen Bilder der Einführung und das Einblenden der Suche. Bei „Aus“ steht alles still.":
        "Per le piccole immagini dell'introduzione e la comparsa della ricerca. Con «Disattivato» resta tutto fermo.",
    "Wie Windows":
        "Come Windows",
    "An":
        "Attivo",
    # FSC-0094: the last page of the setup and the overview's one card
    "Weiteres einrichten":
        "Configura altro",
    "Alles hier ist freiwillig und geht auch später.":
        "Qui è tutto facoltativo e si può fare anche dopo.",
    "Für genaue Kills, Escapes und Bloodpoints. Eine Anleitung führt dich hin.":
        "Per uccisioni, fughe e bloodpoint esatti. Una guida ti accompagna.",
    "Anleitung öffnen …":
        "Apri la guida …",
    "Öffnet die Anleitung für die Match-Daten.":
        "Apre la guida per i dati partita.",
    "Jede Runde von selbst aufnehmen, mit OBS oder mit Fog Scout allein.":
        "Registra ogni partita da solo, con OBS o solo con Fog Scout.",
    "Auswählen …":
        "Scegli …",
    "Zu den Einstellungen für Aufnahmen: womit, wohin und wie viel.":
        "Alle impostazioni delle registrazioni: con cosa, dove e quanto.",
    "Mit OBS verbinden …":
        "Collega a OBS …",
    "Spotify, YouTube und ein KI-Dienst.":
        "Spotify, YouTube e un servizio di IA.",
    "Ansehen …":
        "Guarda …",
    "Zu den Diensten in den Einstellungen.":
        "Ai servizi nelle impostazioni.",
    "In welchen Regionen DBD nach Matches sucht. Nur dafür fragt Windows nach Administratorrechten.":
        "In quali regioni DBD cerca le partite. Solo per questo Windows chiede i diritti di amministratore.",
    "Regionen wählen …":
        "Scegli le regioni …",
    "Öffnet die Seite Server.":
        "Apre la pagina Server.",
    "Genaue Kills und Escapes":
        "Uccisioni e fughe esatte",
    "Die Zahlen kommen von der Stats-Seite. Eine Anleitung führt dich Schritt für Schritt hin, das dauert ein paar Minuten.":
        "I numeri vengono dalla pagina delle statistiche. Una guida ti accompagna passo per passo, ci vogliono pochi minuti.",
    "Jetzt einrichten":
        "Configura ora",
    "Nicht mehr zeigen":
        "Non mostrare più",
    "Der Hinweis kommt nicht wieder. Die Anleitung findest du unter „Hilfe“.":
        "Il suggerimento non torna più. Trovi la guida sotto «Aiuto».",
    "Der Hinweis kommt nicht wieder. Die Einführung findest du unter „Hilfe“.":
        "Il suggerimento non torna più. Trovi l'introduzione sotto «Aiuto».",
    "Einführung fortsetzen?":
        "Continuare l'introduzione?",
    "Es geht dort weiter, wo du aufgehört hast.":
        "Riprende da dove ti eri fermato.",
    "Weitermachen":
        "Riprendi",
    "Zeigt die nächste Station der Einführung.":
        "Mostra la prossima tappa dell'introduzione.",
    "Neu: kurze Einführung":
        "Novità: breve introduzione",
    "In rund zwei Minuten durch das Wichtigste. An deinen Einstellungen ändert sich nichts.":
        "Le cose più importanti in circa due minuti. Le tue impostazioni non cambiano.",
    "Zeigen":
        "Mostra",
    "Startet die Einführung.":
        "Avvia l'introduzione.",
    "Zieh es, wohin du willst":
        "Trascinalo dove vuoi",
    "Klick auf „Anordnen“, dann ziehst du die Elemente hier in der Vorschau oder direkt im Spiel. Die Pfeiltasten rücken das gewählte Element genau zurecht.":
        "Fai clic su «Disponi», poi trascina gli elementi qui nell'anteprima o direttamente nel gioco. Le frecce spostano con precisione l'elemento scelto.",
    "Schneller Platz, passende Grösse":
        "Posto rapido, dimensione giusta",
    "Unter „Schnellposition“ setzt ein Klick das gewählte Element an seinen Platz. Grösse und Deckkraft stellst du gleich dort ein.":
        "In «Posto rapido» basta un clic per mettere l'elemento scelto al suo posto. Lì regoli anche dimensione e opacità.",
    "Jedes Element, wie du es magst":
        "Ogni elemento come piace a te",
    "Wähl oben ein Element, dann stehen seine eigenen Einstellungen hier. Bei den Systemwerten zum Beispiel, welche Zeilen du siehst.":
        "Scegli un elemento in alto e qui compaiono le sue impostazioni. Per i valori di sistema, ad esempio, quali righe vedi.",
    "Alles auf einmal, ohne Risiko":
        "Tutto in una volta, senza rischi",
    "Eine Vorlage ordnet alle Elemente neu an. Gefällt es dir nicht, holt „Rückgängig“ den alten Stand zurück.":
        "Una preimpostazione ridispone tutti gli elementi. Se non ti piace, «Annulla modifica» riporta tutto com'era.",
    "Schnell zur richtigen Karte":
        "Subito alla mappa giusta",
    "Ein paar Buchstaben genügen, Enter zeigt den ersten Treffer im Spiel. Daneben siehst du nur deine Favoriten, die zuletzt gespielten Maps oder einen Realm.":
        "Bastano poche lettere, Invio mostra il primo risultato nel gioco. Accanto puoi vedere solo le preferite, le ultime mappe giocate o un realm.",
    "Deine Notiz spielt mit":
        "La tua nota gioca con te",
    "Öffne eine Map und schreib auf, was du dir merken willst. In der nächsten Runde dort steht es im Spiel unter der Karte.":
        "Apri una mappa e scrivi ciò che vuoi ricordare. Nel prossimo round lì lo trovi nel gioco, sotto la mappa.",
    "Karten nach deinem Geschmack":
        "Mappe secondo i tuoi gusti",
    "Hier wählst du den Stil aller Karten. Mit „Kartenbild hinzufügen …“ unten auf der Seite nimmst du dein eigenes Bild.":
        "Qui scegli lo stile di tutte le mappe. Con «Aggiungi immagine mappa …» in fondo alla pagina usi un'immagine tua.",
    "Nach der ersten Runde geht es los":
        "Si parte dopo il primo round",
    "Dann siehst du hier auf einen Blick, wie es läuft. „Details“ öffnet jeweils mehr dazu.":
        "Allora qui vedi a colpo d'occhio come va. «Dettagli» apre di più su ogni parte.",
    "Vom Überblick ins Detail":
        "Dalla panoramica ai dettagli",
    "„Details“ öffnet mehr zu einem Diagramm, „Übersicht“ bringt dich zurück. Ein Klick auf eine Map oder einen Killer zeigt nur diese Runden.":
        "«Dettagli» apre di più su un grafico, «Panoramica» ti riporta indietro. Un clic su una mappa o un killer mostra solo quei round.",
    "Nur die Runden, die du meinst":
        "Solo i round che ti interessano",
    "Zeitraum und Rolle wählst du direkt. „Filter“ hat noch mehr, zum Beispiel Killer, Map und Region.":
        "Periodo e ruolo li scegli subito. «Filtri» offre di più, ad esempio killer, mappa e regione.",
    "Deine Rekorde":
        "I tuoi record",
    "Unter „Rekorde“ stehen deine längsten Serien, deine beste Woche und deine längste Runde.":
        "In «Record» trovi le tue serie più lunghe, la settimana migliore e il round più lungo.",
    "Noch mehr mit Match-Daten":
        "Ancora di più con i dati partita",
    "Damit siehst du auch Perks und Bloodpoints. „Hilfe“ → „Match-Daten einrichten“ führt dich Schritt für Schritt durch.":
        "Così vedi anche perk e Punti Sangue. «Aiuto» → «Configura i dati partita» ti guida passo dopo passo.",
    "„{page}“ kurz vorstellen?":
        "Una breve presentazione di «{page}»?",
    "Das Wichtigste dieser Seite in einer Minute. Später findest du das auch unter „Hilfe“.":
        "Il più importante di questa pagina in un minuto. Lo trovi anche dopo in «Aiuto».",
    "Nicht jetzt":
        "Non ora",
    "Nie mehr fragen":
        "Non chiedere più",
    "Fragt auf dieser Seite nicht noch einmal. Unter „Hilfe“ findest du die Einführung.":
        "Non lo chiede più in questa pagina. Trovi l'introduzione in «Aiuto».",
    "Fragt auf keiner Seite mehr. Unter „Hilfe“ findest du alle Einführungen.":
        "Non lo chiede più in nessuna pagina. Trovi tutte le introduzioni in «Aiuto».",
    "Einführung: {page}":
        "Introduzione: {page}",
    "Stellt die Seite „{page}“ kurz vor.":
        "Presenta in breve la pagina «{page}».",
    "Schneiden auf der Zeitleiste":
        "Tagliare sulla timeline",
    "Zieh am Anfang oder Ende eines Clips, um ihn zu kürzen. „Teilen“ trennt ihn am Abspielkopf, „Löschen“ entfernt den markierten Clip.":
        "Trascina l'inizio o la fine di una clip per accorciarla. «Dividi» la taglia alla testina, «Elimina» rimuove la clip selezionata.",
    "Klick ins Bild":
        "Fai clic sull'immagine",
    "Ein Klick auf eine freie Stelle öffnet ein Menü. Zensurkasten, Text, Pfeil oder Rahmen landen genau dort.":
        "Un clic su un punto libero apre un menu. Riquadro di censura, testo, freccia o riquadro finiscono proprio lì.",
    "Abspielen, Anfang und Ende":
        "Riproduzione, inizio e fine",
    "Die Leertaste spielt ab und hält an. Rechts daneben legst du fest, wo der Clip beginnt und wo er endet, und siehst dir den ganzen Schnitt an.":
        "La barra spaziatrice riproduce e mette in pausa. Accanto stabilisci dove inizia e dove finisce la clip, e guardi l'intero montaggio.",
    "Alles Weitere unter „Mehr“":
        "Tutto il resto in «Altro»",
    "In der Spalte rechts hast du „Zensieren“, „Text & Zoom“ und „Ton“. Alles Übrige findest du unter „Mehr“, am schnellsten mit der Suche (Strg+F).":
        "Nella colonna a destra trovi «Censura», «Testo e zoom» e «Suono». Tutto il resto è in «Altro», più in fretta con la ricerca (Ctrl+F).",
    "Fertig? Dann exportieren":
        "Finito? Allora esporta",
    "Wähl, wofür der Clip ist, zum Beispiel Discord oder YouTube. Fog Scout macht daraus das passende Video. „Speichern“ sichert nur das Projekt zum Weiterarbeiten.":
        "Scegli a cosa serve la clip, per esempio Discord o YouTube. Fog Scout ne crea il video adatto. «Salva» conserva solo il progetto per continuare più tardi.",
    "Stellt den Editor in einer Minute vor.":
        "Presenta l'editor in un minuto.",
    "Das Wichtigste in einer Minute. Später findest du das auch unter „Tastenkürzel“ (Taste ?).":
        "Il più importante in un minuto. Lo trovi anche dopo in «Scorciatoie da tastiera» (tasto ?).",
    "Fragt im Editor nicht noch einmal. Unter „Tastenkürzel“ (Taste ?) findest du die Einführung.":
        "Non lo chiede più nell'editor. Trovi l'introduzione in «Scorciatoie da tastiera» (tasto ?).",
    "Fragt nirgends mehr. Diese Einführung findest du unter „Tastenkürzel“ (Taste ?), alle anderen im Hauptfenster unter „Hilfe“.":
        "Non lo chiede più da nessuna parte. Trovi questa introduzione in «Scorciatoie da tastiera» (tasto ?), tutte le altre nella finestra principale in «Aiuto».",
    # FSC-0100: Fog Scout's own profile and scene collection in OBS
    "Einrichtung in OBS":
        "Configurazione in OBS",
    "Einrichtung in OBS:":
        "Configurazione in OBS:",
    "Meine Einrichtung behalten":
        "Mantieni la mia configurazione",
    "Eigenes Profil anlegen":
        "Crea un profilo separato",
    "Meine behalten":
        "Mantieni la mia",
    "Eigenes Profil":
        "Profilo separato",
    "Zurück zu meiner OBS-Einrichtung":
        "Torna alla mia configurazione di OBS",
    "Mit eigenem Profil bleiben deine Szenen und Einstellungen unberührt. Aufgenommen wird dann das Fenster von DBD: Stelle DBD auf „Fenster-Vollbild“, im echten Vollbild geht es nicht.":
        "Con un profilo separato le tue scene e impostazioni restano intatte. Viene registrata la finestra di DBD: imposta DBD su «Schermo intero in finestra», lo schermo intero esclusivo non funziona.",
    "Gilt mit dem nächsten Klick auf „OBS einrichten“. Das eigene Profil „Fog Scout“ hat eine eigene Szenensammlung. OBS wechselt mit DBD dorthin und danach zurück, nie während einer Aufnahme oder eines Streams.":
        "Vale dal prossimo clic su «Configura OBS». Il profilo separato «Fog Scout» ha una propria raccolta di scene. OBS vi passa quando parte DBD e poi torna indietro, mai durante una registrazione o una diretta.",
    "OBS nutzt wieder das Profil und die Szenensammlung von vorher. Das Profil „Fog Scout“ bleibt in OBS liegen, löschen kannst du es dort.":
        "OBS usa di nuovo il profilo e la raccolta di scene di prima. Il profilo «Fog Scout» resta in OBS, dove puoi eliminarlo.",
    "Richte das eigene Profil in OBS ein …":
        "Configuro il profilo separato in OBS …",
    "Das Profil „Fog Scout“ ist eingerichtet. OBS wechselt dorthin, wenn DBD startet, und danach zurück.":
        "Il profilo «Fog Scout» è pronto. OBS vi passa quando parte DBD e poi torna indietro.",
    "OBS nutzt gerade das Profil „Fog Scout“ und wechselt nach DBD zurück.":
        "OBS sta usando il profilo «Fog Scout» e torna indietro dopo DBD.",
    "Fog Scout hat OBS geöffnet": "Fog Scout ha aperto OBS",
    "Deine Runden werden aufgenommen.": "I tuoi round vengono registrati.",
    "OBS nutzt das Profil „Fog Scout“.":
        "OBS usa il profilo «Fog Scout».",
    "OBS nimmt gerade auf, streamt oder hält die letzten Sekunden bereit. Fog Scout wechselt das Profil dann nicht. Klicke danach noch einmal auf „OBS einrichten“.":
        "OBS sta registrando, trasmettendo o tenendo pronti gli ultimi secondi. In questo caso Fog Scout non cambia profilo. Dopo fai di nuovo clic su «Configura OBS».",
    "Du hast in OBS selbst gewechselt, dabei bleibt es. „OBS einrichten“ schaltet das eigene Profil wieder ein.":
        "Hai cambiato direttamente in OBS e resta così. «Configura OBS» riattiva il profilo separato.",
    "Dein früheres Profil oder deine Szenensammlung gibt es in OBS nicht mehr. Bitte wähle in OBS selbst.":
        "Il tuo profilo o la tua raccolta di scene di prima non esiste più in OBS. Scegli tu direttamente in OBS.",
    "Das Profil „Fog Scout“ gibt es in OBS nicht mehr. „OBS einrichten“ legt es neu an.":
        "Il profilo «Fog Scout» non esiste più in OBS. «Configura OBS» lo ricrea.",
    "Das eigene Profil liess sich nicht einrichten. Deine Einrichtung in OBS ist unverändert.":
        "Non è stato possibile configurare il profilo separato. La tua configurazione in OBS è invariata.",
    "Fog Scout kann sich deine Einrichtung nicht merken, darum bleibt OBS, wie es ist.":
        "Fog Scout non riesce a memorizzare la tua configurazione, quindi OBS resta com'è.",
    "OBS ist nicht erreichbar. Öffne OBS und klicke noch einmal auf „OBS einrichten“.":
        "OBS non è raggiungibile. Apri OBS e fai di nuovo clic su «Configura OBS».",
    "OBS nutzt wieder deine Einrichtung. Das Profil „Fog Scout“ bleibt in OBS liegen.":
        "OBS usa di nuovo la tua configurazione. Il profilo «Fog Scout» resta in OBS.",
    "In OBS läuft noch der Wiederholungspuffer. Bitte beende ihn in OBS, dann wechselt OBS zurück zu deiner Einrichtung.":
        "In OBS è ancora attivo il buffer di replay. Fermalo in OBS, poi OBS torna alla tua configurazione.",
    "Die Quelle „{name}“ ist keine Fensteraufnahme. Benenne sie in OBS um, dann legt Fog Scout eine neue an.":
        "La sorgente «{name}» non è una cattura della finestra. Rinominala in OBS, poi Fog Scout ne crea una nuova.",
    "OBS wechselt zurück zu deiner Einrichtung, sobald es nichts mehr aufnimmt und erreichbar ist.":
        "OBS torna alla tua configurazione appena non registra più ed è raggiungibile.",
    "Das eigene Profil gibt es nur, wenn OBS aufnimmt. Wähle zuerst „Aufnehmen mit: OBS“.":
        "Il profilo separato esiste solo quando registra OBS. Scegli prima «Registra con: OBS».",
    # FSC-0100: OBS is somewhere else while ours is chosen
    "OBS ist nicht im Profil „Fog Scout“. „OBS einrichten“ schaltet es wieder ein.":
        "OBS non è nel profilo «Fog Scout». «Configura OBS» lo riattiva.",
    "Aufgenommen wird, was du in OBS selbst eingerichtet hast.":
        "Viene registrato ciò che hai impostato tu in OBS.",
    # FSC-0100: Fog Scout opens OBS itself
    "Ändert in den Einstellungen von OBS nur eines: Der WebSocket-Server geht an. OBS muss dafür einmal geschlossen sein. Danach öffnet Fog Scout OBS und verbindet sich.":
        "Cambia una sola cosa nelle impostazioni di OBS: il server WebSocket si attiva. Per farlo OBS deve essere chiuso una volta. Poi Fog Scout apre OBS e si collega.",
    # FSC-0100: the guided set-up and its trial recording
    "Auf diesem Port antwortet nicht OBS. Klicke auf „OBS einrichten“ oder trage den Port von Hand ein.":
        "Su questa porta non risponde OBS. Clicca su «Configura OBS» o inserisci la porta a mano.",
    "Aus der Probe ist eine richtige Aufnahme geworden, sie läuft weiter.":
        "La prova è diventata una vera registrazione, che continua.",
    "Benutzt du OBS auch für anderes? Mit eigenem Profil bleiben deine Szenen und Einstellungen unberührt.":
        "Usi OBS anche per altro? Con un profilo separato le tue scene e impostazioni restano intatte.",
    "Das Aufnahme-Laufwerk ist fast voll. Schaffe Platz oder wähle einen anderen Ordner.":
        "L'unità delle registrazioni è quasi piena. Libera spazio o scegli un'altra cartella.",
    "Das Passwort passt nicht zu OBS. Klicke auf „OBS einrichten“ oder trage es von Hand ein.":
        "La password non corrisponde a quella di OBS. Clicca su «Configura OBS» o inseriscila a mano.",
    "Der Aufnahmeordner ist nicht erreichbar. Schliesse die Platte an oder wähle einen anderen Ordner.":
        "La cartella delle registrazioni non è raggiungibile. Collega l'unità o scegli un'altra cartella.",
    "Der Ton liess sich in OBS nicht einstellen. Darum hat Fog Scout nichts aufgenommen.":
        "Non è stato possibile impostare l'audio in OBS. Per questo Fog Scout non ha registrato nulla.",
    "Der Wiederholungspuffer von OBS läuft, und eine Probe könnte ihn stören. Fog Scout prüft stattdessen die Datei deiner nächsten Runde.":
        "Il buffer di replay di OBS è attivo e una prova potrebbe disturbarlo. Fog Scout controlla invece il file del tuo prossimo round.",
    "Die Einrichtung läuft noch. Klicke danach noch einmal.":
        "La configurazione è ancora in corso. Clicca di nuovo dopo.",
    "Die Probe ging nicht. Mehr dazu steht im Log.":
        "La prova non è riuscita. Maggiori dettagli nel log.",
    "Die Probe ist leer oder nicht lesbar. Wähle in OBS unter „Einstellungen → Ausgabe“ einen anderen Encoder.":
        "La prova è vuota o illeggibile. Scegli un altro encoder in OBS in «Impostazioni → Uscita».",
    "Die Probe ist schwarz. Stelle DBD auf „Fenster-Vollbild“ und klicke noch einmal.":
        "La prova è nera. Imposta DBD su «Schermo intero in finestra» e clicca di nuovo.",
    "Die Probe war schon zu Ende, und OBS nimmt inzwischen etwas anderes auf. Ihre Datei bleibt liegen.":
        "La prova era già finita e nel frattempo OBS sta registrando altro. Il suo file resta dov'è.",
    "Die Probe wurde unterbrochen. Klicke noch einmal.":
        "La prova è stata interrotta. Clicca di nuovo.",
    "Die Probeaufnahme läuft …":
        "La registrazione di prova è in corso …",
    "Die Probedatei bleibt liegen: {file}":
        "Il file di prova resta dov'è: {file}",
    "Discord und dein Mikrofon kommen nur mit drauf, wenn du sie hier einschaltest. Alle im Gespräch müssen mit der Aufnahme einverstanden sein.":
        "Discord e il tuo microfono vengono registrati solo se li attivi qui. Tutti i partecipanti alla conversazione devono acconsentire alla registrazione.",
    "Ein Fenster führt durch alles: Ordner, Ton, Verbindung und eine Probeaufnahme.":
        "Una finestra ti guida in tutto: cartella, audio, connessione e una registrazione di prova.",
    "Es läuft gerade eine Aufnahme. Klicke danach noch einmal.":
        "È in corso una registrazione. Clicca di nuovo dopo.",
    "Fertig. OBS nimmt auf, Bild und Tonspuren sind da.":
        "Fatto. OBS registra, l'immagine e le tracce audio ci sono.",
    "Fertig. OBS nimmt auf. Bild und Spielton werden beim nächsten Start von DBD geprüft.":
        "Fatto. OBS registra. L'immagine e l'audio del gioco vengono controllati al prossimo avvio di DBD.",
    "Fog Scout nimmt gerade ohne OBS auf. Wähle zuerst „Aufnehmen mit: OBS“.":
        "Fog Scout è impostato per registrare senza OBS. Scegli prima «Registra con: OBS».",
    "Fog Scout prüft die Probe …":
        "Fog Scout sta controllando la prova …",
    "In den Aufnahmeordner lässt sich nichts schreiben. Wähle einen anderen Ordner.":
        "Non è possibile scrivere nella cartella delle registrazioni. Scegli un'altra cartella.",
    "In der Probe fehlt Ton: {got} von {want} Tonspuren sind da. Prüfe in OBS die Audiospuren unter „Einstellungen → Ausgabe“.":
        "Nella prova manca dell'audio: ci sono {got} tracce audio su {want}. Controlla le tracce audio in OBS in «Impostazioni → Uscita».",
    "Klicke zuerst auf „OBS einrichten“, damit das eigene Profil angelegt wird.":
        "Clicca prima su «Configura OBS» per creare il profilo separato.",
    "Nur wenn das nicht geht, von Hand: In OBS „Werkzeuge → WebSocket-Servereinstellungen“ den Server aktivieren, Port und Passwort hier eintragen und testen.":
        "Solo se non funziona, a mano: in OBS attiva il server in «Strumenti → Impostazioni server WebSocket», inserisci qui porta e password e prova.",
    "OBS antwortet nicht mehr. Fog Scout stoppt die Probe, sobald es wieder geht. Läuft sie in OBS noch, kannst du sie auch dort stoppen.":
        "OBS non risponde più. Fog Scout ferma la prova appena torna possibile. Se in OBS è ancora in corso, puoi fermarla anche lì.",
    "In deinem OBS gibt es eigene Tonquellen, die deine Stimme oder Discord aufnehmen können: {names}. Fog Scout schaltet sie nicht stumm, auch in deinen Runden nicht. Ist das in Ordnung, klicke noch einmal.":
        "Nel tuo OBS ci sono sorgenti audio tue che possono registrare la tua voce o Discord: {names}. Fog Scout non le silenzia, nemmeno nelle tue partite. Se va bene, clicca di nuovo.",
    "Mit eigenem Profil sind sie nie dabei.":
        "Con il profilo separato non sono mai incluse.",
    "OBS ist nicht erreichbar. Öffne OBS und klicke noch einmal.":
        "OBS non è raggiungibile. Apri OBS e clicca di nuovo.",
    "OBS nimmt auf, Fog Scout startet und stoppt je Runde.\nUnter „Verbindungen → OBS → Einrichten“ führt dich ein Fenster durch alles und macht am Ende eine Probeaufnahme.\nEmpfohlen: Format MKV oder Hybrid-MP4, Fenster- statt Spielaufnahme.":
        "OBS registra, Fog Scout avvia e ferma a ogni round.\nIn «Connessioni → OBS → Configura» una finestra ti guida in tutto e alla fine fa una registrazione di prova.\nConsigliato: formato MKV o MP4 ibrido, cattura finestra invece di cattura gioco.",
    "OBS nimmt auf. Prüfen lässt sich die Probe nicht, weil ffmpeg fehlt.":
        "OBS registra. La prova non può essere controllata perché manca ffmpeg.",
    "OBS nimmt gerade selbst auf. Beende das in OBS und klicke noch einmal.":
        "OBS sta già registrando per conto suo. Ferma la registrazione in OBS e clicca di nuovo.",
    "OBS nimmt höchstens fünf Sekunden auf. Fog Scout prüft die Datei und löscht sie wieder.":
        "OBS registra per cinque secondi al massimo. Fog Scout controlla il file e poi lo elimina.",
    "OBS nimmt in einen anderen Ordner auf. Stelle in OBS unter „Einstellungen → Ausgabe“ deinen Aufnahmeordner ein.":
        "OBS registra in un'altra cartella. Imposta la tua cartella delle registrazioni in OBS in «Impostazioni → Uscita».",
    "OBS startet die Aufnahme nicht, meistens wegen des Encoders. Wähle in OBS unter „Einstellungen → Ausgabe“ einen anderen.":
        "OBS non avvia la registrazione, di solito per via dell'encoder. Scegline un altro in OBS in «Impostazioni → Uscita».",
    "OBS streamt gerade oder nutzt die virtuelle Kamera. Klicke danach noch einmal.":
        "OBS sta trasmettendo o usa la fotocamera virtuale. Clicca di nuovo dopo.",
    "Probe aufnehmen":
        "Registra una prova",
    "Schalte die Aufnahme ein und wähle, wohin die Videos kommen.":
        "Attiva la registrazione e scegli dove salvare i video.",
    "Während einer Runde gibt es keine Probeaufnahme.":
        "Durante un round non si fanno registrazioni di prova.",
    "„Ton in OBS einstellen“ ist aus: Die Probe nimmt auf, was du in OBS selbst eingestellt hast, vielleicht auch dein Mikrofon.":
        "«Imposta l'audio in OBS» è disattivato: la prova registra ciò che hai impostato tu in OBS, forse anche il tuo microfono.",
    # FSC-0094: the chapter of the recordings
    "OBS oder Fog Scout nimmt auf":
        "Registra OBS o Fog Scout",
    "OBS bietet mehr Auswahl, Fog Scout braucht kein zweites Programm. Wählen kannst du unter Einstellungen → Aufnahmen. Nimmst du Stimmen auf, etwa über Discord oder dein Mikrofon, müssen alle im Gespräch einverstanden sein.":
        "OBS offre più scelta, Fog Scout non richiede un secondo programma. Scegli in Impostazioni → Registrazioni. Se registri delle voci, per esempio da Discord o dal microfono, tutti nella conversazione devono essere d'accordo.",
    "Jede Runde zum Nachschauen":
        "Ogni round da rivedere",
    "Ein Klick auf eine Runde öffnet sie gleich hier im Player. Filter und Sortierung helfen dir beim Suchen, und du wechselst zwischen Kacheln und Liste.":
        "Un clic su un round lo apre nel lettore, proprio qui. Filtri e ordinamento ti aiutano a cercare, e puoi passare dai riquadri all'elenco.",
    "Hier landen deine Clips":
        "Qui arrivano le tue clip",
    "Was du mit {key} speicherst, kommt in den Reiter „Clips“, genau wie die Clips aus dem Editor. Wie viele Sekunden es sind, stellst du unter Einstellungen → Aufnahmen ein.":
        "Ciò che salvi con {key} va nella scheda «Clip», come le clip dell'editor. Quanti secondi sono, lo imposti in Impostazioni → Registrazioni.",
    "Alle deine Clips kommen in den Reiter „Clips“, auch die aus dem Editor. Eine Taste, die gleich die letzten Sekunden speichert, wählst du unter Einstellungen → Hotkeys.":
        "Tutte le tue clip vanno nella scheda «Clip», anche quelle dell'editor. Il tasto che salva subito gli ultimi secondi si sceglie in Impostazioni → Hotkey.",
    "Behalten, was dir wichtig ist":
        "Conserva ciò che conta per te",
    "Wird der Platz knapp, löscht Fog Scout alte Runden. Mit dem Stern im Player („Behalten“) bleibt eine Runde trotzdem da. Wie viel Platz es sein darf, stellst du unter Einstellungen → Aufnahmen ein.":
        "Quando lo spazio scarseggia, Fog Scout elimina i round vecchi. Con la stella nel lettore («Conserva») un round resta comunque. Quanto spazio usare, lo imposti in Impostazioni → Registrazioni.",
    # FSC-0135: an introduction for every page
    "Welche Map läuft gerade?":
        "Quale mappa è in corso?",
    "Das steht immer ganz oben. Hat die Erkennung einmal nicht geklappt, hilft „Scannen“. Mit „Map wählen …“ nimmst du sie selbst.":
        "È sempre in cima. Se il riconoscimento non è riuscito, aiuta «Scansiona». Con «Scegli mappa …» la scegli tu.",
    "Ist alles bereit?":
        "È tutto pronto?",
    "Erkennung, Aufnahme, PC und Server findest du hier zusammen. Klappt etwas nicht, siehst du es hier zuerst.":
        "Riconoscimento, registrazione, PC e server sono qui insieme. Se qualcosa non va, lo vedi prima qui.",
    "Schnell ein und aus":
        "Accendi e spegni in fretta",
    "Hier schaltest du das Wichtigste direkt um, ohne in den Einstellungen zu suchen.":
        "Qui attivi e disattivi le cose più importanti, senza cercarle nelle impostazioni.",
    "Dein Tag auf einen Blick":
        "La tua giornata in breve",
    "Hier zählt Fog Scout deine Runden von heute. Darunter stehen die letzten Runden und die Werte deines PCs.":
        "Qui Fog Scout conta le tue partite di oggi. Sotto trovi le ultime partite e i valori del tuo PC.",
    "Wer hält länger durch?":
        "Chi resiste di più?",
    "Erklärung":
        "Spiegazione",
    "Schalte zuerst ganz oben „Im Spiel“ ein. „Chase starten“ startet die Uhr, nach dem Down drückst du „Seite wechseln“. Die längere Chase bekommt den Punkt.":
        "Prima attiva «Nel gioco» in cima. «Avvia chase» fa partire il cronometro, dopo l’atterramento premi «Cambia lato». La chase più lunga prende il punto.",
    "Im Spiel mit Tasten":
        "Con i tasti, nel gioco",
    "Klick auf das kleine Feld im Knopf und drück deine Taste. So bedienst du die Uhr, ohne DBD zu verlassen.":
        "Fai clic sul piccolo campo nel pulsante e premi il tuo tasto. Così usi il cronometro senza lasciare DBD.",
    "Die Tafel im Spiel":
        "Il tabellone nel gioco",
    "Der Schalter „Im Spiel“ ganz oben schaltet sie ein. Platz, Grösse und Deckkraft wählst du hier.":
        "L’interruttore «Nel gioco» in cima lo attiva. Posizione, dimensione e opacità le scegli qui.",
    "Vier Timer, deine Wahl":
        "Quattro timer a tua scelta",
    "Klick auf einen Namen und wähl, was er zählt: den Unhook-Schutz, einen Perk oder deine eigene Zeit.":
        "Fai clic su un nome e scegli che cosa conta: la protezione dopo lo sgancio, un perk o un tempo tuo.",
    "Ein Tastendruck genügt":
        "Basta premere un tasto",
    "Klick auf das kleine Feld rechts und drück deine Taste. Ist ganz oben „Im Spiel“ an, startet sie den Timer.":
        "Fai clic sul piccolo campo a destra e premi il tuo tasto. Se in cima «Nel gioco» è attivo, fa partire il timer.",
    "Manches geht von selbst":
        "Qualcosa va da sé",
    "Auf Wunsch startet der Unhook-Timer, sobald jemand vom Haken kommt. Als Killer kannst du auch die Hook-Stufen zeigen lassen.":
        "Se vuoi, il timer parte appena qualcuno viene sganciato. Da killer puoi far mostrare anche le fasi di gancio.",
    "Die Timer im Spiel":
        "I timer nel gioco",
    "Der Schalter „Im Spiel“ ganz oben schaltet sie ein. Platz, Aussehen und Grösse wählst du hier.":
        "L’interruttore «Nel gioco» in cima li attiva. Posizione, aspetto e dimensione li scegli qui.",
    "Stell ein Team zusammen":
        "Componi una squadra",
    "Klick auf einen Platz und wähl darunter einen Perk, ein Doppelklick setzt ihn ein. Mit einem Rechtsklick kopierst du ihn oder nimmst ihn heraus.":
        "Fai clic su un posto e scegli un perk qui sotto, un doppio clic lo inserisce. Con il tasto destro lo copi o lo togli.",
    "Wer repariert mit wem?":
        "Chi ripara con chi?",
    "Ein Klick auf den Buchstaben neben „Survivor“ teilt das Team auf. Gleicher Buchstabe heisst gleicher Generator.":
        "Un clic sulla lettera accanto a «Sopravvissuto» divide la squadra. Stessa lettera vuol dire stesso generatore.",
    "Die Perks sind danach sortiert, wie viel sie an deinem Ergebnis ändern. Darüber wählst du, worum es geht, zum Beispiel Heilen.":
        "I perk sono ordinati in base a quanto cambiano il risultato. Sopra scegli di che cosa si tratta, per esempio le cure.",
    "Das Ergebnis":
        "Il risultato",
    "Die grosse Zahl rechnet bei jeder Änderung mit. „Vergleich merken“ hält den Stand fest, und du siehst den Unterschied.":
        "Il numero grande segue ogni modifica. «Tieni per il confronto» fissa lo stato attuale, e vedi la differenza.",
    "Gute Builds behalten":
        "Conserva le build riuscite",
    "„Build speichern“ hebt alles auf, „Meine Builds“ holt es zurück.":
        "«Salva build» mette tutto da parte, «Le mie build» lo riporta.",
    "Wo soll DBD suchen?":
        "Dove deve cercare DBD?",
    "Auf jeder Kachel steht dein Ping. Klick die Regionen an, in denen du spielen willst. Je weniger es sind, desto länger kann die Suche dauern.":
        "Su ogni riquadro c’è il tuo ping. Fai clic sulle regioni in cui vuoi giocare. Meno sono, più può durare la ricerca.",
    "Erst anwenden, dann gilt es":
        "Vale solo dopo averla applicata",
    "Windows fragt dabei nach deiner Zustimmung. Starte DBD danach neu, damit es die Auswahl übernimmt.":
        "Windows ti chiede il consenso. Poi riavvia DBD perché usi la selezione.",
    "Alles wieder wie vorher":
        "Tutto come prima",
    "„Alles freigeben“ nimmt die Auswahl zurück. Dann sucht DBD wieder in allen Regionen.":
        "«Consenti tutte» annulla la selezione. Poi DBD cerca di nuovo in tutte le regioni.",
    "Nach Themen geordnet":
        "Ordinate per argomento",
    "Wähl hier einen Bereich. Ist genug Platz, steht gleich daneben, was eingestellt ist.":
        "Scegli qui una sezione. Se c’è abbastanza spazio, accanto vedi subito che cosa è impostato.",
    "Ein Wort genügt":
        "Basta una parola",
    "Tipp ein, was du suchst, und nur die passenden Zeilen bleiben stehen. Der Knopf daneben zeigt, was du geändert hast.":
        "Scrivi che cosa cerchi e restano solo le righe giuste. Il pulsante accanto mostra che cosa hai modificato.",
    "Was hast du geändert?":
        "Che cosa hai modificato?",
    "Dieser Knopf zeigt nur die Zeilen, die du anders eingestellt hast als beim ersten Start.":
        "Questo pulsante mostra solo le righe che hai impostato diversamente dal primo avvio.",
    "Damit nichts verloren geht":
        "Perché nulla vada perso",
    "„Sichern …“ legt Runden, Match-Daten, Einstellungen und eigene Karten in eine Datei, etwa für einen neuen PC. Aufnahmen und Clips sind nicht dabei.":
        "«Salva …» mette partite, dati partita, impostazioni e mappe tue in un solo file, per esempio per un nuovo PC. Registrazioni e clip non sono incluse.",
    "Was Fog Scout gemacht hat":
        "Che cosa ha fatto Fog Scout",
    "Jede Erkennung und jede Meldung steht hier mit ihrer Uhrzeit, das Neuste unten.":
        "Ogni riconoscimento e ogni messaggio sono qui con la loro ora, i più recenti in basso.",
    "Nur das, was du suchst":
        "Solo quello che cerchi",
    "Die Knöpfe zeigen nur eine Art von Zeilen, zum Beispiel Fehler. Daneben kannst du nach einem Wort suchen.":
        "I pulsanti mostrano un solo tipo di righe, per esempio gli errori. Accanto puoi cercare una parola.",
    "Etwas klappt nicht?":
        "Qualcosa non va?",
    "„Diagnose kopieren“ sammelt, was bei der Fehlersuche hilft. Füg es in deine Nachricht ein, den Weg zu uns findest du unter „Hilfe“ → „Kontakt“.":
        "«Copia diagnostica» raccoglie ciò che aiuta a trovare l’errore. Incollala nel tuo messaggio, ci trovi in «Aiuto» → «Contatti».",
    "Die anderen Seiten stellen sich kurz vor, wenn du sie das erste Mal öffnest, eine je Start.":
        "Le altre pagine si presentano in breve alla prima apertura, una per avvio.",
    "Jede Seite hat dort auch eine eigene kurze Einführung.":
        "Ogni pagina ha lì anche una breve introduzione tutta sua.",
    "Verbinden": "Connetti",
    "Was ist neu": "Novità",
    "Die Neuerungen dieser Version und der früheren.":
        "Le novità di questa versione e delle precedenti.",
    "Ausserdem": "Inoltre",
    "Frühere Versionen": "Versioni precedenti",
    "Fog Scout {version} ist installiert": "Fog Scout {version} è installato",
    "Später findest du das unter „Hilfe“.": "Più tardi lo trovi in «Aiuto».",
    # FSC-0127: the sound of our own profile in OBS
    "In OBS ist kein Mikrofon eingestellt, deine Stimme fehlt in den Aufnahmen. Wähle es in OBS unter „Einstellungen → Audio → Mikrofon-/AUX-Audio“ aus.":
        "In OBS non è impostato alcun microfono, quindi la tua voce manca nelle registrazioni. Sceglilo in OBS in «Impostazioni → Audio → Audio mic/ausiliario».",
    "„Übriger Desktop-Ton“ nimmt auch Discord auf, obwohl „Discord“ ausgeschaltet ist.":
        "«Altro audio desktop» registra anche Discord, anche se «Discord» è disattivato.",
    # FSC-0125
    "nur mit weiteren Survivorn am selben Generator": "solo con altri Sopravvissuti allo stesso generatore",
    "nach der Performance, solange sie wirkt": "dopo l'esibizione, finché dura",
    "nach einem Kick": "dopo un calcio",
    "an den drei Generatoren, die am nächsten beieinander stehen": "ai tre generatori più vicini tra loro",
    "nach einem gereinigten oder gesegneten Totem, bis zur nächsten Verletzung":
        "dopo aver purificato o benedetto un totem, fino alla prossima ferita",
    "nach einem gereinigten oder gesegneten Hex-Totem, bis zur nächsten Verletzung":
        "dopo aver purificato o benedetto un totem Hex, fino alla prossima ferita",
    "{s} s lang nach einem gemeinsam fertigen Generator": "per {s} s dopo un generatore completato insieme",
    "nur mit Great Skill Checks in Folge": "solo con prove di abilità ottime consecutive",
    "nach der Invocation im Keller": "dopo l'invocazione nel seminterrato",
    "mit allen Tokens aus Truhen": "con tutti i gettoni dalle casse",
    "mit allen Tokens aus Befreiungen": "con tutti i gettoni dai salvataggi dal gancio",
    "nur bei verfehlten Skill Checks": "solo con prove di abilità fallite",
    "nach der Performance, nur bei den anderen": "dopo l'esibizione, solo per gli altri",
    "Bedingung: {what}": "Condizione: {what}",
    "Wähle, wobei es helfen soll. Die Zahl sagt, wie viele der gewählten Perks dort wirken.":
        "Scegli in che cosa deve aiutare. Il numero dice quanti dei perk scelti hanno effetto lì.",
    "Gilt immer.": "Vale sempre.",
    "Was die Perks tun": "Che cosa fanno i perk",
    "Quellen und Regeln": "Fonti e regole",
    "Füllen": "Riempi",
    "Tauschen": "Scambia",
    "Eingesetzt ({n})": "Inseriti ({n})",
    "Getauscht": "Scambiato",
    "{new} statt {old}": "{new} al posto di {old}",
    "Alle Annahmen": "Tutte le ipotesi",
    "{name} spart am meisten: {t}.": "{name} fa risparmiare di più: {t}.",
    "{name} hilft am meisten: {t}.": "{name} aiuta di più: {t}.",
    "Keiner der gewählten Perks hilft hier.": "Nessuno dei perk scelti aiuta qui.",
    "Der Killer kostet {t}, das meiste durch {what}.": "Il killer costa {t}, soprattutto per {what}.",
    "Der Killer kostet {t}.": "Il killer costa {t}.",
    "{name} bremst am meisten: {t}.": "{name} ostacola di più: {t}.",
    "Freie Perk-Plätze beim Killer: {n}.": "Posti perk liberi del Killer: {n}.",
    "Freie Perk-Plätze bei den Survivorn: {n}.": "Posti perk liberi dei Sopravvissuti: {n}.",
    "Annahmen, die dieses Ergebnis am meisten ändern": "Ipotesi che cambiano di più questo risultato",
    "So viele Builds zählen mit.": "Contano altrettante build.",
    "Setzt die Builds zurück auf den Stand davor.": "Riporta le build a com'erano prima.",
    "Freie Plätze des Killers füllen ({n})": "Riempi i posti liberi del Killer ({n})",
    "{name} bringt hier wenig": "{name} qui serve a poco",
    "gerechnet mit {n} ({what})": "calcolato con {n} ({what})",
    "den Kick an jedem Generator": "il calcio a ogni generatore",
    "die {n} Kicks an jedem Generator": "i {n} calci a ogni generatore",
    "Ohne Wirkung auf „{area}“": "Senza effetto su «{area}»",
    "Sie wirken anderswo.": "Hanno effetto altrove.",
    "Nicht berechnet": "Non calcolati",
    "Kein Einfluss auf ein Tempo oder eine Zeit, oder ohne belegte Zahl.":
        "Nessuna influenza su una velocità o un tempo, oppure senza un numero documentato.",
    "ändert hier nichts": "qui non cambia nulla",
    "Freie Survivor-Plätze füllen ({n})": "Riempi i posti liberi dei Sopravvissuti ({n})",
    "Freie Plätze von Survivor {i} füllen ({n})": "Riempi i posti liberi del Sopravvissuto {i} ({n})",
    "{name} zählt nur halb": "{name} conta solo a metà",
    "{name} zählt nur zu {p} %": "{name} conta solo al {p} %",
    "{name} ist der grössere Bonus.": "{name} è il bonus maggiore.",
    "Setzt {new} an die Stelle von {old} bei {who}.": "Mette {new} al posto di {old}: {who}.",
    "{name} wirkt hier nicht": "{name} qui non ha effetto",
    "Öffnet den Bereich „{area}“.": "Apre l'area «{area}».",
    "zählt hier nur zu {p} %": "qui conta solo al {p} %",
    "So viele der gewählten Perks wirken hier: {n}": "Perk scelti che hanno effetto qui: {n}",
    "Mit {v}: {t} schneller": "Con {v}: {t} più veloce",
    "Mit {v}: {t} langsamer": "Con {v}: {t} più lento",
    "Gute Perks für „{area}“: {a} wird {b}.": "Buoni perk per «{area}»: {a} diventa {b}.",
    "Es wirkt bei „{area}“: {row} {b} statt {a}.": "Ha effetto su «{area}»: {row} {b} invece di {a}.",
    "Rechnet …": "Calcolo …",
    "Für diese Builds gibt es hier nichts vorzuschlagen.": "Per queste build non c'è nulla da suggerire qui.",
    "Für die freien Plätze gibt es hier keinen Perk, der hilft.": "Per i posti liberi qui non c'è nessun perk che aiuta.",
    "{who} hat keinen freien Platz mehr. Wähle einen freien Platz bei einem anderen Survivor.":
        "{who} non ha più posti liberi. Scegli un posto libero di un altro Sopravvissuto.",
    "{name} stattdessen: {a} wird {b}.": "{name} al suo posto: {a} diventa {b}.",
    "Setzt diese Perks ein:": "Inserisce questi perk:",
    "Nur was hier wirkt": "Solo ciò che ha effetto qui",
    "Öffnet unten alle Annahmen: Skill Checks, Kicks, Wege, Diminishing Returns und das Beispiel. Noch ein Klick schliesst sie.":
        "Apre sotto tutte le ipotesi: prove di abilità, calci, tragitti, rendimenti decrescenti e l'esempio. Un altro clic le chiude.",
    "Öffnet unten die Tabelle mit allen Ergebnissen, mit einem gemerkten Vergleich daneben. Noch ein Klick schliesst sie.":
        "Apre sotto la tabella con tutti i risultati, con accanto un confronto salvato. Un altro clic la chiude.",
    "Öffnet unten, was in jede Zahl eingeht: Quelle, Wert, Gewicht und Bedingung. Noch ein Klick schliesst sie.":
        "Apre sotto ciò che entra in ogni numero: fonte, valore, peso e condizione. Un altro clic lo chiude.",
    "Öffnet unten die Sätze zu den gewählten Perks, die an Generatoren wirken. Noch ein Klick schliesst sie.":
        "Apre sotto le frasi sui perk scelti che hanno effetto sui generatori. Un altro clic le chiude.",
    "Öffnet unten, welcher einzelne Perk je Seite als Nächstes am meisten bringt. Noch ein Klick schliesst es.":
        "Apre sotto quale singolo perk aiuta di più ciascuna parte come prossimo. Un altro clic lo chiude.",
    "Öffnet unten das Würfeln: ein zufälliger Killer oder zufällige Perks. Noch ein Klick schliesst es.":
        "Apre sotto l'estrazione: un Killer casuale o perk casuali. Un altro clic la chiude.",
    "Öffnet unten, woher die Werte stammen und nach welchen Regeln gerechnet wird. Noch ein Klick schliesst es.":
        "Apre sotto la provenienza dei valori e le regole del calcolo. Un altro clic lo chiude.",
    'ein gemerkter Kasten ist nicht lesbar':
        'un riquadro memorizzato non è leggibile',
    'die Bildgrösse ist nicht bekannt':
        "la dimensione dell'immagine non è nota",
    'auf den Bildern ist zu wenig zu sehen, um die Spielfläche zu finden':
        "nelle immagini si vede troppo poco per trovare l'area di gioco",
    'die Spielfläche liegt nicht in der Mitte des Bilds':
        "l'area di gioco non è al centro dell'immagine",
    'die Spielfläche ist sehr klein':
        "l'area di gioco è molto piccola",
    'ffmpeg konnte das Bild nicht lesen':
        "ffmpeg non è riuscito a leggere l'immagine",
    'ffmpeg konnte das Bild nicht verdecken':
        "ffmpeg non è riuscito a coprire l'immagine",
    'die Festplatte ist voll':
        'il disco è pieno',
    'Namen liessen sich nicht verdecken: {why}':
        'impossibile nascondere i nomi: {why}',
    'Namen liessen sich nicht verdecken: {why}. Exportiere das Video dafür im Clip-Editor mit eigenen Kästen':
        "impossibile nascondere i nomi: {why}. Esporta il video nell'editor di clip con riquadri tuoi",
    'wartet, bis DBD geschlossen ist (Namen verdecken)':
        'in attesa che DBD sia chiuso (nascondere i nomi)',
    'zu wenig Platz auf {drive} für die Kopie mit verdeckten Namen':
        'spazio insufficiente su {drive} per la copia con i nomi nascosti',
    'YouTube: bereitet den Upload vor (Namen verdecken)':
        'YouTube: prepara il caricamento (nascondere i nomi)',
    'Solange YouTube-Uploads warten, bleiben auch „Namen zensieren“ und die gemerkten Kästen so, wie sie jetzt sind.':
        'Finché ci sono caricamenti su YouTube in attesa, anche "Nascondi nomi" e i riquadri memorizzati restano come sono adesso.',
    '{a} bis {b}':
        '{a}-{b}',
    'Verdeckt hochladen':
        'Carica con nomi nascosti',
    'Runde auf YouTube hochladen':
        'Carica round su YouTube',
    'Gilt auch für YouTube-Uploads: Survivor-Liste, Name oben in der Mitte und deine Kästen.':
        'Vale anche per i caricamenti su YouTube: lista dei sopravvissuti, nome in alto al centro e i tuoi riquadri.',
    'Runden gehen mit verdeckten Namen hoch. Auf dem Ergebnisbildschirm und in der Lobby bleiben Namen lesbar.':
        'Le partite vengono caricate con i nomi nascosti. Nella schermata dei risultati e nella lobby i nomi restano leggibili.',
    '„Namen zensieren“ ist an. Vor dem Hochladen rechnet Fog Scout eine Kopie, in der die Survivor-Liste, der Name oben in der Mitte und deine Kästen verdeckt sind.\n\nDas dauert ungefähr {minutes} Minuten, nur solange DBD geschlossen ist. Die Kopie wird ungefähr {size} GB gross und nach dem Upload gelöscht.\n\nNamen auf dem Ergebnisbildschirm und in der Lobby bleiben lesbar. Schneide sie vorher weg, wenn sie nicht zu sehen sein sollen.':
        '«Nascondi nomi» è attivo. Prima del caricamento Fog Scout crea una copia in cui sono coperti la lista dei sopravvissuti, il nome in alto al centro e i tuoi riquadri.\n\nCi vogliono circa {minutes} minuti, solo mentre DBD è chiuso. La copia occupa circa {size} GB e viene eliminata dopo il caricamento.\n\nI nomi nella schermata dei risultati e nella lobby restano leggibili. Taglia prima quelle parti se non devono essere visibili.',
    # FSC-0130: a preview slower than real time
    "Nicht hochgeladen: In {file} können Namen lesbar sein. Prüfe den Clip und lade ihn selbst hoch.":
        "Non caricato: in {file} i nomi potrebbero essere leggibili. Controlla la clip e caricala tu.",
    "Die Survivor-Liste und der Name oben sind darin verdeckt.":
        "La lista dei survivor e il nome in alto sono coperti.",
    "Zu langsam für Echtzeit: Das Bild läuft langsamer und ohne Ton weiter, der Export ist davon nicht betroffen.":
        "Troppo lento per il tempo reale: l'immagine continua più lentamente e senza audio, l'esportazione non ne risente.",
    "Standard von Windows":
        "Predefinito di Windows",
    "{name} (nicht angeschlossen)":
        "{name} (non collegato)",
    "Welches Mikrofon":
        "Quale microfono",
    "Ein Wechsel gilt sofort, auch mitten in der Aufnahme.":
        "Il cambio vale subito, anche durante la registrazione.",
    "{what} (nach dem Spiel)":
        "{what} (dopo il gioco)",
    "wartet auf YouTube":
        "in attesa di YouTube",
    "lädt hoch, {pct} %":
        "caricamento, {pct}%",
    "{n} Videos warten":
        "{n} video in attesa",
    "1 Video wartet":
        "1 video in attesa",
    "Nimmt das Video aus der Warteschlange. Die Datei bleibt.":
        "Toglie il video dalla coda. Il file resta.",
    "YouTube-Einstellungen":
        "Impostazioni di YouTube",
    "ist auf YouTube, die Playlist fehlt noch":
        "è su YouTube, manca ancora la playlist",
    "wartet, bis sein Aufnahmeordner wieder gewählt ist":
        "in attesa che la sua cartella delle registrazioni venga scelta di nuovo",
    "wartet":
        "in attesa",
    "Namen werden verdeckt":
        "i nomi verranno nascosti",
    "Export läuft weiter": "L'esportazione continua",
    "Der Clip wird auch ohne das Fenster fertig: {files}": "La clip viene completata anche senza la finestra: {files}",
    "Hier stehen deine Clips und Runden, bis sie auf YouTube sind.": "Qui trovi le tue clip e partite finché non sono su YouTube.",
    "Kein Video wartet":
        "Nessun video in attesa",
    "Jetzt hochladen":
        "Carica ora",
    "kommt gleich dran":
        "tra un attimo",
    "Lädt nur dieses Video sofort hoch, auch in der Lobby und während einer Runde. Das kann deinen Ping erhöhen und etwas Leistung kosten.":
        "Carica subito solo questo video, anche nella lobby e durante una partita. Può aumentare il ping e costare un po' di prestazioni.",
    "Hält diesen Upload an, bis Lobby und Runde vorbei sind.":
        "Sospende questo caricamento finché lobby e partita non sono finite.",
    "Während einer Runde lädt Fog Scout nur hoch, was du selbst startest.":
        "Durante una partita Fog Scout carica solo ciò che avvii tu.",
    "Rechner zurückgesetzt":
        "Calcolatore reimpostato",
    "Alle Builds sind leer, die Annahmen stehen auf den Startwerten.":
        "Tutte le build sono vuote, le ipotesi sono tornate ai valori iniziali.",
    "{name} kopieren":
        "Copia {name}",
    "{name} einfügen":
        "Incolla {name}",
    "{name} eingefügt.":
        "{name}: incollato.",
    "Einfügen":
        "Incolla",
    "Ganzen Build kopieren":
        "Copia l'intera build",
    "Build von Survivor {n}":
        "build del Sopravvissuto {n}",
    "Kopiert den ganzen Build. Einzelne Perks: Rechtsklick oder Strg+C, einfügen mit Strg+V.":
        "Copia l'intera build. Singoli perk: clic destro o Ctrl+C, incolla con Ctrl+V.",
    "{name} kopiert.": "{name}: copiato.",
    "Fünf Generatoren, wie aufgeteilt": "Cinque generatori, come divisi",
    "fünf, wie aufgeteilt": "cinque, come divisi",
    "Ein Generator, allein": "Un generatore, da soli",
    "ein Generator, allein": "un generatore, da soli",
    "ein Generator, zu {n}.": "un generatore, in {n}",
    "An getrennten Generatoren: {groups}.": "A generatori separati: {groups}.",
    "Repariert mit {names}": "Ripara con {names}",
    "Generator {letter}": "Generatore {letter}",
    "Klick: wer mit wem repariert.": "Clic: chi ripara con chi.",
    "Team aufteilen: {how}": "Dividi la squadra: {how}",
    "Alle zusammen": "Tutti insieme",
    "Jeder allein": "Ognuno da solo",
    "Ohne {name} zählt {other} mehr: {a} % statt {b} %.": "Senza {name}, {other} conta di più: {a} % invece di {b} %.",
    "Reihenfolge – das Stärkste zählt ganz:": "Ordine – il più forte conta per intero:",
    "allein": "da solo",
    "Repariert allein": "Ripara da solo",
    # FSC-0132: a folder of their own for farming rounds
    "Farming-Laufwerk nicht angeschlossen.":
        "Unità per il farming non collegata.",
    "Farming: {size} frei":
        "Farming: {size} liberi",
    "Farming-Laufwerk nicht angeschlossen – Farming-Runden bleiben so lange im normalen Aufnahmeordner und werden später verschoben.":
        "Unità per il farming non collegata – nel frattempo i round di farming restano nella normale cartella registrazioni e vengono spostati più tardi.",
    "Kein Platz auf dem Farming-Laufwerk – {file} bleibt vorerst im normalen Aufnahmeordner.":
        "Spazio insufficiente sull'unità per il farming – {file} resta per ora nella normale cartella registrazioni.",
    "Kein Platz im normalen Aufnahmeordner – {file} bleibt vorerst im Farming-Ordner.":
        "Spazio insufficiente nella normale cartella registrazioni – {file} resta per ora nella cartella farming.",
    "{file} ist zu gross für das Farming-Laufwerk (FAT32: höchstens 4 GB je Datei) und bleibt, wo sie ist.":
        "{file} è troppo grande per l'unità per il farming (FAT32: al massimo 4 GB per file) e resta dov'è.",
    "{file} liess sich nicht verschieben und bleibt, wo sie ist. Fog Scout versucht es nach dem nächsten Start wieder.":
        "Impossibile spostare {file}: resta dov'è. Fog Scout riprova dopo il prossimo avvio.",
    "Farming-Runden kommen in diesen Ordner, auch auf einer anderen Festplatte. Nach der Runde kopiert Fog Scout sie dorthin, prüft die Kopie und löscht erst dann das Original. Farming-Runden von vorher bleiben, wo sie sind. Gemerkt wird das Laufwerk, nicht der Buchstabe.":
        "I round di farming vanno in questa cartella, anche su un altro disco. Dopo il round Fog Scout li copia lì, controlla la copia e solo allora elimina l'originale. I round di farming di prima restano dove sono. Viene ricordata l'unità, non la lettera.",
    "Ordner für Farming-Runden wählen …":
        "Scegli la cartella per i round di farming …",
    "Zurück zum Unterordner":
        "Torna alla sottocartella",
    "Das war der Ordner für Farming-Runden. Jetzt kommen alle Runden hierher, Farming-Runden wieder in den Unterordner „Farming“.":
        "Questa era la cartella per i round di farming. Ora tutti i round vanno qui, quelli di farming di nuovo nella sottocartella «Farming».",
    "Der Aufnahmeordner und der Ordner für Farming-Runden dürfen nicht ineinander liegen. Wähle einen anderen Ordner.":
        "La cartella registrazioni e la cartella per i round di farming non possono stare una dentro l'altra. Scegli un'altra cartella.",
    "Ordner für Farming-Runden":
        "Cartella per i round di farming",
    "Dieses Laufwerk ist mit FAT32 formatiert. Runden ab 4 GB passen nicht darauf und bleiben im normalen Aufnahmeordner.":
        "Questa unità è formattata in FAT32. I round da 4 GB in su non ci stanno e restano nella normale cartella registrazioni.",
    "Ordner für Farming-Runden gewählt.":
        "Cartella per i round di farming scelta.",
    "Farming-Runden kommen wieder in den Unterordner.":
        "I round di farming vanno di nuovo nella sottocartella.",
    "Nicht zwischen den normalen Runden.":
        "Non tra i round normali.",
    "Farming-Runden kommen wieder in den Unterordner „Farming“ des Aufnahmeordners. Was im eigenen Ordner liegt, bleibt dort und in der Liste.":
        "I round di farming vanno di nuovo nella sottocartella «Farming» della cartella registrazioni. Quelli nella cartella propria restano lì e nell'elenco.",
    # FSC-0133: a folder of their own for clips
    "Clip-Laufwerk nicht angeschlossen.":
        "Unità per le clip non collegata.",
    "Warte auf das Clip-Laufwerk …":
        "In attesa dell'unità per le clip …",
    "Das Clip-Laufwerk ist nicht angeschlossen. {file} liegt jetzt im normalen Aufnahmeordner unter „Clips“.":
        "L'unità per le clip non è collegata. {file} è ora nella normale cartella registrazioni, in «Clips».",
    "Das Clip-Laufwerk ist nicht angeschlossen. Sie liegen jetzt im normalen Aufnahmeordner unter „Clips“.":
        "L'unità per le clip non è collegata. Ora sono nella normale cartella registrazioni, in «Clips».",
    "das Fenster wurde vorher geschlossen":
        "la finestra è stata chiusa prima",
    "Clip-Laufwerk nicht angeschlossen – Sofort-Clips bleiben so lange im normalen Aufnahmeordner und werden später verschoben.":
        "Unità per le clip non collegata – nel frattempo le clip istantanee restano nella normale cartella registrazioni e vengono spostate più tardi.",
    "{file} liess sich nicht in den Ordner für Clips verschieben und bleibt im normalen Aufnahmeordner.":
        "Impossibile spostare {file} nella cartella per le clip: resta nella normale cartella registrazioni.",
    "Ordner für Clips":
        "Cartella per le clip",
    "Im Aufnahmeordner unter „Clips“.":
        "Nella cartella registrazioni, in «Clips».",
    "Ordner für Clips wählen …":
        "Scegli la cartella per le clip …",
    "Zurück zum Aufnahmeordner":
        "Torna alla cartella registrazioni",
    "Neue Clips, Montagen und Standbilder kommen in diesen Ordner, in den Unterordner „Clips“, auch auf einer anderen Festplatte. Sofort-Clips (F8) folgen nach der Runde. Clips von vorher bleiben, wo sie sind, und in der Liste. Fehlt das Laufwerk, kommen neue Clips in den Aufnahmeordner.":
        "Le nuove clip, i montaggi e i fermi immagine vanno in questa cartella, nella sottocartella «Clips», anche su un altro disco. Le clip istantanee (F8) seguono dopo il round. Le clip di prima restano dove sono e nell'elenco. Se l'unità manca, le nuove clip vanno nella cartella registrazioni.",
    "Clips kommen wieder in den Unterordner „Clips“ des Aufnahmeordners. Was im eigenen Ordner liegt, bleibt dort und in der Liste.":
        "Le clip vanno di nuovo nella sottocartella «Clips» della cartella registrazioni. Quelle nella cartella propria restano lì e nell'elenco.",
    "Das überschneidet sich mit dem Ordner für Clips: Seine Videos würden doppelt oder falsch gelistet. Wähle einen anderen Ordner.":
        "Si sovrappone alla cartella per le clip: i suoi video comparirebbero due volte o nel posto sbagliato. Scegli un'altra cartella.",
    "Der Ordner überschneidet sich mit dem Aufnahmeordner oder dem Ordner für Farming-Runden. Wähle einen anderen Ordner.":
        "La cartella si sovrappone alla cartella registrazioni o a quella per i round di farming. Scegli un'altra cartella.",
    "Ordner für Clips gewählt.":
        "Cartella per le clip scelta.",
    "Clips kommen wieder in den Aufnahmeordner.":
        "Le clip vanno di nuovo nella cartella registrazioni.",
    # a video cut off on its way is named as what it is
    "das Video ist unvollständig, es endet früher, als die Datei angibt":
        "il video è incompleto, finisce prima di quanto indicato nel file",
    # FSC-0100: a trial recording in which nothing of the game was heard
    "Fertig. OBS nimmt auf, aber vom Spiel war in der Probe nichts zu hören. Vielleicht war DBD gerade still, zum Beispiel im Hintergrund. Fehlt der Ton auch in deinen Aufnahmen, prüfe ihn unter „Verbindungen → OBS“.":
        "Fatto. OBS registra, ma nella registrazione di prova non si è sentito nulla del gioco. Forse DBD era muto in quel momento, per esempio in secondo piano. Se l'audio manca anche nelle tue registrazioni, controllalo in «Connessioni → OBS».",
    'Aufnahmen löschen ({n})': 'Elimina registrazioni ({n})',
    'Clips löschen ({n})': 'Elimina clip ({n})',
    'Diese {n} Dateien von der Platte löschen?': 'Eliminare questi {n} file dal disco?',
    'Löscht alles Markierte von der Platte – nach Rückfrage.': 'Elimina dal disco tutto ciò che è selezionato, dopo una conferma.',
    # FSC-0081: "Minimal / Alles" in the window
    "Umfang":
        "Set di funzioni",
    "Minimal":
        "Minimale",
    "„Minimal“ zeigt im Spiel nur Karte, Map-Name und Rundenzeit, auf Wunsch auch Loadouts. Runden werden weiter gezählt, eingerichtete Match-Daten weiter eingelesen. Punkte und Ergebnis liest Fog Scout dabei nicht aus dem Bild.":
        "«Minimale» mostra nel gioco solo la mappa, il suo nome e la durata del round e, se vuoi, anche i loadout. I round vengono ancora contati e i dati partita configurati ancora letti. Punti e risultato non vengono letti dall'immagine.",
    "die Datei ist noch in einem Programm geöffnet":
        "il file è ancora aperto in un programma",
    "verdeckt nichts":
        "non nasconde nulla",
    "Ausgeblendet: Statistik, Aufnahmen, Rechner, 1v1, Timer und die übrigen Teile des Overlays. Server bleibt nur, wenn du Regionen gewählt hast. Deine Daten bleiben.":
        "Nascosti: statistiche, registrazioni, calcolatore, 1v1, timer e le altre parti dell'overlay. Server resta solo se hai scelto delle regioni. I tuoi dati restano.",
    "Umstellen unter Einstellungen → Allgemein → Umfang.":
        "Si cambia in Impostazioni → Generale → Set di funzioni.",
    "Umschalten geht jederzeit: oben auf der Übersicht oder unter Einstellungen → Allgemein → Umfang.":
        "Puoi cambiare in qualsiasi momento: in alto nella Panoramica o in Impostazioni → Generale → Set di funzioni.",
    "„{page}“ gibt es nur bei „Alles“.":
        "«{page}» c'è solo con «Tutto».",
    "Wird umgestellt, sobald Runde und Aufnahme zu Ende sind.":
        "Cambia appena finiscono il round e la registrazione.",
    "Der Umfang konnte nicht umgestellt werden. Es bleibt alles, wie es war.":
        "Non è stato possibile cambiare il set di funzioni. Tutto resta com'era.",
    "Karte zeigen":
        "Mostra la mappa",
    "Rundenzeit zeigen":
        "Mostra la durata del round",
    "Status und aktuelle Map auf einen Blick":
        "Stato e mappa attuale in sintesi",
    "{place}, Grösse {size} %, Deckkraft {opacity} %":
        "{place}, dimensione {size}%, opacità {opacity}%",
    "Deine Notiz zu dieser Map – wird beim Tippen gespeichert. Leer = keine Notiz.":
        "La tua nota su questa mappa – salvata mentre scrivi. Vuoto = nessuna nota.",
    "Gilt für alle Maps.":
        "Vale per tutte le mappe.",
    "Nur bei „Alles“":
        "Solo con «Tutto»",
    "Wie viel soll Fog Scout zeigen?":
        "Quanto deve mostrare Fog Scout?",
    "Nur Karte, Map-Name und Rundenzeit. Loadouts kannst du dazuschalten.":
        "Solo la mappa, il suo nome e la durata del round. Puoi aggiungere i loadout.",
    "Dazu Statistik, Aufnahmen, Rechner, Timer, 1v1, Server und mehr im Spiel.":
        "In più statistiche, registrazioni, calcolatore, timer, 1v1, server e altro nel gioco.",
    "Ohne Auswahl bleibt es bei „Alles“.":
        "Senza una scelta resta «Tutto».",
    "Fog Scout kann mit Windows starten und still im Infobereich (neben der Uhr) warten, bis DBD läuft.":
        "Fog Scout può avviarsi con Windows e aspettare in silenzio nell'area di notifica (accanto all'orologio) finché DBD non è in esecuzione.",
    "Unter „Hilfe“ unten links startest du diese Einführung jederzeit neu. Dort findest du auch das Handbuch. {pages}":
        "In «Aiuto», in basso a sinistra, puoi riavviare questa introduzione quando vuoi. Lì trovi anche il manuale. {pages}",
    "Namen verdecken":
        "Nascondere i nomi",
    "Nur eine Tonspur nehmen":
        "Usare una sola traccia audio",
    "In die Playlist":
        "Aggiungere alla playlist",
    "ist auf YouTube":
        "è su YouTube",
    "fertig":
        "fatto",
    "Speicherorte":
        "Posizioni di salvataggio",
    "Jeder Ordner kann auf einer anderen Festplatte liegen.":
        "Ogni cartella può trovarsi su un disco diverso.",
    "Im Unterordner „Farming“, wenn du sie unten getrennt ablegst.":
        "Nella sottocartella «Farming», se qui sotto le separi.",
    "Das ist schon der normale Ort: {path}\n\nFür einen anderen Ort wähle einen Ordner ausserhalb des Aufnahmeordners.":
        "È già la posizione normale: {path}\n\nPer un'altra posizione scegli una cartella fuori dalla cartella delle registrazioni.",
    "Eigenes Dateifenster":
        "Finestra dei file propria",
    "Nur nötig, wenn das Fenster von Windows beim Speichern oder Wählen Probleme macht.":
        "Serve solo se la finestra di Windows per salvare o scegliere dà problemi.",
    "Fog Scout nimmt sein eigenes Fenster statt dem von Windows, wenn du eine Datei speicherst oder einen Ordner wählst. Mit Administratorrechten nimmt es immer das eigene.":
        "Fog Scout usa la propria finestra invece di quella di Windows quando salvi un file o scegli una cartella. Con i diritti di amministratore usa sempre la propria.",
}
