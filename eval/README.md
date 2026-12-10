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

## ກົດ

- ທຸກຮູບທີ່ເພີ່ມຕ້ອງບັນທຶກ URL ແຫຼ່ງທີ່ມາ ແລະ ອາະສິດໄວ້ນີ້.
- ຫ້າມ commit ຮູບໃດໆເຂົ້າ Git.
- ຮູບຂອງຄົນຈິງໃຊ້ສະເພາະການທົດສອບໂມເດລ, ບໍ່ເຄີຍໃຊ້ສຳລັບ training.
