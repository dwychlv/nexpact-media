# NexPact skitu stils (Ervīna apstiprināts 2026-12-27)

Ikdienas reels tagad ir **pikseļu skits**: īss, sauss, absurds humors par darbu, kur termiņi, Excel un "viens cilvēks zina visu" noved līdz smieklīgai pēdējai frāzei. Paraugs: `skiti/stasti/2026-12-27-janis-zina.py` (Ervīnam patika).


## STILS: KVALITATĪVI 2D SKITI HD (Ervīna lēmums 2026-12-30)
Dzinējs pēc noklusējuma zīmē HD (`render(..., px=1)`): tās pašas low-poly formas un varoņi pilnā 1080x1920 ar gludām malām; rupjo pikseļu režīms (`px=4`) vairs netiek lietots. Mute kustas pēc īstās ElevenLabs balss skaļuma (lūpu sinhronizācija).
3D low-poly virziens (`skiti/3d/`, `2026-12-30-janis-3d.py`) NAV apstiprināts - neizmanto. Ikdienas video taisām ar 2D dzinēju (`dzinejs.py`).

## ELEVENLABS TIKAI BALSĪM (Ervīna rīkojums 2026-12-30)
ElevenLabs lieto TIKAI balsu ģenerēšanai. Attēlus un video ar ElevenLabs (vai citiem AI attēlu/video rīkiem) NEĢENERĒ. Vizuālo daļu taisām paši: 2D dzinējs (`dzinejs.py`) vai 3D low-poly (Blender, `skiti/3d/`).

## FORMĀTS v3 (Ervīna rīkojums 2026-12-30) — SVARĪGĀKS PAR VISU ZEMĀK
Ja kāds vecāks noteikums šajā failā ir pretrunā, der šis.
1. **Pirmajā sekundē kaut kas notiek** (nevis sakustas runājoša seja): zvana telefons, ienāk inspektors / klauvē pie durvīm, Jānis ir pludmalē, kaut kas nokrīt. Skaņas efekts tieši 0. sekundē.
2. **POV ir situācija, ko cilvēki atpazīst**, nevis mācība. Labi: "POV: termiņus zina tikai Jānis". Slikti: "POV: kā atgādināt par apkopi".
3. **Garums 12–15 s:** problēma → pagrieziens → sistēma → viens jautājums. 4–7 kadri, katrs 1,2–2,5 s.
4. **Vienmēr tas pats sastāvs: Jānis ir galvenais varonis**, kopā ar Ervīnu, Kolēģi un Inspektoru. Jaunus varoņus un jaunas tēmas katru reizi NEievieš (Klients, Grāmatvede u.c. tikai tad, ja stāsts bez viņiem nestrādā).
5. **Beigās viegli atbildams jautājums**, nevis "Raksti TERMIŅI" (13 reeliem 0 komentāru). Noklusēti: "Kurš jūsu uzņēmumā ir Jānis?". Varianti: "Kas pie jums notiek, kad Jānis ir atvaļinājumā?", "Cik jums ir Jāņu?". Jautājums ir beigu kadrā UN paraksta beigās.
6. **Katrā reelā viena lieta, ko pārsūtīt kolēģim:** joks, ko atpazīst katrs birojs, vai noderīgs fakts. Faktus NEizdomā (nekādu izdomātu statistiku) - ja nav pārbaudāma fakta, liec joku.
7. **Sistēmu rāda vienu reizi, 3–4 s, tuvu beigām** (zīmēts panelis, tikai "Ko drīkst solīt"). Pārējais laiks pieder stāstam, ne produktam.
- Beigu kadrs: ~2,5 s, jautājums Archivo Black 3 rindās (pēdējā oranža), zem tā mazs "NEXPACT". Bez "Raksti TERMIŅI".

