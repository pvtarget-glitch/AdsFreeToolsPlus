<template>
  <ServerFrame title="Network, DNS & TLS Inspector" description="Inspect one explicit public host, HTTP responses, DNS records and TLS validity.">
    <NetworkForm />
  </ServerFrame>
</template>
<script setup>
import ServerFrame from '@/components/ServerFrame.vue'
import NetworkForm from '@/components/NetworkForm.vue'
</script>
