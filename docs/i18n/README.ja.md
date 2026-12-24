# DebloatForge · クイックガイド

[English](../../README.md) · [Español](README.es.md) · [Français](README.fr.md) · [Deutsch](README.de.md) · [Italiano](README.it.md) · [Português (Brasil)](README.pt-BR.md) · [Polski](README.pl.md) · [日本語](README.ja.md) · [简体中文](README.zh-Hans.md)

> 機械翻訳を利用しており、ネイティブ話者による確認待ちです。アプリの画面が翻訳されているとは限りません。

Windows の設定変更を事前確認するローカルツールです。デスクトップ画面と CLI に対応します。

**2.0.0 · Windows / Python 3.10+**

[Release ZIP](https://github.com/SeanShaffer88/DebloatForge/releases/download/v2.0.0/DebloatForge-v2.0.0.zip) · [Release notes](https://github.com/SeanShaffer88/DebloatForge/releases/tag/v2.0.0)

- Python 3.10 以上を用意し、ZIP を展開して python debloatforge.py profiles を実行します。python debloatforge.py plan --profile game は計画表示のみです。
- 50 項目のうち正確な適用と取り消しをサポートするのは 7 項目です。残りは計画のみです。適用には確認が必要で、要求した復元ポイントを確認できなければ停止します。
- 同時操作や処理中の同じ設定の変更を避けてください。Undo は別の PC・ユーザーのログや適用後に変更された値を拒否します。

[英語の詳細ガイド](../../README.md) · [English README](../../README.md) · [MIT](../../LICENSE)