## Izskats
- **PS2 / low-poly pikseļu stils.** Pasaule zīmēta ar plakaniem poligoniem 1080x1920 koordinātās, renderēta 270x480 un palielināta x4 ar rupjiem pikseļiem. Subtitri un POV teksts ir asi virsū.
- **Varoņi** (dzinējā `skiti/dzinejs.py`):
  - **A = Ervīns** (galvenais varonis, pēc Ervīna foto): īsi brūni mati ar uz augšu atsukātu priekšu, gaiša āda, zilganpelēkas acis, viegls smaids, melns džemperis ar apaļu kaklu. Fons: koka līstes + laterna.
  - **B = Kolēģis**: tumšāka āda, īsi cirtaini mati, austiņas ar mikrofonu, zaļgana hūdija. Fons: birojs ar logiem.
  - **C = Inspektors / tehniķis**: balta ķivere, atstarojošā veste, planšete. Fons: durvis.
  - **Jānis**: blonds, saulesbrilles, havajiešu krekls. Gandrīz nekad nav birojā (pludmalē, uz pastkartes).
  - **Visi varoņi, viņu sejas, foni un balsis ir `skiti/VARONI.md` (reģistrs) un `dzinejs.py` `CHARACTERS`.** Katram varonim sava seja (galvas forma, acis, uzacis, deguns, mute, pazīmes), ne pārkrāsojums.
  - ~~Katrā skitā savs varonis~~ - ATCELTS ar formātu v3: vienmēr tas pats sastāvs, Jānis galvenais. Varoņa izskatu un balsi starp skitiem nemaina.
- **Kompozīcija:** varonis lielā tuvplānā (`draw_char(..., 540, 975, 1.18)`), ķermenis sniedzas līdz ekrāna apakšai. POV teksts augšā (y 345-441), subtitri uz krūtīm zem zoda (sākot no y 1360, aug uz leju).
- **Kustības:** ātri griezieni (1,2-2,5 s kadrs), galvas pagriezieni (opts `turn`, `look_cam`), noliekšanās un kustība runājot, kamera rokās (neliela šūpošanās), "stare" tuvinājums kā reakcija, rakstīšana pie klaviatūras.
- **Krāsas:** NexPact oranžs #E4551C tikai VIENAM akcentam kadrā (atslēgas vārds subtitros, piem. "Jānis", vai viena detaļa kā līmlapiņa). Teksts #EDF0EF ar melnu kontūru.
- **Beigu kadrs:** tīrs NexPact melnais stils: Archivo Black virsraksts 3 rindās (pēdējā oranža) + Inter aicinājums + mazs "NEXPACT". Viens jautājums (formāts v3), nevis "Raksti TERMIŅI".

## Sērija "Dzirdēji par NexPact?" (no 2026-12-30)
Uzbūve katrai epizodei: (1) **rants** - kāds sūdzas par novecojušu darba kārtību (papīri, Excel, e-pasts, nav vēstures auditam), eskalē 2-3 replikās; (2) **mierīgais** - Ervīns (vai cits mierīgs tēls) ar kafiju klausās un māj; (3) **frāze** "Dzirdēji par NexPact?" + viena rinda, ko mēs darām; (4) **ekrāns** - pagriež datoru/telefonu, redzams shematisks panelis; (5) **pagrieziens** - negaidīta pēdējā frāze. Vide drīkst būt arī ārpus biroja (pirts, ezers, Jāņu ugunskurs, lifts, psihologa kabinets) - jaunas ainas zīmē plakano poligonu stilā un, ja noderēs vēlāk, pārcel uz `dzinejs.py`.

