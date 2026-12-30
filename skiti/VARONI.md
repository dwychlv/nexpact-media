# NexPact skitu varoņu reģistrs

Katram varonim ir VIENA definīcija `skiti/dzinejs.py` (`CHARACTERS`): krāsas, seja (`face`), mati, apģērbs, fons un balss.
Varonis visos skitos izskatās un skan vienādi. Neviens varonis nav cita pārkrāsojums: katram sava galvas forma, acis, uzacis, deguns, mute un pazīmes.

Kadrā varoni izsauc ar viņa vārdu kā ainu, piem. `("KLIENTS", "KLIENTS", "Tas arī viss?", 1.6, "worried")`.
Vecie īsie kodi joprojām strādā: `"A"` = ERVINS, `"B"` = KOLEGIS, `"C"` = INSPEKTORS.

| Vārds (aina) | Kas | Atšķirīgās pazīmes | Fons | ElevenLabs balss |
|---|---|---|---|---|
| ERVINS | Ervīns, galvenais varonis (pēc foto, apstiprināts) | ovāla seja, brūni mati ar uz augšu atsukātu priekšu, zilganpelēkas acis, melns džemperis | koka līstes + laterna | Chris `iP95p4xoKVk53GoZ742B` |
| KOLEGIS | Kolēģis | plata apaļa seja, lielas acis, plats deguns, pilnas lūpas, īsa bārda gar žokli, cirtaini mati, austiņas, zaļgana hūdija | birojs ar logiem | Roger `CwhRBWXzGAHq8TQ4Fs17` |
| INSPEKTORS | Inspektors / tehniķis | gara šaura seja, smagi plakstiņi, krunciņas, biezas sirmas ūsas, sirmi deniņi, balta ķivere, atstarojošā veste | durvis | Callum `N2lVS1w4EtoT3dr4eOWO` |
| JANIS | Jānis (nekad nav uz vietas) | kantains plats žoklis ar zoda bedrīti, blonds, saulesbrilles, havajiešu krekls | pludmale / pastkarte | Charlie `IKne3meq5aSn9XLyUdCD` |
| KLIENTS | Klients (vidēja vecuma uzņēmējs) | plata seja, kantainas brilles, sirmi atsukāti mati ar celiņu, uzvalks, tumši sarkana kaklasaite | birojs | Eric `cjVigY5qzO86Huf0OWal` |
| GRAMATVEDE | Grāmatvede | šaura seja, apaļas brilles, sarkanbrūni mati līdz pleciem, sinepju jaka | plaukti ar mapēm | Matilda `XrExE9yKIg1WjnnlVkGX` |
| JAUNAIS | Jaunais kolēģis | jauna šaura seja, lielas zaļas acis, vasarraibumi, izspūruši gaiši brūni mati, violets džemperis | birojs | Liam `TX3LPaxmHKxFdv7VOQHJ` |
| KAPTEINIS | Kuģa kapteinis (kuģu glābšanas aprīkojums) | balta pilna bārda un ūsas, smagi plakstiņi, kapteiņa cepure, tumši zila jaka ar zelta pogām | kuģa klājs | Brian `nPczCjzI2devNBz1zQrb` |
| MEISTARS | Vecais meistars (metroloģija, lifti) | plikpaurains ar sirmu matu loku, apaļas brilles, biezas ūsas, lielas ausis, darba kombinezons | darbnīca | Bill `pqHfZKP75CvOlQylNhV4` |
| tālrunis / sieviete bez tēla | — | — | — | Marta `OJnzRL2uKAiSCLcAg9fP` |
| aparāts (ugunsdzēšamais) | stāsta tēls | sk. `2026-12-28-aparats-gaida.py` | stūris | Will `bIHbv24MWmeRgasZH58o` ar `[high voice]` |

## Plānotie jaunie varoņi (izveido, kad pirmo reizi vajag)
- **PSIHOLOGS** (stāsts S5) un **MAMMA** (stāsts S10): vēl nav dzinējā; formātā v3 tos neievieš bez Ervīna ziņas. Izveido pēc noteikumiem zemāk, ar savu seju, fonu un brīvu ElevenLabs balsi, un ieraksti tabulā.

## Noteikumi
- **Formāts v3 (2026-12-30): vienmēr tas pats sastāvs - JĀNIS ir galvenais varonis, kopā ar Ervīnu, Kolēģi un Inspektoru.** Pārējos reģistra varoņus ņem tikai, ja stāsts bez viņiem nestrādā; jaunus varoņus neievieš bez Ervīna ziņas. Ja jauns varonis tomēr vajadzīgs, viņu pievieno `dzinejs.py` (`CHARACTERS` + krāsu/`face` definīcija) un ŠAJĀ tabulā ar pazīmēm, fonu un balsi, un no tā brīža viņš ir tieši tāds visos skitos.
- Jauns varonis nedrīkst būt esoša pārkrāsojums: atšķiras vismaz galvas forma (`hw`/`jaw`/`chin`/`chin_y`), acis (`eye_w`/`eye_h`/`lid`), deguns un viena redzama pazīme (mati, brilles, bārda, ūsas, cepure, vasarraibumi...). Krāsās neizmanto NexPact oranžo #E4551C.
- Varoņa izskatu, fonu un balsi starp skitiem NEKAD nemaina. Ja kaut kas jālabo, labo definīciju, un tas izlabojas visur.
- Balsis tikai ElevenLabs; balss katram varonim fiksēta šajā tabulā. Jaunam varonim izvēlas balsi ar `creative_list_voices` (vēlams premade), kas vēl nav aizņemta, un ieraksta tabulā.
- Pirms renderēšanas: `python3 skiti/varonu_lapa.py <png>` (visi reģistrētie varoņi 5 pagriezienos) un apskata.
