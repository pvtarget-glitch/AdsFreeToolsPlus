import { onMounted, ref } from 'vue'

const deferredPrompt = ref(null)
const isInstalled = ref(false)

export function usePWA() {
	onMounted(() => {
		window.addEventListener('beforeinstallprompt', e => {
			e.preventDefault()
			deferredPrompt.value = e
		})

		window.addEventListener('appinstalled', () => {
			deferredPrompt.value = null
			isInstalled.value = true
		})
	})

	const installApp = async () => {
		if (!deferredPrompt.value) return
		deferredPrompt.value.prompt()
		const { outcome } = await deferredPrompt.value.userChoice
		if (outcome === 'accepted') {
			deferredPrompt.value = null
		}
	}

	return { deferredPrompt, installApp }
}
