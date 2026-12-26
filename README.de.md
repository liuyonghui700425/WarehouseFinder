# WarehouseFinder Free

[English](README.md) · [简体中文](README.zh-CN.md) · **Deutsch**

> **Von einem Lagermitarbeiter entwickelt – für alle, die im Lager arbeiten.**

Windows x64 · Einzelplatzversion · v1.0.0

## Einmal wie gewohnt scannen und bei einem Treffer sofort Bescheid wissen

Scannen Sie direkt in Ihrem ERP-System, im Lagerverwaltungssystem (WMS) oder in Excel. **Der Barcode landet wie gewohnt im Eingabefeld.** Gleichzeitig gleicht WarehouseFinder ihn im Hintergrund mit Ihrer Suchliste ab. Bei einem Treffer öffnet sich ein Fenster mit dem Artikel und der Anweisung. Steht der Barcode nicht auf der Liste, erscheint kein Fenster und es ertönt kein Signal.

- **Ihre Software bleibt unverändert.** Sie brauchen weder ein Plug-in noch eine Schnittstelle.
- **Ihr Arbeitsablauf bleibt gleich.** Importieren Sie die Liste, starten Sie die Überwachung und minimieren Sie WarehouseFinder. Lassen Sie den Cursor im gewohnten Eingabefeld.
- **Ein Scan genügt.** Er erfasst den Barcode in Ihrer Anwendung und löst zugleich den Abgleich aus.

## Kostenlos herunterladen

