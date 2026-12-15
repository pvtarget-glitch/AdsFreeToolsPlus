<template>
  <ServerFrame title="Web Page to Markdown" description="Extract readable text, links and metadata from a public HTML page without running its scripts.">
    <ReaderForm />
  </ServerFrame>
</template>
<script setup>
import ServerFrame from '@/components/ServerFrame.vue'
import ReaderForm from '@/components/ReaderForm.vue'
</script>