## Teksts un skaņa
- **Garums 12-15 s** (formāts v3), 4-7 kadri + ~2,5 s beigu kadrs ar jautājumu.
- **Pirmais kadrs:** POV teksts + pirmā replika redzama jau nultajā kadrā. Galvenā doma skaidra līdz 5. sekundei.
- **Subtitri** = replikas. Īsas (līdz ~25 rakstzīmēm), lai ietilpst 1-2 rindās; Inter Bold 80 px.
- **Balsis: TIKAI ElevenLabs (Ervīna rīkojums 2026-12-27). NEKAD espeak robotbalss un nekad jauktas balsis.**
  - Modelis `eleven_v4`, `generations_count` 1, viens ElevenLabs "flow" katram skitam (`creative_create_flow`).
  - Balsis (pilns saraksts ar jaunajiem varoņiem: `skiti/VARONI.md`): A = Ervīns -> **Chris** `iP95p4xoKVk53GoZ742B`; B = Kolēģis -> **Roger** `CwhRBWXzGAHq8TQ4Fs17`; C = Inspektors/tehniķis -> **Callum** `N2lVS1w4EtoT3dr4eOWO`; tālrunis/sieviete -> **Marta** (latviešu) `OJnzRL2uKAiSCLcAg9fP`; aparāts/smieklīgs tēls -> **Will** `bIHbv24MWmeRgasZH58o` ar `[high voice]`.
  - Emociju birkas kvadrātiekavās replikas sākumā (`[annoyed]`, `[whispers]`, `[sighs]`, `[excited]`, `[crying]`...). Subtitros birkas NERAKSTA.
  - **Bezmaksas plāns ļauj tikai VIENU ģenerēšanu vienlaikus.** Sūti replikas pa vienai: `creative_generate_speech` -> `creative_get_flow_run_status` līdz completed -> lejupielādē `download_url` ar curl uz `skiti/balsis/<stāsts>/vo_<kadra nr>.mp3` -> nākamā. Ja atbild "busy", pagaidi ~60 s (`sleep 60`) un mēģini to pašu repliku vēlreiz; kopā ne vairāk kā ~12 mēģinājumi skitam.
  - Renderē ar `BALSIS=skiti/balsis/<stāsts>`. Dzinējs pats apstājas ar kļūdu, ja kādai replikai trūkst balss.
  - Ja ElevenLabs nav pieejams vai visas balsis nesanāk: renderē BEZ balsīm (tikai subtitri + skaņas efekti, `BALSIS` neuzstāda) un to pasaki atskaitē. Robotbalsi neizmanto nekad.
- **Skaņa (Ervīna rīkojums 2026-12-30):** NAV fona mūzikas/ritma un NAV klikšķu pie subtitru maiņām vai tikšķu (dzinējā izslēgts: `music=False`, `text_tick=False` - neieslēdz). Tikai balsis + jēgpilni skaņas efekti ainā (klauvējiens, zvans, lifta raustiens, tvaika šņāciens). Nekādas licencētas mūzikas.
- **Struktūra:** situācija -> atkārtojums, kas eskalē (piem. "Jānis zina" 3x) -> pagrieziens/negaidīta pēdējā frāze -> beigu kadrs ar aicinājumu. Joks balstās uz ĪSTU sāpi (termiņi, Excel, viens cilvēks zina, papīrs, e-pasts kā sistēma, nav vēstures auditam), nevis uz klienta izsmiešanu.

