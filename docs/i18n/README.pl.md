# DebloatForge · Szybki przewodnik

[English](../../README.md) · [Español](README.es.md) · [Français](README.fr.md) · [Deutsch](README.de.md) · [Italiano](README.it.md) · [Português (Brasil)](README.pt-BR.md) · [Polski](README.pl.md) · [日本語](README.ja.md) · [简体中文](README.zh-Hans.md)

> Tłumaczenie wspomagane maszynowo, oczekuje na weryfikację przez osobę znającą język ojczysty. Nie oznacza przetłumaczonego interfejsu.

Lokalne narzędzie do sprawdzania ustawień Windows z podglądem, interfejsem i CLI.

**2.0.0 · Windows / Python 3.10+**

[Release ZIP](https://github.com/SeanShaffer88/DebloatForge/releases/download/v2.0.0/DebloatForge-v2.0.0.zip) · [Release notes](https://github.com/SeanShaffer88/DebloatForge/releases/tag/v2.0.0)

- Zainstaluj Python 3.10 lub nowszy, rozpakuj ZIP i uruchom python debloatforge.py profiles. Polecenie python debloatforge.py plan --profile game jedynie pokazuje plan.
- Z 50 zmian tylko siedem obsługuje dokładne zastosowanie i cofnięcie; pozostałe tylko planowanie. Apply wymaga potwierdzenia i zatrzymuje się, jeśli nie można zweryfikować żądanego punktu przywracania.
- Nie wykonuj operacji równolegle ani nie zmieniaj tych samych ustawień w trakcie. Undo odrzuca dzienniki innego komputera/użytkownika oraz wartości zmienione po zastosowaniu.

[Szczegółowy przewodnik po angielsku](../../README.md) · [English README](../../README.md) · [MIT](../../LICENSE)