[WarehouseFinder Free 1.0.0 für Windows x64 herunterladen](https://github.com/liuyonghui700425/WarehouseFinder/releases/download/v1.0.0/WarehouseFinder-1.0.0-windows-x64.zip) · [SHA256](https://github.com/liuyonghui700425/WarehouseFinder/releases/download/v1.0.0/SHA256SUMS.txt)

**Portabel und ohne Installation.** Entpacken Sie die gesamte ZIP-Datei und starten Sie `WarehouseFinder.exe`. Sie brauchen weder Python noch Excel. Daten und Einstellungen werden lokal gespeichert.

![Deutsche Oberfläche mit zwei Beispielartikeln](images/main-de.png)

![Treffer für WF-001 mit der Anweisung zur Qualitätskontrolle](images/match-de.png)

Die Abbildungen zeigen deutsche Beispieldaten. Die Excel-Datei zum Ausprobieren enthält englische Spaltennamen und Anweisungen.

## Beispiele aus dem Lager

**Retouren für die Qualitätskontrolle aussortieren.** Unter Tausenden von Retouren sollen Sie 20 bestimmte Artikel erkennen. Importieren Sie vor Schichtbeginn die 20 Barcodes. Sobald Sie `WF-001` im Wareneingang Ihres ERP-Systems scannen, wird der Code dort eingetragen. Gleichzeitig erscheint **Zur Qualitätskontrolle bringen**. Sie legen den Artikel beiseite und bearbeiten die nächste Retoure. Sie müssen sich keine Nummern merken oder jeden Artikel in Excel nachschlagen.

**Ersatzteile aus Retouren gewinnen.** Die Reparatur benötigt den Beschlagsatz eines bestimmten Schuhschranks. Hinterlegen Sie zu dessen Barcode die Anweisung **Beschlagsatz entnehmen und zu Arbeitsplatz 3 bringen**. Der Hinweis erscheint, sobald Sie dieses Modell bei der Retourenannahme scannen.

WarehouseFinder prüft die gescannten Artikel. Es ermittelt keine Lagerplätze und ändert keine Bestände.

## Mit zwei Barcodes ausprobieren

1. Entpacken Sie die ZIP-Datei in einen Ordner mit Schreibzugriff. Lassen Sie `_internal` neben `WarehouseFinder.exe`.
2. **Der Import ersetzt die aktuelle Liste.** Exportieren Sie vorhandene Daten zuerst. Importieren Sie dann [WarehouseFinder-demo.xlsx](WarehouseFinder-demo.xlsx).
3. Wählen Sie **Search Code** für den Abgleich und **Instructions** für die Hervorhebung. Lassen Sie die Spalte für das Ablaufdatum offen, wenn es keine Frist gibt. Ein Bestelldatum kann die gesamte Liste ungültig machen.
4. Klicken Sie auf **Überwachung starten** und öffnen Sie eine leere Datei im Texteditor. Verwenden Sie einen Scanner im Tastaturmodus, der nach jedem Barcode die Eingabetaste sendet.

| Barcode | Im Texteditor | WarehouseFinder |
| --- | --- | --- |
| `WF-001` | einmal `WF-001` | Fenster mit **Send to quality control** (zur Qualitätskontrolle bringen) |
| `WF-999` | einmal `WF-999` | Kein Fenster, kein Signalton |

Beenden Sie anschließend die Überwachung. Testen Sie den Ablauf vor dem Einsatz auch an Ihrem Arbeitsplatz.

## Eigene Listen verwenden

Importieren Sie XLSX, XLSM (gespeicherte Werte) oder CSV in UTF-8. Speichern Sie Nummern mit führenden Nullen als Text. Wählen Sie die Spalten für die Liste, das Hinweisfenster und die Hervorhebung getrennt aus. Mehrere Treffer zum selben Code erscheinen gemeinsam. Das Fenster lässt sich manuell oder automatisch schließen. Suchliste und Trefferverlauf können Sie getrennt exportieren.

Standardmäßig muss ein Scan mindestens drei Zeichen enthalten und mit der Eingabetaste enden. Der Abstand zwischen zwei Zeichen darf höchstens 300 ms betragen und muss im Durchschnitt unter 80 ms liegen. Schnelles Tippen kann ebenfalls einen Hinweis auslösen. Bleibt ein erwarteter Hinweis aus, prüfen Sie Tastaturlayout, Eingabetaste am Scanende, Suchspalte und Ablaufdaten.

Für Windows 10/11 x64 mit Microsoft Visual C++ v14 x64. Fehlt VCRUNTIME140.dll oder VCRUNTIME140_1.dll, laden Sie das x64-Installationspaket direkt bei [Microsoft](https://learn.microsoft.com/de-de/cpp/windows/latest-supported-vc-redist?view=msvc-170) herunter. Laden Sie keine einzelnen DLLs von Drittanbietern herunter. Lesen Sie die [Hinweise zu Drittanbieterkomponenten](THIRD_PARTY_NOTICES.md).

## Offline-Hilfe in 11 Sprachen

**F1** öffnet das Handbuch in der gewählten Sprache. Verfügbar sind Deutsch, Englisch, Chinesisch (vereinfacht), Arabisch, Türkisch, Polnisch, Rumänisch, Französisch, Italienisch, Spanisch und Ungarisch.

## Aktualisieren und Daten übernehmen

Beenden Sie die Anwendung. Bewahren Sie den alten Ordner einschließlich `data` sicher auf. Entpacken Sie die neue Version in einen neuen Ordner und kopieren Sie vor dem ersten Start den alten Ordner `data` hinein. Prüfen Sie danach Liste und Verlauf. Laden Sie Ihre Daten niemals hoch. Siehe [Versionshinweise](CHANGELOG.md).

## Lizenz und Datenschutz

**Dauerhaft kostenlos für Privatpersonen und den internen Einsatz in Unternehmen**, auch an mehreren Arbeitsplätzen. Keine Registrierung, Aktivierung oder Abogebühren. Der Quellcode der Einzelplatzversion kann gemäß den [Nutzungsbedingungen](LICENSE.md) eingesehen werden.

**Bei aktiver Überwachung verarbeitet WarehouseFinder Tastatureingaben in anderen Anwendungen.** Beenden Sie die Überwachung vor der Eingabe vertraulicher Daten. Beachten Sie die Hinweise zum [Datenschutz](PRIVACY.md) und zum [Melden von Problemen](SECURITY.md).

© 2026 Liu Yonghui. Alle Rechte vorbehalten.