## Stingrie noteikumi (no `nexpact-saturs` + Ervīna rīkojumiem)
- Nav cenas. Nav neviena īsta klienta nosaukuma (arī ne no piedāvājumu dokumentiem). Nav "tahogrāfu".
- **Pozicionējums (Ervīna rīkojums 2026-12-30): NexPact taisa darba pārvaldības sistēmas JEBKURAM uzņēmumam un jebkurai nišai, pēc viņa paša darba procesa.** Nozaru saraksta ierobežojums vairs NEDER. Skitos uzņēmums parasti ir vispārīgs ("firma", "birojs", "komanda"); ja nosauc konkrētu nozari, neizdomā tās likumus, ciklus vai skaitļus (nav "tahogrāfu"). Ugunsdrošība vairs nav galvenā tēma.
- Īpaši "Dzirdēji par NexPact?" sērijā: kanoniskā frāze "Dzirdēji par NexPact? Viņi taisa darba pārvaldības sistēmas pēc tava darba procesa."
- **Ko drīkst solīt par sistēmu (vispārīgie stāsti):** viss vienā sistēmā; darbi, termiņi un vēsture vienuviet; redzams visai komandai (kurš ko dara); veidota pēc uzņēmuma darba procesa; strādā datorā un telefonā. Ekrānā rāda shematisku paneli (rindas, statusa čipi, sadaļas kā "Šonedēļ"), bez sīka teksta un izdomātiem datiem. Konkrētas funkcijas (rēķini, VID EDS, noliktava, e-pasta atgādinājumi 30/14/7, audita žurnāls u.c.) rādi TIKAI stāstos, kas atzīmēti ar konkrēto sistēmu no `STASTI.md` "Apstiprinātās funkcijas". Nesoli neko vairāk.
- Produktu sauc "sistēma". Godīgums ir solījums ("Godīga atbilde jau pirmajā sarunā"), ne atteikums.
- Gramatiku pārlasi vārdu pa vārdam (ģenitīvs pēc skaitļa, "sekot līdzi").

## Kā uztaisīt jaunu skitu
1. Paņem nākamo stāstu ar statusu `gaida` no `skiti/STASTI.md`.
2. Uzraksti scenāriju kā tekstu (POV rinda + visas replikas + beigu kadra teksts) un pārlasi kopā: vai joks strādā, vai eskalācija ir, vai pēdējā frāze ir negaidīta.
3. Izveido `skiti/stasti/GGGG-MM-DD-<isais-nosaukums>.py` pēc parauga faila. Jaunus rekvizītus/ainas zīmē kā funkcijas `scenes={"nosaukums": f(ctx, t, rel, info)}` tajā pašā plakano poligonu stilā (`poly`, `oct_`, `draw_char`). Ja aina noderēs vēlāk, pārcel to uz `dzinejs.py`.
4. Ģenerē ElevenLabs balsis (sk. "Balsis") uz `skiti/balsis/<fails bez .py>/`, tad `BALSIS=skiti/balsis/<fails bez .py> python3 skiti/stasti/<fails>.py reels/GGGG-MM-DD-skits-<nosaukums>.mp4`. Stāsta skriptā `__main__` daļu ņem no parauga (tā nolasa `BALSIS` mapi un padod `voice_files`).
5. Pārbaude (arī skaņa: `ffmpeg -i fails.mp4 -af volumedetect -vn -f null -` - jābūt dzirdamam audio; balsis tikai ElevenLabs): izvelc kadrus ar `ffmpeg -ss T -i ... -frames:v 1`, apskati vismaz pirmo, vienu vidū un beigu kadru (garumzīmes, subtitri neaizsedz seju, viens oranžs akcents). `ffprobe`: 1080x1920, 30 fps, 12-15 s, ir audio. Vēlams < 8 MB.
6. Vāks: pirmais kadrs kā PNG.

## Varoņu zīmēšanas labojumi (2026-12-28)
- Galvas pagrieziens (`turn`): galvaskauss un mati kustas KOPĀ (`turn*6`), sejas daļas tālāk (`turn*34`); gaismas/ēnas šķautne seko degunam; auss pagrieziena pusē sašaurinās. Matus nekad nebīda atsevišķi no galvas, citādi matu līnija noslīd.
- Matu sānu galiem jāpieguļ galvas malai (x ±205), nevis jāizlec ārā.
- Kolēģa austiņām divas austiņu kapsulas; loks beidzas uz tām, ne gaisā.
- Inspektora ķiveres nags ir pietiekami augstu, lai uzacis (arī "worried") nekad nepazūd zem tā.
- Kalendāra/etiķešu tekstu samazina, lai tas ietilpst kartītē (nekad nepārsniedz malu).
- Aparāta "happy" uzacis ir paceltas un līdzenas; uz leju pret vidu slīpas uzacis nozīmē dusmas.

