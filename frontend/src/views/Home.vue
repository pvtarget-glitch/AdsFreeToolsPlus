<template>
	<div class="home">
		<section class="hero">
			<h1>🛡️ AdsFreeToolsPlus</h1>
			<p class="hero-subtitle">Fast tools. No tracking. No ads. Just work.</p>
			<p class="hero-description">
				{{ totalTools }} privacy-first tools for developers, designers, and
				everyone who values their time
			</p>
		</section>

		<section v-if="favList.length > 0" class="tools-section highlight-section">
			<div class="section-header">
				<h2>⭐ Favorites</h2>
			</div>
			<div class="grid cols-3">
				<ToolCard v-for="tool in favList" :key="tool.to" v-bind="tool" />
			</div>
		</section>

		<section
			v-for="(group, categoryName) in toolsByCategory"
			:key="categoryName"
			class="tools-section"
		>
			<div class="section-header">
				<h2>{{ getCategoryIcon(categoryName) }} {{ categoryName }}</h2>
				<span class="section-count">{{ group.length }} tools</span>
			</div>
			<div class="grid cols-3">
				<ToolCard v-for="tool in group" :key="tool.to" v-bind="tool" />
			</div>
		</section>

		<DonateButton />
	</div>
</template>

<script setup>
import DonateButton from '@/components/DonateButton.vue'
import ToolCard from '@/components/ToolCard.vue'
import { useUserPreferences } from '@/composables/useUserPreferences'
import { tools } from '@/config/tools.js'
import { computed } from 'vue'

const { favoriteTools } = useUserPreferences()

const favList = computed(() => {
	return favoriteTools.value
		.map(id => tools.find(t => t.id === id))
		.filter(Boolean)
})

const toolsByCategory = computed(() => {
	const groups = {}

	const order = [
		'Server Tools',
		'Text & Data',
		'Web & Social',
		'Security & Hashing',
		'PDF Tools',
		'Images & Design',
		'CSS Generators',
		'Math & Converters',
		'Date & Time',
		'Developer Utilities',
		'Miscellaneous',
	]

	order.forEach(key => {
		groups[key] = []
	})

	tools.forEach(tool => {
		if (!groups[tool.category]) {
			groups[tool.category] = []
		}
		groups[tool.category].push(tool)
	})

	Object.keys(groups).forEach(key => {
		if (groups[key].length === 0) delete groups[key]
	})

	return groups
})

const totalTools = computed(() => tools.length)

function getCategoryIcon(name) {
	const icons = {
		'Server Tools': '🖥️',
		'Text & Data': '📝',
		'Web & Social': '🌐',
		'Security & Hashing': '🔐',
		'PDF Tools': '📄',
		'Images & Design': '🖼️',
		'CSS Generators': '🎨',
		'Math & Converters': '🧮',
		'Date & Time': '⏰',
		'Developer Utilities': '💻',
		Miscellaneous: '🎲',
	}
	return icons[name] || '🔧'
}
</script>

<style lang="scss" scoped>
@use '@/assets/styles/variables' as *;

.hero {
	text-align: center;
	padding: 3rem 0 2rem;

	h1 {
		font-size: 2.5rem;
		margin-bottom: 0.75rem;
	}

	.hero-subtitle {
		font-size: 1.25rem;
		color: var(--text-secondary);
		margin-bottom: 0.5rem;
	}

	.hero-description {
		font-size: 0.9375rem;
		color: var(--text-tertiary);
		margin: 0;
	}

	@media (max-width: $mobile) {
		padding: 1.5rem 0 1rem;

		h1 {
			font-size: 1.75rem;
		}

		.hero-subtitle {
			font-size: 1rem;
		}

		.hero-description {
			font-size: 0.875rem;
		}
	}
}

.tools-section {
	margin-top: 2.5rem;

	&:first-of-type {
		margin-top: 1.5rem;
	}

	@media (max-width: $mobile) {
		margin-top: 1.75rem;

		&:first-of-type {
			margin-top: 1rem;
		}
	}
}

.section-header {
	display: flex;
	justify-content: space-between;
	align-items: center;
	margin-bottom: 1rem;

	h2 {
		font-size: 1.125rem;
		color: var(--text-primary);
		margin: 0;
		min-width: 0;
	}

	.section-count {
		font-size: 0.8125rem;
		color: var(--text-tertiary);
		font-weight: 500;
		white-space: nowrap;
		flex-shrink: 0;
		margin-left: 0.5rem;
	}

	@media (max-width: $mobile) {
		margin-bottom: 0.75rem;

		h2 {
			font-size: 1rem;
		}
	}
}
</style>
