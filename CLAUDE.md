# Weihnachts-Gameshow – Übergabe für Claude Code

Gameshow für eine Familien-Weihnachtsfeier in der Schweiz (Dezember 2026). Mithulan moderiert und spielt nicht mit; 7 Spieler in **2 Teams** (Pantex 4, Afronation 3; dazu steht ein Baby ohne Handy in der Aufstellung von Afronation). Abend ca. 2 Stunden inkl. Essen und Wichteln.
Kommuniziere mit Mithulan auf **Deutsch**. Alle Texte in der Oberfläche sind Deutsch.

Live: https://mithulan754.github.io/weihnachtsshow/ (GitHub Pages, Branch `main`, Root). Jeder Push auf `main` ist nach 1–2 Minuten online.

## Aufbau

- **Eine Datei: `index.html`** (HTML, CSS und JS, kein Build-Schritt, keine Abhängigkeiten außer CDN-Skripten: mqtt.js 5.10.1, qrcodejs 1.0.0, Google Fonts, YouTube IFrame API).
- Rollen per URL-Parameter `?rolle=`:
  - (leer) Startseite · `tv` Fernseher/Host · `spieler` Handy-Buzzer · `mod` Moderator-Handy (PIN) · `editor` Fragen-Editor
  - `&r=CODE` Raumcode (4 Buchstaben, auf dem TV in localStorage `wgs-code` gespeichert)
  - `&test=1` Testmodus: alles in einem Browser über BroadcastChannel, Raumcode `TEST`
  - `&broker=ws://…` überschreibt den MQTT-Broker (nur für lokale Tests)
- **Der TV ist die einzige Autorität.** Er hält den Spielzustand `S` (gespeichert in localStorage `wgs-state`), verarbeitet Moderator-Befehle in `cmd(m)` und Spieler-Aktionen in `playerAction()`. Nach jeder Änderung schickt `sync()` an jeden Spieler eine berechnete `playerView(cid)` und an den Moderator den kompletten Zustand plus Inhalte.
- **Inhalte `C`** (Fragen etc.) liegen in localStorage `wgs-content` des Browsers, in dem der Editor benutzt wurde, und werden mit `normalize()` gegen `DEFAULT` ergänzt. Der Editor bietet JSON-Export/Import für Gerätewechsel. Neue Felder immer in `DEFAULT` **und** `normalize()` eintragen.
- `modPanel(S, C)` erzeugt die Moderator-Steuerung; sie wird auf dem Handy und in der Laptop-Schublade (Taste **S**) genutzt.

## Verbindung (wichtig)

- Ursprünglich PeerJS/WebRTC: **funktionierte über 5G und mit iCloud Privat-Relay nicht** (ICE scheiterte). Deshalb jetzt **MQTT über WebSocket** mit öffentlichen Brokern: `wss://broker.emqx.io:8084/mqtt` und `wss://broker.hivemq.com:8884/mqtt`.
- Der TV verbindet sich mit **beiden** Brokern gleichzeitig, Handys mit dem ersten erreichbaren (Wechsel nach 10 s).
- Topics: `wgs7f3xmas/<code>/up/<clientId>` (Handy → TV) und `.../down/<clientId>` (TV → Handy). Protokoll: `open` → `ack`, `ping` → `pong` alle 3 s, `data`, `close`, `reopen` (TV kennt den Client nicht mehr, z. B. nach Neuladen).
- Von Mithulan mit echtem Handy über 5G mit Privat-Relay **erfolgreich getestet**.
- Notfall ohne Handys: Tasten **A** (Team 1) und **L** (Team 2) am Laptop buzzern.

## Spielablauf und Bildschirme (`S.screen`)

`lobby` → `intro` → `teams` → `board`/`clue` (Jeopardy, 5 Kategorien × `C.rows`) → `td` → `duell` → `panto` → `mix` → `tee` → `zeich` → `bau` → `mow` → `wer` → `finale` → `sieger` → `rad` → `aw` (Awards)

