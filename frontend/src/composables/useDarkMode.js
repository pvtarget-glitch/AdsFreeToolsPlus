import { ref, watch, onMounted } from 'vue'

export function useDarkMode() {
	const isDark = ref(false)

	onMounted(() => {
		const saved = localStorage.getItem('darkMode')
		if (saved !== null) {
			isDark.value = saved === 'true'
		} else {
			isDark.value = window.matchMedia('(prefers-color-scheme: dark)').matches
		}
	})

	watch(isDark, value => {
		localStorage.setItem('darkMode', value.toString())
	})

	const toggleDark = () => {
		isDark.value = !isDark.value
	}

	return {
		isDark,
		toggleDark,
	}
}
