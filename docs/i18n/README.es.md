# DebloatForge · Guía rápida

[English](../../README.md) · [Español](README.es.md) · [Français](README.fr.md) · [Deutsch](README.de.md) · [Italiano](README.it.md) · [Português (Brasil)](README.pt-BR.md) · [Polski](README.pl.md) · [日本語](README.ja.md) · [简体中文](README.zh-Hans.md)

> Traducción asistida por máquina; pendiente de revisión nativa. No implica que la interfaz esté traducida.

Herramienta local para revisar ajustes de Windows, con planes previos, interfaz de escritorio y CLI.

**2.0.0 · Windows / Python 3.10+**

[Release ZIP](https://github.com/SeanShaffer88/DebloatForge/releases/download/v2.0.0/DebloatForge-v2.0.0.zip) · [Release notes](https://github.com/SeanShaffer88/DebloatForge/releases/tag/v2.0.0)

- Instala Python 3.10 o posterior, extrae el ZIP y ejecuta python debloatforge.py profiles. Usa python debloatforge.py plan --profile game solo para revisar el plan.
- De 50 ajustes, solo siete admiten aplicar y deshacer de forma exacta; los demás son solo planes. Aplicar exige confirmación y se detiene si no puede verificar el punto de restauración solicitado.
- No ejecutes operaciones simultáneas ni edites los mismos ajustes durante una operación. Undo no restaura indiscriminadamente: rechaza registros de otra máquina/usuario o valores modificados después.

[Guía detallada en inglés](../../README.md) · [English README](../../README.md) · [MIT](../../LICENSE)