## Varoņu zīmēšanas labojumi (2026-12-29)
- Aparāta putekļi nekrīt uz sejas (acis/mute): pelēki plankumi uz acīm izskatās pēc liekām zīlītēm.
- Zirnekļa mazbērni ir pa labi no aparāta korpusa (ne aiz tā) un ar kājiņām, lai nav tikai punktu rinda.
- Viens oranžs akcents kadrā attiecas arī uz rekvizītiem: ja subtitros ir oranžs vārds, sistēmas ekrāna "tuvākā termiņa" čips ir dzeltens, nevis oranžs.

## Varoņu zīmēšanas labojumi (2026-12-30)
- Rekvizīti ainas augšā (telefons, ekrāns, kartīte) sākas zemāk par y ≈ 470, lai POV teksts (y 345-441) tos neaizsedz; apakšā tie beidzas virs y ≈ 1290 (subtitri).
- Ja varoņa roka tur rekvizītu, krāsas ņem no varoņa definīcijas (piem. `KLIENTS["skin"]`, `KLIENTS["top"]`).

## Pilna auguma varoņi (2026-12-30, v2)
- `draw_full(ctx, c, x, feet_y, s=0.4, ..., arms="down"|"phone"|"cross")`: pilnam augumam ir SAVS ķermenis (pleci, krūtis, josta, gurni, kājas ar ceļiem, apavi, rokas ar elkoņiem, ēna zem kājām) un apģērba detaļas pēc `top_style`. Galva nāk no `draw_char(..., body=False)` ar to pašu definīciju, tāpēc seja sakrīt ar tuvplānu.
- NEKAD neizmanto tuvplāna rumpi (`draw_char` ar body=True) pilnam augumam - tas uz leju paplašinās trapecē un izskatās pēc kleitas.
- Bikses un apavi katram varonim fiksēti `PANTS` / `SHOES`.
- Divi varoņi blakus: s = 0.4, x ≈ 300 un 780, pēdas y ≈ 1840 (galvas augša ≈ 620, zem POV teksta).
- Jauc plāno kadru ar vieglu pietuvinājumu runātājam (1.3-1.4x, centrs y ≈ 560), lai abi paliek kadrā un tablo/rekvizīti nepalien zem POV. Paraugs: `skiti/stasti/2026-12-30-lifts.py`.
- Pārbaude: visi reģistra varoņi pilnā augumā visās trīs pozās, pikseļoti kā video.

## Ervīna aizrādījumi 2026-12-30 (obligāti katram skitam)
- **Profesionāls izskats, viss labi uzģenerēts:** detalizēti foni (gaisma, ēnas, perspektīva, materiāli), nevis tukšas plaknes; katram kadram jāizskatās kā pabeigtam, ne melnrakstam.
- **Pilns augums tikai ar `draw_full` v2** (īsts ķermenis). Rumpis nekad neizskatās pēc kleitas/trapeces; rokas atšķiras no apģērba (gaisma/ēna), telefons pie auss ar saliektu roku.
- **Kompozīcija:** jauc plāno pilna auguma kadru (vide, fiziskais joks) ar tuvplāniem/pietuvinājumiem replikām.
- **Skaņa:** nav fona mūzikas/ritma, nav klikšķu. Tikai ElevenLabs balsis + jēgpilni ainas efekti.
- **Sērija "Dzirdēji par NexPact?"** un pozicionējums "jebkuram uzņēmumam" (sk. augstāk); ugunsdrošība vairs nav galvenā tēma.
- Sakrustotām rokām gaismas pastiprinājums tikai tumšam apģērbam (citādi gaišs apģērbs izgaismojas neonā).
- **Pārbaude:** `varonu_lapa.py` izveido arī `_pilns.png` (visi varoņi pilnā augumā 3 pozās) - apskati abas lapas.

