# DebloatForge · Kurzanleitung

[English](../../README.md) · [Español](README.es.md) · [Français](README.fr.md) · [Deutsch](README.de.md) · [Italiano](README.it.md) · [Português (Brasil)](README.pt-BR.md) · [Polski](README.pl.md) · [日本語](README.ja.md) · [简体中文](README.zh-Hans.md)

> Maschinell unterstützte Übersetzung; muttersprachliche Prüfung steht aus. Keine Zusage einer übersetzten Oberfläche.

Lokales Werkzeug zur Überprüfung von Windows-Einstellungen mit Vorschau, Desktop-Oberfläche und CLI.

**2.0.0 · Windows / Python 3.10+**

[Release ZIP](https://github.com/SeanShaffer88/DebloatForge/releases/download/v2.0.0/DebloatForge-v2.0.0.zip) · [Release notes](https://github.com/SeanShaffer88/DebloatForge/releases/tag/v2.0.0)

- Python 3.10 oder neuer installieren, ZIP entpacken und python debloatforge.py profiles ausführen. python debloatforge.py plan --profile game erstellt nur einen Plan.
- Von 50 Einträgen unterstützen nur sieben exaktes Anwenden und Rückgängigmachen; die übrigen sind nur Plan-Einträge. Anwenden verlangt Bestätigung und stoppt, wenn der angeforderte Wiederherstellungspunkt nicht überprüft werden kann.
- Keine gleichzeitigen Vorgänge oder Änderungen derselben Einstellungen. Undo lehnt Protokolle anderer Rechner/Benutzer und nachträglich geänderte Werte ab.

[Ausführliche englische Anleitung](../../README.md) · [English README](../../README.md) · [MIT](../../LICENSE)
