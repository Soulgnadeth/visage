<script setup lang="ts">
import { ref } from 'vue'

const LOGO_ALT = 'ໂລໂກ້ມະຫາວິທະຍາໄລແຫ່ງຊາດ (NUOL)'
const logoUrl = '/nuol-logo.png'
const logoMissing = ref(false)
</script>

<template>
  <section class="page about">
    <header class="hero">
      <img
        v-if="!logoMissing"
        :src="logoUrl"
        :alt="LOGO_ALT"
        class="logo"
        @error="logoMissing = true"
      />
      <div v-else class="logo logo-placeholder" role="img" :aria-label="LOGO_ALT">
        NUOL
      </div>
      <div>
        <h1>ກ່ຽວກັບໂຄງການ</h1>
        <p class="project">Face Recognition &amp; Detection</p>
      </div>
    </header>

    <dl class="details">
      <dt>ມະຫາວິທະຍາໄລ</dt>
      <dd>ມະຫາວິທະຍາໄລແຫ່ງຊາດ</dd>
      <dt>ຄະນະ</dt>
      <dd>ຄະນະວິທະຍາສາດທຳມະຊາດ</dd>
      <dt>ພາກວິຊາ</dt>
      <dd>ພາກວິຊາວິທະຍາສາດຄອມພິວເຕີ້</dd>
      <dt>ວິຊາ</dt>
      <dd>Computer Vision</dd>
      <dt>ໂຄງການ</dt>
      <dd>Face Recognition &amp; Detection</dd>
      <dt>ອາຈານຜູ້ສອນ</dt>
      <dd>ຮສ.ປອ ລັດສະໝີ ຈິດຕະວົງ</dd>
    </dl>

    <h2>ນັກສຶກສາ</h2>
    <ol class="students">
      <li>ທ້າວ ສຸລິຍະເດດ ລ່ຽມພຣະຈັນ</li>
      <li>ທ. ສຸພາເທບ ວິໄລສານ</li>
      <li>ອັນດາມັນ ດອກມະນີຈັນ</li>
    </ol>

    <section class="ethics" aria-labelledby="ethics-title">
      <h2 id="ethics-title">ຈັນຍາບັນ ແລະ ການນຳໃຊ້</h2>
      <p class="notice">
        <strong>ເພື່ອການສຶກສາເທົ່ານັ້ນ.</strong> Visage ຮູ້ຈັກສະເພາະຜູ້ທີ່ທ່ານໄດ້ເພີ່ມຮູບອ້າງອິງໃນຄັງຮູບຂອງທ່ານເທົ່ານັ້ນ; ຄົນອື່ນຈະສະແດງເປັນ “ບໍ່ຮູ້ຈັກ”. ຮູບອ້າງອິງຕ້ອງໄດ້ມາຢ່າງຖືກກົດໝາຍ ແລະ ໃຊ້ໂດຍມີການຍິນຍອມຈາກບຸກຄົນໃນຮູບ. ບໍ່ມີຖານຂໍ້ມູນດາລາສຳເລັດຮູບ ແລະ ແອັບບໍ່ເຄີຍດຶງຮູບຈາກເວັບໄຊ. ຮູບ ແລະ ເອັມເບດດິງທັງໝົດຢູ່ໃນເຄື່ອງນີ້.
      </p>
    </section>
  </section>
</template>

<style scoped>
.hero {
  display: flex;
  align-items: center;
  gap: 1.25rem;
}

.logo {
  height: 96px;
  width: auto;
  max-width: 100%;
  object-fit: contain;
  flex-shrink: 0;
}

.logo-placeholder {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 96px;
  border: 1px dashed #cbd5e1;
  border-radius: 0.5rem;
  color: #94a3b8;
  font-size: 0.85rem;
  font-weight: 600;
}

.hero h1 {
  margin: 0;
}

.project {
  margin: 0.25rem 0 0;
  font-weight: 600;
}

.details {
  display: grid;
  grid-template-columns: max-content 1fr;
  gap: 0.4rem 1.25rem;
  margin-top: 1.5rem;
}

.details dt {
  color: #64748b;
}

.details dd {
  margin: 0;
}

.students {
  line-height: 1.8;
}

.ethics {
  margin-top: 2rem;
  padding: 1rem;
  border: 1px solid #e2e8f0;
  border-radius: 0.5rem;
  background: #f8fafc;
}

.ethics h2 {
  margin-top: 0;
}

.ethics .notice {
  margin-bottom: 0;
  font-size: 0.85rem;
  line-height: 1.6;
  color: #52606d;
}

@media (max-width: 640px) {
  .logo {
    height: 72px;
  }

  .logo-placeholder {
    height: 72px;
    width: 72px;
  }
}
</style>