- **Teamaufstellung** (`teams`, nach dem Intro): zeigt die Namen aus `C.teams[t].members` (Editor → Allgemein), ✓ wenn ein verbundenes Handy mit gleichem Namen im richtigen Team ist, QR-Code solange jemand fehlt. Namen mit 👶 zählen als „ohne Handy“ und werden nicht erwartet. Ohne Namen geht es nach dem Intro direkt zum Brett (`nachIntro`). Die echten Namen stehen bewusst nur im Browser des Show-Laptops, nicht in `DEFAULT` (öffentliches Repo).
- **Buzzer beim Brett:** Beim Öffnen einer Karte sofort frei (`pick` setzt `open: true`, auch Schätzen und Richtig/Falsch; Wunsch nach der Generalprobe 23.12.2026). Bei einer **falschen Antwort bekommt das andere Team die vollen Punkte** und die Karte ist vorbei (Lösung wird gezeigt); so lohnt blindes Buzzern nicht (Wunsch Mithulan).
- **Jeopardy:** Kategorien vom Typ `normal`, `emoji`, `schaetzen` (beide Teams tippen eine Zahl, das nähere gewinnt automatisch), `song` (YouTube-Link mit Start/Dauer; Links müssen noch eingetragen werden), `bild` (Foto aus IndexedDB, `clues[].img` = ID, gebuzzert wie normal; Standard „Wo war das?“: Fotos von Orten aus gemeinsamen Ferien/Familienfesten, lädt Mithulan hoch; Kinderfotos verworfen, weil die Mitspieler sie selbst liefern müssten) und `rf` (Richtig oder falsch: beide Teams tippen am Handy, Lösung in `clues[].r`, jedes richtige Team bekommt die Punkte). Standard-Brett (Dez. 2026): Song-Intro, Schätzfragen, Wo war das?, Emoji-Rätsel, Richtig oder falsch? (ersetzen „Schweiz“ und „Weihnachten“). `allImgIds(C)` sammelt alle lokalen Bilder für Laden und Export.
- **Christmas-Touchdown** (`td`): Markierung auf dem Boden, Person A stützt Person B, B legt einen Gegenstand so weit wie möglich dahinter ab, ohne die Markierung zu übertreten. Moderator misst und tippt cm auf einem Ziffernfeld ein oder „Ungültig“. `C.td.tries` = 3 Runden (je ein Versuch pro Team, damit 3 Personen pro Team ablegen), das beginnende Team wechselt (`tdTurn`), bester Versuch zählt, Sieger `C.td.pts` (600), Gleichstand je die Hälfte. `S.td.log[team]` = Versuche `{a, b, cm}` (cm 0 = ungültig).
- **„Wo war das?“ (Typ `bild`)** zoomt seit 23.12.2026 heraus (sonst zu einfach): Start `C.zoom.z`-fach (8), ganzes Foto nach `C.zoom.sec` (30 s, 0 = aus), `drawZoom()`. Buzzern hält an (`S.clue.el`), Auflösen zeigt alles. Startausschnitt je Foto `clues[].fx/fy` (Klick aufs Foto im Editor). Kartenwert bleibt fest, sinkt nicht.
- **Familien-Duell:** „typische“ Antworten mit geschätzten Punkten (keine echte Umfrage, so gewollt).
- **Pantomime:** Begriff steht nur auf dem Moderator-Handy. Mit Video (s. u.) läuft es im Vollbild mit Countdown-Overlay.
- **Wer steckt drin?** (`mix`): KI-Mischbild aus zwei Personen (z. B. Promi + Familienmitglied), von Mithulan erstellt. Startet grob verpixelt (Canvas, Spalten `4·30^p`) und wird in `C.mix.sec` Sekunden scharf; Wert sinkt linear von `C.mix.pts` auf 25 %. Buzzern friert Zeit und Wert ein; Moderator tippt an, welche Person(en) richtig waren, jede bringt den halben Wert. Danach ist das Team bei diesem Bild gesperrt, das andere darf weiter (Bild läuft weiter). **Bilder liegen nur lokal in IndexedDB** (`wgs-bilder`, max. 1600 px JPEG), bewusst nicht im öffentlichen Repo; `C.mix.items[].img` ist nur die ID, `ia`/`ib` sind die IDs der freiwilligen Originalfotos von Person 1 und 2. Beim Auflösen (`mixReveal()`) ploppen sie links und rechts vom Mischbild auf (Zeiten in `FACEPOP`, Startzeit `S.mix.rt`); ohne Fotos erscheinen nur die Namen. Der Editor-Export nimmt sie als `_bilder` (Data-URLs) mit.
- **Teelichter** (`tee`, Wunsch: mehr Bewegung): echte Teelichter in einer Reihe; pro Duell eine Person je Team, sagt „Merry Christmas“ und pustet damit möglichst viele aus. Moderator wählt die Personen (Vorschlag: wer noch nicht dran war) und tippt die Zahl ein, am TV gehen die Kerzen aus. Mehr Kerzen = `C.tee.pts` (300), Gleichstand je die Hälfte. `C.tee.n` = 10 Teelichter, `C.tee.rounds` = 3 Duelle (im 4er-Team setzt eine Person aus, für Mithulan ok); das beginnende Team wechselt.
- **Handy-Zeichnen** (`zeich`): Moderator wählt Team und Zeichner (Vorschlag: wer noch nicht dran war). Der Zeichner bekommt Begriff + Zeichenfläche (4:3, 5 Stifte, Zurück, Löschen) aufs Handy; Striche gehen als `dpts`/`dundo`/`dclr` mit normierten Koordinaten (0–1) und Stift-Index an den TV, alle 70 ms gebündelt. Striche liegen nur im TV-Speicher (`DRAW`), nicht in `S`. **Die öffentlichen MQTT-Server verlieren gelegentlich QoS-0-Nachrichten** (beim Test mit echtem Broker fehlten Strich-Enden). Deshalb schickt das Handy nach jedem Strich (300 ms) und spätestens alle 3 s bei Änderungen die ganze Zeichnung als `dall`; der TV ersetzt damit alles. Mit 40 % absichtlich verworfenen `dpts` getestet: Bild nach ca. 1 s vollständig. `S.zeich.ti` = Begriff, `S.zeich.ep` = Zeichenfläche (bei Start/Erraten/Überspringen neu). Wie Pantomime: Zeit (Standard 90 s), Punkte pro Begriff.
- **Christmas-Treestack** (`bau`): Eine Person je Team steht auf einem Bein, das Team stapelt Becher auf sie. Ein Durchgang pro Team, `C.bau.sec` = 60 s; der Moderator kann die Zeit vor dem Start ändern (`S.bau.sec`, gilt für beide Teams bis „Neues Spiel“). Moderator zählt mit „+1 Becher“, am TV wächst ein Becher-Baum. Fällt ein Becher (oder zweiter Fuß am Boden) → verloren, zählt 0. Team darf vorher aufhören; nach Ablauf zählt der Stand. Mehr Becher = `C.bau.pts` (600), Gleichstand je die Hälfte, beide umgefallen = keine Punkte.
- **Mehr oder weniger?** (`mow`): Frage + Vergleichswert + richtige Richtung + Auflösungstext. Alle Spieler tippen am Handy, pro Team zählt die Mehrheit (`mowCount`), Gleichstand gibt halbe Punkte. Fakten in `DEFAULT.mow` vor dem Abend prüfen lassen.
- **Wer würde eher?** (`wer`): 5 Fragen (`C.wer.items`, einfache Textliste). Alle wählen am Handy geheim eine Person aus **beiden** Teams (auch sich selbst) oder den Moderator (`C.wer.mod`, Standard „Mithulan“, leer = nicht wählbar; ID `mod`). Mithulan stimmt selbst nicht mit ab. Punkte für Einigkeit im eigenen Team (`werCount`): alle gleich 200, eine Person anders 100, im 3er-Team nur 50 (Ausgleich, weil Einigkeit zu dritt leichter ist). Es zählen alle verbundenen Spieler (`werIds()`); wer nicht wählt, gilt als nicht einig. Der Fernseher zeigt nur, wer schon gewählt hat, und nach dem Auflösen die Stimmen pro Team, nie wer wen gewählt hat.
- „Zwei Wahrheiten, eine Lüge“ wurde auf Wunsch entfernt (Dez. 2026).
- **Rad der Bestrafung** (`rad`, nach dem Sieger): Verliererteam (`radTeam`, aus dem Punktestand, vom Moderator umstellbar, bei Gleichstand wählt er) dreht. Bestrafungen in `C.rad.items` (eine pro Zeile, Standard leer, pflegt Mithulan im Editor). Der TV zieht zufällig, gezogene kommen erst wieder, wenn alle durch sind. Drehung `RADMS` = 6 s, Startzeit `S.rad.rt`.
- **Awards** (`aw`, nach dem Rad): Liste `C.awards` (`t` Titel, `d` Bedeutung, `fix` fester Gewinner ohne Abstimmung, `cnt` Stimmenzahl zeigen; bei LVP, Biggest Fraud, VAR bewusst aus). Alle wählen am Handy geheim eine Person, sich selbst nicht. Gleichstand → Moderator tippt den Gewinner an. Trommelwirbel (`SND.drum`), nach `AWPOP` ms Name + Konfetti + Fanfare. Gewinner in `S.awDone`, am Ende Übersicht (`S.aw.sum`). Wer schon einen Award hat, bleibt wählbar (Mithulan wollte kein Ausgrauen). Feste Gewinner sind möglich, in der Standardliste aber keine (Lifetime Achievement Award auf Wunsch entfernt).
- **Finale:** Einsatz per Handy (gedeckelt auf den eigenen Punktestand), Antwort per Handy, Moderator wertet.