## Guļus poza (2026-12-30)
- `draw_recline(ctx, c, hip_x, hip_y, s=0.34, ..., phone=True)` - varonis pilnā augumā atlaidies sauļošanās krēslā (sāna skats), tas pats ķermenis un seja no definīcijas; atgriež galvas centru (kamerai/efektiem). Paraugs: `skiti/stasti/2026-12-30-janis-atvalinajuma.py` (plāns kadrs z=1, zvanos kamera pietuvojas sejai līdz 2x).
- Ainas fonu zīmē ar rezervi (±600 px), lai pietuvinājumā un kameras šūpošanā nerodas melnas malas.

## Varoņu zīmēšanas labojumi (2026-12-31, J2 "Jāņa parole")
- Kolēģis zvana caur SAVĀM austiņām ar mikrofonu (no definīcijas), nevis ar telefonu rokā - telefons pie auss pāri austiņām izskatās nepareizi.
- Rokas pie klaviatūras (skats pār plecu): klaviatūra un plaukstas zem subtitriem (y ≈ 1540), piedurknes slīpi no kadra apakšējiem stūriem. Vertikālas piedurknes no apakšas izskatās pēc stabiem, un subtitri aizsedza plaukstas.
- Ervīna fona laterna ir oranža: sistēmas kadrā (kur tuvākā termiņa čips ir oranžs) fonu zīmē bez laternas (`wood_no_lantern` J2 skriptā), lai kadrā ir tikai viens oranžs akcents.
- ElevenLabs balsis bieži ir lēnas (skits pāri 15 s): oriģinālu glabā `balsis/<stāsts>/orig/`, video lieto to pašu ierakstu ar `atempo=1.25` un saīsinātām pauzēm (`silenceremove`). Balss tā pati, mainās tikai temps.
- Jānis sauļošanās krēslā (`draw_recline`, J1 `scene_janis`): replikas kadrā lieto plāno kadru `zoom` 1.0. Jau ar 1.15 nogriežas kājas, ar 1.5–1.7 - puse ķermeņa (Ervīns 2026-12-31: "pusnogriezts ķermenis"). Ja vajag tuvplānu, tad tikai sejai (≥2.0, galva centrā), nevis pusķermenis.

## Varoņu zīmēšanas labojumi (2027-01-01, J3 "Inspektors pie durvīm")
- Varoņu lapā (tuvplāni un pilns augums) kļūdu nebija.
- Zīme uz krēsla atzveltnes plānā kadrā jāliek augšā (virs y ≈ 1280): ar pietuvinājumu ap y 900 zīme noslīdēja zem subtitriem. Pietuvinājuma centru plānajos kadros ar rekvizītu krēsla augstumā liek y ≈ 1150 un zoom ≤ 1.15.
- Durvju aina (`scene_durvis` J3 skriptā): klauvējiena viļņi redzami jau 0. kadrā, durvis atveras 0,2–0,5 s, Inspektors pilnā augumā (`draw_full`) gaitenī; vērtni zīmē PĒC varoņa (tā ir priekšā).

## Varoņu zīmēšanas labojumi (2027-01-02, J4 "Jānis aiziet")
- Varoņu lapā (tuvplāni un pilns augums) kļūdu nebija.
- Uzraksts uz mazas mapes/etiķetes (plānā kadrā, mērogs ~0.7): Archivo Black ≤ 21 px un etiķete platāka par tekstu; ar 27 px "TERMIŅI" izgāja ārpus etiķetes.
- Kaste rokās pilnā augumā: `arms="down"`, kaste priekšā rumpim (y ≈ 780–980 varoņa koordinātās), plaukstas kā ovāli uz kastes sāniem no varoņa `skin`. Paraugs `box()` J4 skriptā.
- Balsis: `orig/` + `silenceremove` (pauzes >0,25 s) + `atempo=1.15`; ar 4 replikām un 1,6 s kadriem skits bija 11,6 s, tāpēc bezvārdu darbības kadram (mapes atdošana) dod ~2 s.
