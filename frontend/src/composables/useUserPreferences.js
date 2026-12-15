import { onMounted, ref } from 'vue'

const favoriteTools = ref([])

export function useUserPreferences() {
	onMounted(() => {
		const savedFavs = localStorage.getItem('favoriteTools')
		if (savedFavs) favoriteTools.value = JSON.parse(savedFavs)
	})

	const toggleFavorite = toolId => {
		if (favoriteTools.value.includes(toolId)) {
			favoriteTools.value = favoriteTools.value.filter(id => id !== toolId)
		} else {
			favoriteTools.value.push(toolId)
		}
		localStorage.setItem('favoriteTools', JSON.stringify(favoriteTools.value))
	}

	const isFavorite = toolId => favoriteTools.value.includes(toolId)

	return {
		favoriteTools,
		toggleFavorite,
		isFavorite,
	}
}