## Länge und Punkte (Entscheidung Mithulan, Dez. 2026)

- Show war mit ca. 1,5 h Spielzeit zu lang (Abend 2 h inkl. Essen und Wichteln) und das Brett entschied fast alles. Deshalb: Brett 4 Reihen (`C.rows`, 100–400), Duell 3 Fragen, Mehr/Weniger 6 Fragen, Wer würde eher? 5 Fragen; nach dem Brett doppelte Punkte (Duell `C.duellX` = 2, Pantomime/Zeichnen/Mehr-Weniger 200, Wer steckt drin? 400 Start). Punkte am 23.12.2026 per Simulation geprüft: „Wer steckt drin?“ von 800 auf 400 gesenkt (machte 30 % des Abstands aus), Touchdown/Treestack auf 600 und Teelichter auf 300 pro Duell erhöht; Brett macht gut 40 % aus.
- Teams heißen passend zum Intro **Team Afronation** (Team 1, rot) und **Team Pantex** (Team 2, blau).
- `C.ver` = 6 (6: Punkte neu gewichtet; 5: neues Pantomime-Video; 2: Länge/Punkte, 3: Teamnamen, 4: neue Brett-Kategorien, nur wenn „Schweiz“/„Weihnachten“ unverändert): `normalize()` stellt ältere gespeicherte Stände um, aber nur Werte, die noch dem alten Standard entsprechen. Bei künftigen Standard-Änderungen `ver` erhöhen und genauso migrieren, sonst sieht der Show-Laptop die neuen Standards nicht.

