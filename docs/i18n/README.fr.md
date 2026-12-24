# DebloatForge · Guide rapide

[English](../../README.md) · [Español](README.es.md) · [Français](README.fr.md) · [Deutsch](README.de.md) · [Italiano](README.it.md) · [Português (Brasil)](README.pt-BR.md) · [Polski](README.pl.md) · [日本語](README.ja.md) · [简体中文](README.zh-Hans.md)

> Traduction assistée par machine, en attente de relecture native. Elle ne garantit pas une interface traduite.

Outil local de réglages Windows avec prévisualisation, interface de bureau et CLI.

**2.0.0 · Windows / Python 3.10+**

[Release ZIP](https://github.com/SeanShaffer88/DebloatForge/releases/download/v2.0.0/DebloatForge-v2.0.0.zip) · [Release notes](https://github.com/SeanShaffer88/DebloatForge/releases/tag/v2.0.0)

- Installez Python 3.10 ou plus récent, extrayez le ZIP et lancez python debloatforge.py profiles. python debloatforge.py plan --profile game ne fait que prévisualiser.
- Sur 50 réglages, seuls sept permettent une application et une annulation exactes ; les autres sont en prévisualisation. Apply exige une confirmation et s’arrête si le point de restauration demandé ne peut être vérifié.
- Ne lancez pas d’opérations simultanées et ne modifiez pas les mêmes réglages pendant une opération. Undo refuse les journaux d’un autre ordinateur/utilisateur ou les valeurs changées depuis.

[Guide détaillé en anglais](../../README.md) · [English README](../../README.md) · [MIT](../../LICENSE)
