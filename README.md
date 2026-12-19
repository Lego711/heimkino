# LICHTSPIELHAUS

Eine private, fiktive Kino-Website im Art-déco-inspirierten Look: Schwarz, Bordeaux und Gold. Die Website ist ein Katalog und eine Kinoinstitution-Simulation – sie bietet **keine Wiedergabe** und keine öffentlichen Ticketverkäufe.

## GitHub Pages
1. Repository auf GitHub erstellen und diesen Projektinhalt hochladen.
2. Unter **Settings → Pages** als Build and deployment **GitHub Actions** wählen.
3. Workflow deployt den Ordner `site/` bei Änderungen auf `main`.

## Jellyfin-Synchronisierung
Die Synchronisierung läuft lokal im Docker-Container und benötigt Zugriff auf Jellyfin (z. B. über LAN oder VPN). Sie veröffentlicht ausschließlich Filmtitel, Jahr, Genres, Regie, Laufzeit, Inhaltsangabe und Poster in GitHub Pages. **GitHub Pages ist öffentlich**: keine privaten Notizen oder sensiblen Metadaten synchronisieren. Jellyfin-URL, API-Key, Medienpfade und Stream-URLs werden nicht in die Website geschrieben.

1. `cp .env.example .env` und Werte eintragen.
2. GitHub-Token mit `Contents: Read and write` für das Repository erstellen.
3. `docker compose up -d --build` ausführen.

Der Container synchronisiert alle Jellyfin-Filme standardmäßig alle 30 Minuten und pusht Änderungen nach `main`. Das Repository muss für den Token erreichbar sein.

## Programm pflegen
`site/data/program.json` manuell bearbeiten und committen. Beispiel:

```json
{
  "screenings": [
    {"movieId":"JELLYFIN_ITEM_ID","date":"Fr. 25.04.","time":"19:30 Uhr","featured":true}
  ],
  "specials": [
    {"title":"Eine Nacht des Kinos","date":"Sa. 03.05.","description":"Ein kuratierter Themenabend."}
  ]
}
```

Die `movieId` muss einer Jellyfin-Film-ID aus `site/data/movies.json` entsprechen. Beispieltermine sind nur ein Formatbeispiel und werden nicht automatisch als Veranstaltungen angelegt.

## Gestaltung
Das Logo liegt in `site/assets/img/logo.svg`; Farben und Layout in `site/assets/css/style.css`. Die Filmarchiv-Oberfläche ist in `site/assets/js/app.js` umgesetzt.