## Videos

- `kiru-timer.mp4` (Kiru schläft im Auto, 12,6 s, 1,8 MB, seit Dez. 2026 das Pantomime-Video): läuft als **Schleife**, solange die Runde dauert (`pvStart()`, `VP.loop`). Der Übergang ist schon ins Video eingerechnet (0,5 s Überblendung Ende → Anfang). Original `Kiru_Timer.MP4` liegt nur lokal, nicht committen.
- `pantomime.mp4` (früheres Pantomime-Video, nicht mehr verwendet; Kiru als betrunkener Wichtel, 58,6 s, 1080p, 9 MB; aus 4K-Original gekürzt, die letzte Sekunde mit Rücksprung entfernt). Ist ein Video länger als die Runde, startet es mittendrin, sodass sein **Ende exakt mit dem Rundenende** zusammenfällt. Lautstärke 30 % (Editor: Allgemein → Videos).
- `intro.mp4` (45 s, 720p, 21 MB, von Mithulan in Google Flow erstellt, Dez. 2026): Schweizer Dorf, Mithulan als Weihnachtsmann, Stadion, Vorstellung Team Pantex und Team Afronation, Logo „Christmas Escalation 2026 · Swiss Edition“. Ausgelöst über „▶ Intro abspielen“ in der Lobby; danach automatisch zum Brett; Leertaste überspringt; fehlt die Datei, geht es nach 2,5 s zum Brett.
- Große Videos vor dem Commit verkleinern, z. B.:
  `ffmpeg -i in.mp4 -vf scale=1920:1080 -c:v libx264 -preset veryfast -crf 25 -c:a aac -b:a 96k -movflags +faststart out.mp4` (Ziel unter 25 MB).

## Offen

- [x] `intro.mp4` eingebaut (21.12.2026)
- [ ] YouTube-Links für die 5 Song-Intros (macht Mithulan im Editor)
- [ ] Insider-Sprüche (waren für Laufband/Animationen angefragt, noch nicht geliefert)
- [ ] Fragen von Mithulan durchsehen lassen
- [ ] Mischbilder für „Wer steckt drin?“ erstellen und im Editor auf dem Show-Laptop hochladen
- [ ] Qualitätsprüfung der ganzen Show (als Nächstes geplant)
- [ ] Generalprobe mit mehreren Handys

## Testen

- Tests in `tests/` (Python + Playwright, Chromium):
  - `test_testmodus.py`: komplette Show im Testmodus (TV, 4 Spieler, Moderator); braucht ein Gesichtsfoto unter `tests/out/face.jpg` für „Wer steckt drin?“
  - Playwright ist auf Mithulans Mac nicht installiert; alternativ im eingebauten Browser mit `python3 -m http.server 8766` testen
  - `test_mqtt.py`: echter MQTT-Weg mit lokalem Broker (`tests/broker.js`, `npm i aedes aedes-server-factory`), getrennte Browser-Kontexte, inkl. TV-Neuladen
  - `test_videos.py`: Intro-Fallback und Pantomime-Video-Timing (braucht eine kurze `ptest.webm` im Root, nicht committen)
- Lokaler Server muss **Range-Requests** können, sonst funktioniert das Video-Spulen nicht: `pip install rangehttpserver && python3 -m RangeHTTPServer 8766`
- Pfade und Ports in den Skripten ggf. anpassen. Headless-Chromium spielt kein H.264, deshalb im Video-Test WebM verwenden.

## Konventionen

- Werte aus Inhalten/Spielern immer mit `esc()` escapen, bevor sie in HTML-Strings landen.
- Re-Renders vergleichen das HTML mit dem letzten Stand (`lastHTML` / `last`) und überspringen Gleiches, damit Eingabefelder und QR-Codes nicht flackern.
- Commits auf Deutsch, klein und beschreibend.
