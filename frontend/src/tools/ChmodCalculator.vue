<template>
	<div class="tool-page">
		<header class="tool-header">
			<router-link to="/" class="back-link"><span>←</span> Back</router-link>
			<h1>🐧 Chmod Calculator</h1>
			<p>Calculate Linux file permissions (Octal and Symbolic)</p>
		</header>

		<div class="tool-content">
			<div class="calculator-grid">
				<div class="group-col" v-for="(group, gIndex) in groups" :key="gIndex">
					<h3>{{ group.name }}</h3>
					<div class="checkboxes">
						<label
							v-for="(perm, pIndex) in permissions"
							:key="pIndex"
							class="perm-label"
						>
							<input
								type="checkbox"
								:checked="values[gIndex][pIndex]"
								@change="toggle(gIndex, pIndex)"
							/>
							{{ perm.name }} ({{ perm.val }})
						</label>
					</div>
				</div>
			</div>

			<div class="results-section">
				<div class="result-card">
					<span class="label">Octal</span>
					<span class="value">{{ octalCode }}</span>
					<button @click="copy(octalCode)" class="btn-copy">Copy</button>
				</div>
				<div class="result-card">
					<span class="label">Symbolic</span>
					<span class="value">{{ symbolicCode }}</span>
					<button @click="copy(symbolicCode)" class="btn-copy">Copy</button>
				</div>
			</div>

			<div class="command-preview">
				<code>chmod {{ octalCode }} filename.txt</code>
				<button @click="copy(`chmod ${octalCode} filename.txt`)" class="btn-sm">
					Copy Command
				</button>
			</div>

			<div class="privacy-note">
				<span class="icon">🔒</span>
				<span>Calculations are performed locally.</span>
			</div>
		</div>
		<DonateButton />
	</div>
</template>

<script setup>
import DonateButton from '@/components/DonateButton.vue'
import { computed, ref } from 'vue'

const groups = [{ name: 'Owner' }, { name: 'Group' }, { name: 'Public' }]
const permissions = [
	{ name: 'Read', val: 4, char: 'r' },
	{ name: 'Write', val: 2, char: 'w' },
	{ name: 'Execute', val: 1, char: 'x' },
]

// 3 groups x 3 perms grid (false by default)
const values = ref([
	[false, false, false], // Owner
	[false, false, false], // Group
	[false, false, false], // Public
])

// Set default to 644 (Owner: rw, Group: r, Public: r)
values.value = [
	[true, true, false],
	[true, false, false],
	[true, false, false],
]

function toggle(g, p) {
	values.value[g][p] = !values.value[g][p]
}

const octalCode = computed(() => {
	return values.value
		.map(group => {
			return group.reduce(
				(sum, checked, idx) => sum + (checked ? permissions[idx].val : 0),
				0,
			)
		})
		.join('')
})

const symbolicCode = computed(() => {
	const chars = values.value
		.map(group => {
			return group
				.map((checked, idx) => (checked ? permissions[idx].char : '-'))
				.join('')
		})
		.join('')
	return `-${chars}`
})

function copy(text) {
	navigator.clipboard.writeText(text)
}
</script>

<style lang="scss" scoped>
@use '@/assets/styles/variables' as *;

.tool-page {
	max-width: 800px;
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

.calculator-grid {
	display: grid;
	grid-template-columns: repeat(3, 1fr);
	gap: 1rem;
	margin-bottom: 2rem;

	@media (max-width: 600px) {
		grid-template-columns: 1fr;
	}
}

.group-col {
	background: var(--bg-secondary);
	padding: 1.5rem;
	border-radius: var(--radius-md);
	border: 1px solid var(--border);

	h3 {
		font-size: 1.1rem;
		margin-bottom: 1rem;
		color: var(--text-primary);
		text-align: center;
	}
}

.checkboxes {
	display: flex;
	flex-direction: column;
	gap: 0.75rem;
}

.perm-label {
	display: flex;
	align-items: center;
	gap: 0.75rem;
	cursor: pointer;
	font-weight: 500;

	input {
		width: 1.2rem;
		height: 1.2rem;
		cursor: pointer;
		accent-color: var(--accent);
	}
}

.results-section {
	display: flex;
	gap: 1rem;
	margin-bottom: 2rem;
}

.result-card {
	flex: 1;
	background: var(--accent);
	color: var(--on-accent);
	padding: 1.5rem;
	border-radius: var(--radius-lg);
	text-align: center;
	position: relative;

	.label {
		display: block;
		font-size: 0.9rem;
		margin-bottom: 0.5rem;
		opacity: 0.9;
		text-transform: uppercase;
		letter-spacing: 1px;
	}
	.value {
		font-size: 2.5rem;
		font-weight: 700;
		font-family: monospace;
	}
	.btn-copy {
		position: absolute;
		top: 1rem;
		right: 1rem;
		background: var(--accent);
		border: none;
		color: var(--on-accent);
		padding: 0.25rem 0.75rem;
		border-radius: 4px;
		font-size: 0.8rem;
		cursor: pointer;
		&:hover {
			background: var(--accent-hover);
		}
	}
}

.command-preview {
	background: var(--bg-tertiary);
	padding: 1.5rem;
	border-radius: var(--radius-md);
	display: flex;
	justify-content: space-between;
	align-items: center;
	border: 1px solid var(--border);
	margin-bottom: 2rem;

	code {
		font-family: monospace;
		font-size: 1.1rem;
		color: var(--text-primary);
	}
	.btn-sm {
		padding: 0.5rem 1rem;
		background: var(--bg-secondary);
		border: 1px solid var(--border);
		border-radius: 6px;
		cursor: pointer;
		color: var(--text-secondary);

		&:hover {
			border-color: var(--accent);
			color: var(--accent);
		}
	}
}

.privacy-note {
	display: flex;
	align-items: center;
	gap: 0.625rem;
	padding: 1rem 1.25rem;
	font-size: 0.875rem;
	color: var(--text-secondary);
	background: var(--bg-tertiary);
	border-radius: var(--radius-md);
	.icon {
		flex-shrink: 0;
	}
}
</style>
