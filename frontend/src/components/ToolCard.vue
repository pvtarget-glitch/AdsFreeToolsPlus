<template>
	<div class="tool-card-wrapper">
		<router-link :to="to" class="tool-card">
			<div class="tool-icon">{{ icon }}</div>
			<div class="tool-content">
				<h3>{{ title }} <small v-if="server" class="server-indicator">Server</small></h3>
				<p>{{ description }}</p>
			</div>
		</router-link>
		<button
			class="fav-btn"
			:class="{ active: isFavorite(id) }"
			@click.stop.prevent="toggleFavorite(id)"
			:title="isFavorite(id) ? 'Remove from favorites' : 'Add to favorites'"
			:aria-label="`Favorite: ${title}`"
			:aria-pressed="isFavorite(id)"
		>
			★
		</button>
	</div>
</template>

<script setup>
import { useUserPreferences } from '@/composables/useUserPreferences'

const props = defineProps({
	id: String,
	to: String,
	icon: String,
	title: String,
	description: String,
	server: Boolean,
})

const { toggleFavorite, isFavorite } = useUserPreferences()
</script>

<style lang="scss" scoped>
@use '@/assets/styles/variables' as *;

.server-indicator { color: var(--accent); font-size: .72em; margin-inline-start: .25rem; }

.tool-card-wrapper {
	position: relative;
	height: 100%;
	min-width: 0;
}

.tool-card {
	display: flex;
	align-items: center;
	gap: 1rem;
	padding: 1.25rem 1.5rem;
	background: var(--bg-secondary);
	border: 1px solid var(--border);
	border-radius: var(--radius-lg);
	text-decoration: none;
	transition: all 0.2s;
	height: 100%;
	min-width: 0;
	overflow: hidden;

	&:hover {
		border-color: var(--accent);
		transform: translateY(-2px);
		box-shadow: var(--shadow-md);
	}

	@media (max-width: 480px) {
		padding: 0.875rem 1rem;
		gap: 0.625rem;
	}
}

.tool-card-wrapper:hover .fav-btn,
.fav-btn.active {
	opacity: 1;
}

.tool-icon {
	font-size: 2rem;
	background: var(--bg-tertiary);
	width: 48px;
	height: 48px;
	display: flex;
	align-items: center;
	justify-content: center;
	border-radius: 12px;
	flex-shrink: 0;

	@media (max-width: 400px) {
		width: 40px;
		height: 40px;
		font-size: 1.5rem;
		border-radius: 10px;
	}
}

.tool-content {
	flex: 1;
	min-width: 0;
	padding-right: 2rem;

	h3 {
		font-size: 1rem;
		font-weight: 600;
		color: var(--text-primary);
		margin: 0 0 0.25rem 0;
		line-height: 1.3;
		white-space: nowrap;
		overflow: hidden;
		text-overflow: ellipsis;
	}

	p {
		font-size: 0.85rem;
		color: var(--text-secondary);
		margin: 0;
		white-space: nowrap;
		overflow: hidden;
		text-overflow: ellipsis;
	}

	@media (max-width: 400px) {
		padding-right: 1.75rem;

		h3 {
			font-size: 0.9375rem;
		}

		p {
			font-size: 0.8125rem;
		}
	}
}

.fav-btn {
	position: absolute;
	top: 50%;
	right: 1.5rem;
	transform: translateY(-50%);
	width: 32px;
	height: 32px;
	background: transparent;
	border: none;
	font-size: 1.4rem;
	color: var(--text-tertiary);
	cursor: pointer;
	transition: all 0.2s;
	display: flex;
	align-items: center;
	justify-content: center;
	border-radius: 5px;
	z-index: 2;

	&:hover {
		transform: translateY(-50%) scale(1.2);
		color: var(--accent);
	}

	&.active {
		color: var(--warning);
	}

	@media (max-width: 480px) {
		right: 1rem;
	}

	@media (max-width: 400px) {
		right: 0.75rem;
		width: 28px;
		height: 28px;
		font-size: 1.2rem;
	}
}
</style>
