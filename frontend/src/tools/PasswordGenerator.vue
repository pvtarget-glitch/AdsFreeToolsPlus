<template>
	<div class="tool-page">
		<div class="tool-header">
			<router-link to="/" class="back-link">← Back to tools</router-link>
			<h1>🔐 Password Generator</h1>
			<p class="text-muted">Generate secure random passwords</p>
		</div>

		<div class="tool-content">
			<div class="password-display">
				<input type="text" :value="password" readonly class="password-output" />
				<button @click="copyPassword" class="copy-btn">
					{{ copied ? '✅ Copied' : '📋 Copy' }}
				</button>
			</div>

			<div class="strength-meter">
				<div
					class="strength-bar"
					:class="strengthClass"
					:style="{ width: strength + '%' }"
				></div>
			</div>
			<p class="strength-text">
				Strength: <strong>{{ strengthLabel }}</strong>
			</p>

			<div class="options">
				<div class="option">
					<label>
						Length: <strong>{{ length }}</strong>
					</label>
					<input
						type="range"
						v-model.number="length"
						min="8"
						max="64"
						@input="generate"
					/>
				</div>

				<div class="checkbox-group">
					<label class="checkbox">
						<input
							type="checkbox"
							v-model="includeUppercase"
							@change="generate"
						/>
						Uppercase (A-Z)
					</label>

					<label class="checkbox">
						<input
							type="checkbox"
							v-model="includeLowercase"
							@change="generate"
						/>
						Lowercase (a-z)
					</label>

					<label class="checkbox">
						<input
							type="checkbox"
							v-model="includeNumbers"
							@change="generate"
						/>
						Numbers (0-9)
					</label>

					<label class="checkbox">
						<input
							type="checkbox"
							v-model="includeSymbols"
							@change="generate"
						/>
						Symbols (!@#$...)
					</label>
				</div>
			</div>

			<button @click="generate" class="generate-btn">
				🎲 Generate New Password
			</button>

			<div class="privacy-note">
				💡 <strong>Privacy:</strong> Passwords are generated locally using
				cryptographically secure randomness. They are never sent anywhere.
			</div>
		</div>

		<DonateButton />
	</div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import DonateButton from '@/components/DonateButton.vue'

const password = ref('')
const length = ref(16)
const includeUppercase = ref(true)
const includeLowercase = ref(true)
const includeNumbers = ref(true)
const includeSymbols = ref(true)
const copied = ref(false)

const UPPERCASE = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'
const LOWERCASE = 'abcdefghijklmnopqrstuvwxyz'
const NUMBERS = '0123456789'
const SYMBOLS = '!@#$%^&*()_+-=[]{}|;:,.<>?'

function generate() {
	let charset = ''

	if (includeUppercase.value) charset += UPPERCASE
	if (includeLowercase.value) charset += LOWERCASE
	if (includeNumbers.value) charset += NUMBERS
	if (includeSymbols.value) charset += SYMBOLS

	if (!charset) {
		password.value = 'Please select at least one character type'
		return
	}

	let result = ''
	const array = new Uint32Array(length.value)
	crypto.getRandomValues(array)

	for (let i = 0; i < length.value; i++) {
		result += charset[array[i] % charset.length]
	}

	password.value = result
}

async function copyPassword() {
	try {
		await navigator.clipboard.writeText(password.value)
		copied.value = true
		setTimeout(() => (copied.value = false), 2000)
	} catch {
	}
}

const strength = computed(() => {
	let score = 0
	if (length.value >= 12) score += 25
	if (length.value >= 16) score += 25
	if (includeUppercase.value) score += 12.5
	if (includeLowercase.value) score += 12.5
	if (includeNumbers.value) score += 12.5
	if (includeSymbols.value) score += 12.5
	return Math.min(score, 100)
})

const strengthLabel = computed(() => {
	if (strength.value < 40) return 'Weak'
	if (strength.value < 70) return 'Medium'
	return 'Strong'
})

const strengthClass = computed(() => {
	if (strength.value < 40) return 'weak'
	if (strength.value < 70) return 'medium'
	return 'strong'
})

onMounted(() => {
	generate()
})
</script>

<style lang="scss" scoped>
@use '@/assets/styles/variables' as *;

.password-display {
	display: flex;
	gap: 0.5rem;
	margin-bottom: 1rem;

	.password-output {
		flex: 1;
		font-family: 'Fira Code', monospace;
		font-size: 1.1rem;
		padding: 1rem;
	}

	.copy-btn {
		white-space: nowrap;
	}
}

.strength-meter {
	height: 8px;
	background: var(--bg-tertiary);
	border-radius: 4px;
	overflow: hidden;
	margin-bottom: 0.5rem;

	.strength-bar {
		height: 100%;
		transition: all 0.3s;

		&.weak {
			background: var(--error);
		}
		&.medium {
			background: orange;
		}
		&.strong {
			background: var(--success);
		}
	}
}

.strength-text {
	font-size: 0.9rem;
	color: var(--text-secondary);
	margin-bottom: 2rem;
}

.options {
	background: var(--bg-secondary);
	border: 1px solid var(--border);
	border-radius: 12px;
	padding: 1.5rem;
	margin-bottom: 1.5rem;
}

.option {
	margin-bottom: 1.5rem;

	label {
		display: block;
		margin-bottom: 0.5rem;
	}

	input[type='range'] {
		width: 100%;
		height: 6px;
		border-radius: 3px;
		background: var(--bg-tertiary);
		outline: none;

		&::-webkit-slider-thumb {
			appearance: none;
			width: 18px;
			height: 18px;
			border-radius: 50%;
			background: var(--accent);
			cursor: pointer;
		}

		&::-moz-range-thumb {
			width: 18px;
			height: 18px;
			border-radius: 50%;
			background: var(--accent);
			cursor: pointer;
			border: none;
		}
	}
}

.checkbox-group {
	display: grid;
	gap: 0.75rem;
}

.checkbox {
	display: flex;
	align-items: center;
	gap: 0.5rem;
	cursor: pointer;

	input[type='checkbox'] {
		width: auto;
		cursor: pointer;
	}
}

.generate-btn {
	width: 100%;
	padding: 1rem;
	font-size: 1.1rem;
}

.privacy-note {
	padding: 1rem;
	background: var(--bg-tertiary);
	border-radius: 8px;
	margin-top: 2rem;
	font-size: 0.9rem;
}

@media (max-width: $mobile) {
	.password-display {
		flex-direction: column;
	}
}
</style>
