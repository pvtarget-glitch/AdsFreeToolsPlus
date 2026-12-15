<template>
	<div class="tool-page">
		<header class="tool-header">
			<router-link to="/" class="back-link"><span>←</span> Back</router-link>
			<h1>🔤 Google Fonts Pairing</h1>
			<p>Discover beautiful font combinations for your projects</p>
		</header>

		<div class="tool-content">
			<div class="pairs-grid">
				<div v-for="(pair, i) in pairs" :key="i" class="pair-card">
					<div class="preview-area">
						<h2 :style="{ fontFamily: pair.h }">{{ pair.h }}</h2>
						<p :style="{ fontFamily: pair.p }">
							{{ pair.p }} is a perfect match for headlines. Lorem ipsum dolor
							sit amet, consectetur adipiscing elit. Sed do eiusmod tempor
							incididunt ut labore.
						</p>
					</div>

					<div class="pair-info">
						<div class="fonts">
							<span><strong>Header:</strong> {{ pair.h }}</span>
							<span><strong>Body:</strong> {{ pair.p }}</span>
						</div>
						<a
							:href="`https://fonts.google.com/?query=${pair.h}|${pair.p}`"
							target="_blank"
							class="btn-link"
							>View on Google Fonts ↗</a
						>
					</div>
				</div>
			</div>

			<div class="info-box">
				<h3>💡 How to use</h3>
				<p>
					These are popular Google Fonts combinations. To use them, import them
					in your CSS:
				</p>
				<code
					>@import
					url('https://fonts.googleapis.com/css2?family=Roboto&family=Open+Sans&display=swap');</code
				>
			</div>
		</div>
		<DonateButton />
	</div>
</template>

<script setup>
import DonateButton from '@/components/DonateButton.vue'

// В реальном проекте добавьте эти шрифты в index.html
const pairs = [
	{ h: 'Montserrat', p: 'Open Sans' },
	{ h: 'Playfair Display', p: 'Lato' },
	{ h: 'Merriweather', p: 'Roboto' },
	{ h: 'Oswald', p: 'Quattrocento' },
	{ h: 'Raleway', p: 'Roboto Slab' },
	{ h: 'Ubuntu', p: 'Lora' },
]
</script>

<style lang="scss" scoped>
@use '@/assets/styles/variables' as *;

.tool-page {
	max-width: 900px;
	margin: 0 auto;
}
.tool-header {
	margin-bottom: 2rem;
}
.back-link {
	display: inline-flex;
	align-items: center;
	gap: 0.5rem;
	color: var(--text-secondary);
	margin-bottom: 1rem;
	&:hover {
		color: var(--accent);
	}
}

.pairs-grid {
	display: grid;
	gap: 2rem;
	margin-bottom: 2rem;
}

.pair-card {
	background: var(--bg-secondary);
	border: 1px solid var(--border);
	border-radius: var(--radius-lg);
	overflow: hidden;
	transition: all 0.2s;

	&:hover {
		box-shadow: 0 10px 30px rgba(0, 0, 0, 0.05);
		border-color: var(--accent);
	}
}

.preview-area {
	padding: 2rem;
	border-bottom: 1px solid var(--border);

	h2 {
		font-size: 2.5rem;
		margin-bottom: 1rem;
		line-height: 1.2;
	}
	p {
		font-size: 1.1rem;
		line-height: 1.6;
		color: var(--text-secondary);
	}
}

.pair-info {
	padding: 1rem 2rem;
	background: var(--bg-tertiary);
	display: flex;
	justify-content: space-between;
	align-items: center;

	.fonts {
		display: flex;
		gap: 1.5rem;
		font-size: 0.9rem;
		span {
			color: var(--text-primary);
		}
	}

	.btn-link {
		color: var(--accent);
		font-weight: 600;
		text-decoration: none;
		font-size: 0.9rem;
		&:hover {
			text-decoration: underline;
		}
	}

	@media (max-width: 600px) {
		flex-direction: column;
		gap: 1rem;
		align-items: flex-start;
	}
}

.info-box {
	background: var(--bg-tertiary);
	padding: 1.5rem;
	border-radius: var(--radius-md);

	h3 {
		margin-bottom: 0.5rem;
		font-size: 1rem;
	}
	p {
		margin-bottom: 0.5rem;
		font-size: 0.9rem;
	}
	code {
		display: block;
		padding: 0.5rem;
		background: var(--bg-secondary);
		border-radius: 4px;
		font-size: 0.8rem;
		overflow-x: auto;
	}
}
</style>
