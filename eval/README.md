# ຮູບສຳລັບການປະເມີນຜົນ

ຮູບໃນ `eval/data/` ໃຊ້ສະເພາະການທົດສອບທາງວິຊາການຂອງ Visage ໃນເຄື່ອງທ້ອງຖິ່ນເທົ່ານັ້ນ.
ຮູບເຫຼົ່ານີ້ **ບໍ່ຖືກ commit** ເຂົ້າ Git (ເບິ່ງ `.gitignore`) ແລະ ບໍ່ຖືກແຈກຢາຍຄືນ.

## T-007 — ກວດຄົນດຽວກັນ/ຄົນລະຄົນ (2026-12-09)

ດາວໂຫຼດຈາກ Wikimedia Commons ເມື່ອ 2026-12-09.

| ໄຟລ໌ | ບຸກຄົນ | ແຫຼ່ງທີ່ມາ | ຜູ້ຂຽນ | ອາະສິດ |
|---|---|---|---|---|
| `t007_obama_2012.jpg` | Barack Obama | [File:President Barack Obama.jpg](https://commons.wikimedia.org/wiki/File:President_Barack_Obama.jpg) | Pete Souza (Official White House Photo) | ສາທາລະນະສົມບັດ |
| `t007_obama_2009.jpg` | Barack Obama | [File:Official portrait of Barack Obama.jpg](https://commons.wikimedia.org/wiki/File:Official_portrait_of_Barack_Obama.jpg) | Pete Souza | CC BY 3.0 |
| `t007_biden_2021.jpg` | Joe Biden | [File:Joe Biden presidential portrait.jpg](https://commons.wikimedia.org/wiki/File:Joe_Biden_presidential_portrait.jpg) | Adam Schultz | ສາທາລະນະສົມບັດ |

ຮູບພາຍໃຕ້ CC BY 3.0 ຖືກອ້າງອີງຂ້າງເທິງຕາມທີ່ອາະສິດກຳນົດ.

## T-059 — ຊຸດປະເມີນຜົນ (2026-12-10)

ເກັບກຳຈາກ Wikimedia Commons (ສາທາລະນະສົມບັດ / ອາະສິດ CC). ໄຟລ໌ທີ່ຜະລິດ
ຈາກຕົ້ນສະບັບຖືກຕັດດ້ວຍ Pillow ແລະ ສະແດງວ່າ **derived**
ຂ້າງລຸ່ມ; ບໍ່ມີການແກ້ໄຂອື່ນ. `eval/ground_truth.json` ລາຍຊື່ຕົວຕົນ
ຂອງທຸກໜ້າທົດສອບ (`__unknown__` = ບຸກຄົນທີ່ບໍ່ໄດ້ລົງທະບຽນໃນຄັງຮູບ).

### ຄັງຮູບ — ຕົວຕົນທີ່ລົງທະບຽນ (3 ຮູບອ້າງອິງຕໍ່ຄົນ)

| ຕົວຕົນ | ຮູບອ້າງອິງ |
|---|---|
| Barack Obama | `t007_obama_2009.jpg`, `t007_obama_2012.jpg`, `ref_obama_3b.jpg` |
| Joe Biden | `t007_biden_2021.jpg`, `ref_biden_2013.jpg`, `ref_biden_3c.jpg` (derived) |
| Angela Merkel | `ref_merkel_2016.jpg`, `ref_merkel_2019.jpg`, `ref_merkel_summit.jpg` |

### ຮູບທົດສອບ

| ໄຟລ໌ | ໜ້າທີ່ຄາດວ່າຈະພົບ | ເງື່ອນໄຂ |
|---|---|---|
| `test_obama_dnc.jpg` | Barack Obama | ໜ້າຊື່, ກຳລັງເວົ້າ, ອ້າປາກ |
| `test_biden_glasses.jpg` | Joe Biden | ໃສ່ແວ່ນກັນແດດ, ຫົວລົງເລັກນ້ອຍ |
| `test_merkel_2019.jpg` | Angela Merkel | ມຸມສາມສ່ວນສີ່, ກຳລັງເວົ້າ |
| `test_group_oval.jpg` | Barack Obama, Joe Biden | ຮູບໝູ່, ສອງໜ້າ |
| `test_trump.jpg` | `__unknown__` | ຮູບຄົນໜ້າຊື່, ບໍ່ໄດ້ລົງທະບຽນ |
| `test_putin.jpg` | `__unknown__` | ຮູບຄົນມຸມສາມສ່ວນສີ່, ບໍ່ໄດ້ລົງທະບຽນ |

ກວດສອບດ້ວຍ `buffalo_s` ເມື່ອ 2026-12-10: ທຸກຮູບອ້າງອິງໃຫ້ຜົນ
ໜ້າດຽວເທົ່ານັ້ນ; ຮູບທົດສອບໃຫ້ຜົນ 1, 1, 1, 2, 1 ແລະ 1 ໜ້າຕາມລຳດັບ,
ກົງກັບ ground truth.

### ແຫຼ່ງທີ່ມາ ແລະ ອາະສິດ — ໄຟລ໌ທີ່ໃຊ້ໃນຊຸດ

| ໄຟລ໌ | ແຫຼ່ງທີ່ມາ | ຜູ້ຂຽນ | ອາະສິດ |
|---|---|---|---|
| `ref_obama_3b.jpg` | [File:President Barack Obama (10733980853).jpg](https://commons.wikimedia.org/wiki/File:President_Barack_Obama_(10733980853).jpg) | US Department of Labor | ສາທາລະນະສົມບັດ |
| `ref_biden_2013.jpg` | [File:Joe Biden official portrait 2013 (cropped) 3.jpg](https://commons.wikimedia.org/wiki/File:Joe_Biden_official_portrait_2013_(cropped)_3.jpg) | The White House | ສາທາລະນະສົມບັດ |
| `ref_biden_3c.jpg` (derived ຈາກ `test_group_walking.jpg`) | [File:Joe Biden and Barack Obama walking.jpg](https://commons.wikimedia.org/wiki/File:Joe_Biden_and_Barack_Obama_walking.jpg) | The White House | ສາທາລະນະສົມບັດ |
| `ref_merkel_2016.jpg` | [File:Angela Merkel 2016.jpg](https://commons.wikimedia.org/wiki/File:Angela_Merkel_2016.jpg) | EPP (European People's Party, Flickr) | CC BY 2.0 |
| `ref_merkel_2019.jpg` | [File:Angela Merkel 2019 cropped.jpg](https://commons.wikimedia.org/wiki/File:Angela_Merkel_2019_cropped.jpg) | Raimond Spekking | CC BY-SA 4.0 |
| `ref_merkel_summit.jpg` | [File:Angela Merkel. Tallinn Digital Summit.jpg](https://commons.wikimedia.org/wiki/File:Angela_Merkel._Tallinn_Digital_Summit.jpg) | EU2017EE Estonian Presidency | CC BY 2.0 |
| `test_obama_dnc.jpg` | [File:Barack Obama 2016 DNC (cropped2).jpg](https://commons.wikimedia.org/wiki/File:Barack_Obama_2016_DNC_(cropped2).jpg) | VOA | ສາທາລະນະສົມບັດ |
| `test_biden_glasses.jpg` | [File:President Joe Biden wears his aviator sunglasses while working at the Resolute Desk (53235198805).jpg](https://commons.wikimedia.org/wiki/File:President_Joe_Biden_wears_his_aviator_sunglasses_while_working_at_the_Resolute_Desk_(53235198805).jpg) | The White House | ສາທາລະນະສົມບັດ |
| `test_merkel_2019.jpg` | [File:Angela Merkel 2019.jpg](https://commons.wikimedia.org/wiki/File:Angela_Merkel_2019.jpg) | Kristof Roomp | CC0 |
| `test_group_oval.jpg` | [File:Barack Obama jokes with Joe Biden in the Oval Office, Feb. 9, 2015.jpg](https://commons.wikimedia.org/wiki/File:Barack_Obama_jokes_with_Joe_Biden_in_the_Oval_Office,_Feb._9,_2015.jpg) | The White House | ສາທາລະນະສົມບັດ |
| `test_trump.jpg` | [File:Donald Trump official portrait.jpg](https://commons.wikimedia.org/wiki/File:Donald_Trump_official_portrait.jpg) | Shealeah Craighead | ສາທາລະນະສົມບັດ |
| `test_putin.jpg` | [File:Vladimir Putin 2018.jpg](https://commons.wikimedia.org/wiki/File:Vladimir_Putin_2018.jpg) | Kremlin.ru | CC BY 4.0 |

ໄຟລ໌ CC BY / CC BY-SA ຖືກອ້າງອີງຂ້າງເທິງຕາມທີ່ອາະສິດກຳນົດ.

### ດາວໂຫຼດແລ້ວແຕ່ບໍ່ໄດ້ໃຊ້

ເກັບໄວ້ໃນ `eval/data/` (git-ignored) ແຕ່ບໍ່ລວມໃນຊຸດ:

| ໄຟລ໌ | ເຫດຜົນ | ແຫຼ່ງທີ່ມາ | ຜູ້ຂຽນ | ອາະສິດ |
|---|---|---|---|---|
| `ref_obama_3.jpg` | ເງົາຈາກດ້ານຫຼັງ, ບໍ່ມີໜ້າ | [File:Barack Obama keeps dry.jpg](https://commons.wikimedia.org/wiki/File:Barack_Obama_keeps_dry.jpg) | Pete Souza | ສາທາລະນະສົມບັດ |
| `ref_biden_3.jpg` | ມີໜ້າຢູ່ພື້ນຫຼັງຫຼາຍ | [File:Joe Biden in Baghdad - 2016-04-28.jpg](https://commons.wikimedia.org/wiki/File:Joe_Biden_in_Baghdad_-_2016-04-28.jpg) | The White House | ສາທາລະນະສົມບັດ |
| `ref_biden_3b.jpg` | ໜ້າເລັກເກີນໄປສຳລັບຮູບອ້າງອິງທີ່ໜ້າເຊື່ອຖື | [File:Joe Biden speaking at the Grand Canyon.jpg](https://commons.wikimedia.org/wiki/File:Joe_Biden_speaking_at_the_Grand_Canyon.jpg) | David Lienemann | ສາທາລະນະສົມບັດ |
| `ref_merkel_2017.jpg` | ມີໜ້າທີສອງຢູ່ດ້ານໜ້າ | [File:Angela Merkel 2017.jpg](https://commons.wikimedia.org/wiki/File:Angela_Merkel_2017.jpg) | European People's Party | CC BY 2.0 |
| `test_merkel_summit.jpg` | ດາວໂຫຼດຊ້ຳກັບ `ref_merkel_summit.jpg` | [File:Angela Merkel. Tallinn Digital Summit.jpg](https://commons.wikimedia.org/wiki/File:Angela_Merkel._Tallinn_Digital_Summit.jpg) | EU2017EE Estonian Presidency | CC BY 2.0 |
| `test_group_walking.jpg` | ມີຄົນຢູ່ພື້ນຫຼັງ; ເກັບໄວ້ເປັນຕົ້ນສະບັບຂອງການຕັດ Biden | [File:Joe Biden and Barack Obama walking.jpg](https://commons.wikimedia.org/wiki/File:Joe_Biden_and_Barack_Obama_walking.jpg) | The White House | ສາທາລະນະສົມບັດ |
| `test_group_obama_biden.jpg` | ຮູບຕັດທີ່ຜະລິດຈາກຮູບ walking; ຍັງມີໜ້າຂອງຄົນອ້ອມຂ້າງ | [File:Joe Biden and Barack Obama walking.jpg](https://commons.wikimedia.org/wiki/File:Joe_Biden_and_Barack_Obama_walking.jpg) | The White House | ສາທາລະນະສົມບັດ |

## ສື່ສຳລັບການສາທິດ (2026-12-11)

ດາວໂຫຼດຈາກ Wikimedia Commons ສຳລັບການນຳສະເໜີ; ຢູ່ໃນ `eval/data/demo/`
(git-ignored). ວິດີໂອຖືກຕັດ ແລະ ເຂົ້າລະຫັດຄືນເປັນ VP8/WebM ດ້ວຍ OpenCV
(ບໍ່ມີສຽງ; ຕົ້ນສະບັບເກັບໄວ້ `*_source.webm`) — ຖືກໝາຍ **derived** ຂ້າງລຸ່ມ.

| ໄຟລ໌ | ໃຊ້ໃນການສາທິດ | ແຫຼ່ງທີ່ມາ | ຜູ້ຂຽນ | ອາະສິດ | ໝາຍເຫດ |
|---|---|---|---|---|---|
| `demo/demo_obama_connected_20s.webm` | ວິດີໂອ: Obama | [File:Raw Video- President Obama Records a Video Before Speaking on ConnectED.webm](https://commons.wikimedia.org/wiki/File:Raw_Video-_President_Obama_Records_a_Video_Before_Speaking_on_ConnectED.webm) | Obama White House (YouTube) | ສາທາລະນະສົມບັດ | derived: 20 s ທຳອິດ |
| `demo/demo_merkel_renzi_20s.webm` | ວິດີໂອ: Merkel + Unknown | [File:Berlino, Matteo Renzi incontra Angela Merkel.webm](https://commons.wikimedia.org/wiki/File:Berlino,_Matteo_Renzi_incontra_Angela_Merkel.webm) | Palazzo Chigi (YouTube) | CC BY 3.0 | derived: 8–28 s |
| `demo/demo_group_biden_merkel_handshake.jpg` | ຮູບໝູ່: Biden + Merkel | [File:Vice President Joe Biden and German Chancellor Angela Merkel shake hands (8447917246).jpg](https://commons.wikimedia.org/wiki/File:Vice_President_Joe_Biden_and_German_Chancellor_Angela_Merkel_shake_hands_(8447917246).jpg) | usbotschaftberlin (Flickr), US Department of State | ສາທາລະນະສົມບັດ | ຕົ້ນສະບັບ |
| `demo/demo_group_biden_merkel.jpg` | ຮູບໝູ່: ປິດຊຸດ (Merkel + Unknown) | [File:President Joe Biden meets with German Chancellor Angela Merkel at the G7 Summit.jpg](https://commons.wikimedia.org/wiki/File:President_Joe_Biden_meets_with_German_Chancellor_Angela_Merkel_at_the_G7_Summit.jpg) | Adam Schultz, The White House | ສາທາລະນະສົມບັດ | ຕົ້ນສະບັບ |
| `demo/visage-demo-walkthrough.webm` | ວິດີໂອສາທິດແອັບ (~56 s, 1280×720) | ບັນທຶກໜ້າຈໍ Visage ດ້ວຍ Playwright (`frontend/e2e/demo-video.spec.ts`) | ຜູ້ຂຽນໂຄງການ | — | derived: ສະແດງຮູບ/ຄລິບ demo ຂ້າງເທິງ; ບໍ່ມີສຽງ |
| `demo/visage-demo-walkthrough-narrated.webm` | ວິດີໂອສາທິດ + ສຽງອະທິບາຍ (EN) | ດຽວກັນ + Windows SAPI TTS | ຜູ້ຂຽນໂຄງການ | — | derived: narration ພາສາອັງກິດ (TTS, ບໍ່ແມ່ນສຽງຄົນ), mux ດ້ວຍ PyAV; VP9 + Opus |
| `demo/visage-demo-walkthrough-narrated.mp4` | ວິດີໂອສາທິດ + ສຽງ (EN, ສຳລັບ PowerPoint) | ດຽວກັນ | ຜູ້ຂຽນໂຄງການ | — | derived: H.264 + AAC, 55.6 s, 3.0 MB |
| `demo/visage-demo-walkthrough-narrated-lao.webm` | ວິດີໂອສາທິດ + ສຽງອະທິບາຍລາວ | ດຽວກັນ + edge-tts (`lo-LA-ChanthavongNeural`) | ຜູ້ຂຽນໂຄງການ | — | derived: TTS ລາວ (online), VP9 + Opus, 55.6 s |
| `demo/visage-demo-walkthrough-narrated-lao.mp4` | ວິດີໂອສາທິດ + ສຽງລາວ (ສຳລັບ PowerPoint) | ດຽວກັນ | ຜູ້ຂຽນໂຄງການ | — | derived: H.264 + AAC, 55.6 s, 3.1 MB |

### ຟຸດບອນ (ເພີ່ມ 2026-12-11)

| ໄຟລ໌ | ໃຊ້ໃນການສາທິດ | ແຫຼ່ງທີ່ມາ | ຜູ້ຂຽນ | ອາະສິດ | ໝາຍເຫດ |
|---|---|---|---|---|---|
| `demo/demo_football_barcelona_2008.jpg` | ຮູບທີມ Barcelona 2008/09 (11 ຄົນ) | [File:AlineaciónFCBarcelona2008.JPG](https://commons.wikimedia.org/wiki/File:Alineaci%C3%B3nFCBarcelona2008.JPG) | Elemaki (ຂໍໃຫ້ເຄຣດິດ José Porras) | CC BY 3.0 | ຕົ້ນສະບັບ; ກວດພົບ 12 ໜ້າ |
| `demo/demo_football_barcelona_2008_zoom.jpg` | ທົດລອງ (ບໍ່ໄດ້ໃຊ້) | ດຽວກັນ | ດຽວກັນ | CC BY 3.0 | derived: ຕັດ (250,120)-(850,620) ແລ້ວຂະຫຍາຍ 2× |
| `demo/demo_football_trio_psg.jpg` | ຮູບທີມ PSG: Messi, Mbappé, Neymar | [File:Mbappe Messi Neymar.jpg](https://commons.wikimedia.org/wiki/File:Mbappe_Messi_Neymar.jpg) | Bigmatbasket | CC BY-SA 4.0 | ຕົ້ນສະບັບ; 3 ໜ້າ, ຮູ້ຈັກທັງໝົດ |
| `demo/demo_ref_messi.jpg` | ຮູບອ້າງອິງ Messi | [File:Lionel Messi 20180626.jpg](https://commons.wikimedia.org/wiki/File:Lionel_Messi_20180626.jpg) | Кирилл Венедиктов | CC BY-SA 3.0 | 1 ໜ້າ |
| `demo/demo_ref_mbappe.jpg` | ຮູບອ້າງອິງ Mbappé | [File:Kylian Mbappé 2018.jpg](https://commons.wikimedia.org/wiki/File:Kylian_Mbapp%C3%A9_2018.jpg) | Антон Зайцев | CC BY-SA 3.0 | 1 ໜ້າ |
| `demo/demo_ref_neymar.jpg` | ຮູບອ້າງອິງ Neymar | [File:Bra-Cos (1) (cropped).jpg](https://commons.wikimedia.org/wiki/File:Bra-Cos_(1)_(cropped).jpg) | Кирилл Венедиктов | CC BY-SA 3.0 | 1 ໜ້າ |
| `demo/demo_ref_xavi.jpg` | ຮູບອ້າງອິງ Xavi (ບໍ່ໄດ້ໃຊ້) | [File:Xavi Hernandez (31521652051).jpg](https://commons.wikimedia.org/wiki/File:Xavi_Hernandez_(31521652051).jpg) | Doha Stadium Plus Qatar | CC BY 2.0 | 1 ໜ້າ |
| `demo/demo_ref_puyol.jpg` | ຮູບອ້າງອິງ Puyol (ບໍ່ໄດ້ໃຊ້) | [File:Carles Puyol 2011.jpg](https://commons.wikimedia.org/wiki/File:Carles_Puyol_2011.jpg) | Christopher Johnson | CC BY-SA 2.0 | 1 ໜ້າ |
| `demo/demo_football_messi_suarez.jpg` | ທົດລອງ (ບໍ່ໄດ້ໃຊ້) | [File:Messi & Suarez.jpg](https://commons.wikimedia.org/wiki/File:Messi_%26_Suarez.jpg) | cchana | CC BY-SA 2.0 | ໜ້າເລັກ (~55 px), ຈັບຄູ່ບໍ່ໄດ້ |

ຜົນທີ່ຄາດວ່າຈະເຫັນ:

- `demo_football_trio_psg.jpg` ກັບ 3 ຮູບອ້າງອິງຂ້າງເທິງ — ຮູ້ຈັກທັງສາມ:
  Messi 0.591, Mbappé 0.540, Neymar 0.471 (3/3).
- `demo_football_barcelona_2008.jpg` — ກວດພົບ 12 ໜ້າ ແຕ່ **ທຸກໜ້າເປັນ "ບໍ່ຮູ້ຈັກ"**:
  ໜ້າມີພຽງ 37–42 px, ຄຸນນະພາບບໍ່ພຽງພໍສຳລັບ embedding (ຂໍ້ຈຳກັດທີ່ດີສຳລັບການສອນ
  ເລື່ອງຄວາມລະອຽດຂອງຮູບ). ການຂະຫຍາຍພາບບໍ່ຊ່ວຍເພາະຂໍ້ມູນເດີມມີຈຳກັດ.

### ຄລິບທົດສອບ (ເພີ່ມ 2026-12-12)

| ໄຟລ໌ | ໃຊ້ໃນການສາທິດ | ແຫຼ່ງທີ່ມາ | ຜູ້ຂຽນ | ອາະສິດ | ໝາຍເຫດ |
|---|---|---|---|---|---|
| `demo/demo_football_u17_10s.webm` | ຄລິບຟຸດບອນຈິງສຳລັບທົດສອບໜ້າ Video | [File:2018 FIFA U-17 Women's World Cup - New Zealand vs Canada - 22.webm](https://commons.wikimedia.org/wiki/File:2018_FIFA_U-17_Women%27s_World_Cup_-_New_Zealand_vs_Canada_-_22.webm) | NaBUru38 | CC BY-SA 4.0 | ຕົ້ນສະບັບ VP9 WebM, 1280×720, 10.0 s; ກວດພົບ 1–2 ໜ້າໃນຊ່ວງ 0–4 s (ໜ້າ ~30 px) |
| `demo/demo_mbappe_6s.webm` | ຄລິບ Mbappé (ເບີ 10) ໃນນັດ Real Madrid v Juventus, UCL 22 ຕຸລາ 2025 | [File:Kylian Mbappe at Real Madrid's UEFA Champions League game versus Juventus Turin on 22 October 2025 (video).webm](https://commons.wikimedia.org/wiki/File:Kylian_Mbappe_at_Real_Madrid%27s_UEFA_Champions_League_game_versus_Juventus_Turin_on_22_October_2025_(video).webm) | SdHb | CC BY-SA 4.0 | derived: ຕັດ (200,800)–(1800,1700) ຈາກ 2160×3840 ແລ້ວຫຼຸດເປັນ 1600×900, VP9, 6.6 s, 2.8 MB; ກວດພົບ 1–4 ໜ້າ, ໜ້າ 70–125 px |

ບໍ່ພົບວິດີໂອ Messi ກຳລັງເຕະບານທີ່ມີອາະສິດອິດສະຫຼະໃນ Wikimedia Commons
(ມີແຕ່ຮູບນິ້ງ, ສຽງ ແລະ animation); ມີຄລິບ Mbappé ຂ້າງເທິງທີ່ໃຊ້ທົດສອບໄດ້.
CC BY-SA 4.0 ຕ້ອງໃຫ້ເຄຣດິດ ແລະ ແບ່ງປັນຄືນຖ້ານຳໄປໃຊ້ໃນສະໄລ້.

### ທີມຊາດສະເປນ 2026 (ເພີ່ມ 2026-12-11)

ຮູບຈາກນັດຮອບຊິງ FIFA World Cup 2026 (Argentina v Spain, 19 ກໍລະກົດ 2026),
ຖ່າຍໂດຍ Bryan Berlin (WikiPortraits), CC BY-SA 4.0.

| ໄຟລ໌ | ໃຊ້ໃນການສາທິດ | ແຫຼ່ງທີ່ມາ | ອາະສິດ | ໝາຍເຫດ |
|---|---|---|---|---|
| `demo/demo_spain_team_2026.jpg` | ຮູບທີມຊະນະເລີດ (ຖ່າຍກັບໂລ່) | [File:Spain team Argentina v Spain 19 July 2026-332.jpg](https://commons.wikimedia.org/wiki/File:Spain_team_Argentina_v_Spain_19_July_2026-332.jpg) | CC BY-SA 4.0 | ກວດພົບ 26 ໜ້າ |
| `demo/demo_spain_team_2026_trophy.jpg` | ຮູບທີມຍົກໂລ່ | [File:Spain World Cup Winners Argentina v Spain 19 July 2026-1.jpg](https://commons.wikimedia.org/wiki/File:Spain_World_Cup_Winners_Argentina_v_Spain_19_July_2026-1.jpg) | CC BY-SA 4.0 | ກວດພົບ 22 ໜ້າ |
| `demo/demo_ref_pedri.jpg` | ຮູບອ້າງອິງ Pedri | [File:Pedri Argentina v Spain 19 July 2026-197.jpg](https://commons.wikimedia.org/wiki/File:Pedri_Argentina_v_Spain_19_July_2026-197.jpg) | CC BY-SA 4.0 | 1 ໜ້າ |
| `demo/demo_ref_nico_williams.jpg` | ຮູບອ້າງອິງ Nico Williams | [File:Nico Williams France v Spain 7.24.26-030.jpg](https://commons.wikimedia.org/wiki/File:Nico_Williams_France_v_Spain_7.24.26-030.jpg) | CC BY-SA 4.0 | 1 ໜ້າ |
| `demo/demo_ref_dani_olmo.jpg` | ຮູບອ້າງອິງ Dani Olmo | [File:Dani Olmo Argentina v Spain 19 July 2026-179.jpg](https://commons.wikimedia.org/wiki/File:Dani_Olmo_Argentina_v_Spain_19_July_2026-179.jpg) | CC BY-SA 4.0 | 1 ໜ້າ |
| `demo/demo_ref_rodri.jpg` | ຮູບອ້າງອິງ Rodri | [File:Rodri Argentina v Spain 19 July 2026-163.jpg](https://commons.wikimedia.org/wiki/File:Rodri_Argentina_v_Spain_19_July_2026-163.jpg) | CC BY-SA 4.0 | 1 ໜ້າ |
| `demo/demo_ref_lamine_yamal.jpg` | ຮູບອ້າງອິງ Lamine Yamal | [File:Lamine Yamal Argentina v Spain 19 July 2026-167.jpg](https://commons.wikimedia.org/wiki/File:Lamine_Yamal_Argentina_v_Spain_19_July_2026-167.jpg) | CC BY-SA 4.0 | 1 ໜ້າ |

ຜົນທີ່ຄາດວ່າຈະເຫັນ (ຄັງຮູບ 5 ຄົນ, ຂີດຈຳກັດ 0.40):

- `demo_spain_team_2026.jpg` — 26 ໜ້າ; ຮູ້ຈັກ 4: Pedri 0.571, Nico Williams 0.537,
  Dani Olmo 0.453, Lamine Yamal 0.417; 22 ໜ້າເປັນ "ບໍ່ຮູ້ຈັກ".
- `demo_spain_team_2026_trophy.jpg` — 22 ໜ້າ; ຮູ້ຈັກ 4: Pedri 0.543, Dani Olmo 0.542,
  Rodri 0.539, Lamine Yamal 0.504; Nico Williams ບໍ່ປາກົດໃນຮູບນີ້.
- ທັງສອງຮູບຮ່ວມກັນກວມທັງ 5 ຄົນທີ່ລົງທະບຽນ.

ຜົນຂອງວິດີໂອ ແລະ ຮູບອື່ນ (ຄັງຮູບ 3 ຄົນ, ຂີດຈຳກັດ 0.40):

- `demo_obama_connected_20s.webm` — Obama 7/20 frame (0.709); ຄົນອື່ນ 14/20 ເປັນ
  "ບໍ່ຮູ້ຈັກ" (ສູງສຸດ 0.381); ໃຊ້ເວລາ ~12 s.
- `demo_merkel_renzi_20s.webm` — Merkel 9/20 frame (0.583); Renzi ແລະ ຄົນອື່ນ
  20/20 ເປັນ "ບໍ່ຮູ້ຈັກ" (ສູງສຸດ 0.397); ໃຊ້ເວລາ ~12 s.
- `demo_group_biden_merkel_handshake.jpg` — ຮູ້ຈັກທັງສອງ: Biden 0.696, Merkel 0.739.
- `demo_group_biden_merkel.jpg` — Merkel 0.638; Biden ຢູ່ຂ້າງ (profile) ແລະ ຄົນທີສາມ
  ເປັນ "ບໍ່ຮູ້ຈັກ" — ຕົວຢ່າງຂອງລະບົບປິດຊຸດ.

## ກົດ

- ທຸກຮູບ ຫຼື ວິດີໂອທີ່ເພີ່ມຕ້ອງບັນທຶກ URL ແຫຼ່ງທີ່ມາ ແລະ ອາະສິດໄວ້ນີ້.
- ໄຟລ໌ທີ່ຕັດ ຫຼື ແປງຈາກຕົ້ນສະບັບຕ້ອງຖືກໝາຍ **derived** ພ້ອມອະທິບາຍການຕັດ/ແປງ.
- ຫ້າມ commit ຮູບໃດໆເຂົ້າ Git.
- ຮູບຂອງຄົນຈິງໃຊ້ສະເພາະການທົດສອບໂມເດລ, ບໍ່ເຄີຍໃຊ້ສຳລັບ training.
