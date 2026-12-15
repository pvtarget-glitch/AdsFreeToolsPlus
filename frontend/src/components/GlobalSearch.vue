<template>
	<div v-if="isSearchOpen" class="search-overlay" @click.self="closeSearch">
		<div class="search-box">
			<div class="search-input-wrapper">
				<span class="search-icon">🔍</span>
				<input
					ref="inputRef"
					:value="query"
					@input="handleInput"
					placeholder="Type to search..."
					@keydown.down.prevent="nextResult"
					@keydown.up.prevent="prevResult"
					@keydown.enter="goToResult"
					@keydown.esc="closeSearch"
				/>
				<span class="esc-hint" @click="closeSearch">ESC</span>
			</div>

			<div class="results-list" v-if="filteredTools.length">
				<div
					v-for="(tool, index) in filteredTools"
					:key="tool.id"
					class="result-item"
					:class="{ active: index === selectedIndex }"
					@click="navigateTo(tool.to)"
					@mouseenter="selectedIndex = index"
				>
					<span class="result-icon">{{ tool.icon }}</span>
					<div class="result-info">
						<span class="result-title">{{ tool.title }}</span>
						<span class="result-desc">{{ tool.description }}</span>
					</div>
					<span class="result-category">{{ tool.category }}</span>
				</div>
			</div>

			<div v-else class="no-results">No tools found for "{{ query }}"</div>
		</div>
	</div>
</template>

<script setup>
import { useSearch } from '@/composables/useSearch'
import { tools } from '@/config/tools.js'
import { computed, nextTick, onMounted, onUnmounted, ref, watch } from 'vue'
import { useRouter } from 'vue-router'

const { isSearchOpen, closeSearch, openSearch } = useSearch()
const router = useRouter()

const query = ref('')
const selectedIndex = ref(0)
const inputRef = ref(null)
let debounceTimeout = null

watch(isSearchOpen, val => {
	if (val) {
		query.value = ''
		selectedIndex.value = 0
		nextTick(() => inputRef.value?.focus())
	}
})

function handleInput(e) {
	const val = e.target.value
	if (debounceTimeout) clearTimeout(debounceTimeout)
	debounceTimeout = setTimeout(() => {
		query.value = val
		selectedIndex.value = 0
	}, 150)
}

const filteredTools = computed(() => {
	if (!query.value) return tools.slice(0, 12)
	const q = query.value.toLowerCase()
	return tools
		.filter(
			t =>
				t.title.toLowerCase().includes(q) ||
				t.description.toLowerCase().includes(q) ||
				t.category.toLowerCase().includes(q),
		)
		.slice(0, 20)
})

function nextResult() {
	if (selectedIndex.value < filteredTools.value.length - 1) selectedIndex.value++
}

function prevResult() {
	if (selectedIndex.value > 0) selectedIndex.value--
}

function goToResult() {
	if (filteredTools.value[selectedIndex.value]) {
		navigateTo(filteredTools.value[selectedIndex.value].to)
	}
}

function navigateTo(path) {
	router.push(path)
	closeSearch()
}

function onKeydown(e) {
	if ((e.ctrlKey || e.metaKey) && e.key === 'k') {
		e.preventDefault()
		if (!isSearchOpen.value) openSearch()
	}
	if (e.key === 'Escape' && isSearchOpen.value) {
		closeSearch()
	}
}

onMounted(() => window.addEventListener('keydown', onKeydown))
onUnmounted(() => window.removeEventListener('keydown', onKeydown))
</script>

<style lang="scss" scoped>
@use '@/assets/styles/variables' as *;

.search-overlay {
	position: fixed;
	top: 0;
	left: 0;
	width: 100%;
	height: 100%;
	background: rgba(0, 0, 0, 0.5);
	backdrop-filter: blur(4px);
	z-index: 1000;
	display: flex;
	justify-content: center;
	padding-top: 15vh;
}

.search-box {
	width: 90%;
	max-width: 600px;
	background: var(--bg-secondary);
	border-radius: 12px;
	box-shadow: 0 20px 50px rgba(0, 0, 0, 0.3);
	border: 1px solid var(--border);
	overflow: hidden;
	max-height: 60vh;
	display: flex;
	flex-direction: column;

	@media (max-width: $mobile) {
		width: 100%;
		height: 100%;
		max-height: 100vh;
		border-radius: 0;
		border: none;
	}
}

.search-input-wrapper {
	display: flex;
	align-items: center;
	padding: 1.25rem;
	border-bottom: 1px solid var(--border);
	gap: 1rem;

	.search-icon {
		font-size: 1.4rem;
		color: var(--text-tertiary);
	}

	input {
		flex: 1;
		background: transparent;
		border: none;
		font-size: 1.25rem;
		color: var(--text-primary);
		outline: none;
		font-weight: 500;

		&::placeholder {
			color: var(--text-tertiary);
			font-weight: 400;
		}
	}

	.esc-hint {
		font-size: 0.75rem;
		font-weight: 700;
		color: var(--text-secondary);
		border: 1px solid var(--border);
		background: var(--bg-tertiary);
		padding: 0.3rem 0.6rem;
		border-radius: 6px;
		cursor: pointer;
		box-shadow: 0 2px 0 var(--border);
		transition: all 0.1s;

		&:active {
			transform: translateY(2px);
			box-shadow: none;
		}
	}
}

.results-list {
	overflow-y: auto;
	padding: 0.5rem;
}

.result-item {
	display: flex;
	align-items: center;
	gap: 1rem;
	padding: 0.75rem 1rem;
	border-radius: 8px;
	cursor: pointer;
	transition: 0.1s;

	&.active,
	&:hover {
		background: var(--bg-tertiary);
	}

	.result-icon {
		font-size: 1.2rem;
	}

	.result-info {
		flex: 1;
		display: flex;
		flex-direction: column;

		.result-title {
			font-weight: 600;
			color: var(--text-primary);
		}

		.result-desc {
			font-size: 0.85rem;
			color: var(--text-secondary);
		}
	}

	.result-category {
		font-size: 0.75rem;
		color: var(--text-tertiary);
		background: var(--bg-primary);
		padding: 0.2rem 0.5rem;
		border-radius: 4px;

		@media (max-width: $mobile) {
			display: none;
		}
	}
}

.no-results {
	padding: 2rem;
	text-align: center;
	color: var(--text-secondary);
}
</style>
