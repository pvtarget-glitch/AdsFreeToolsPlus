<template>
	<div class="tool-page">
		<header class="tool-header">
			<router-link to="/" class="back-link">
				<span>←</span> Back to tools
			</router-link>
			<h1>🔐 JWT Decoder</h1>
			<p>Decode and inspect JSON Web Tokens</p>
		</header>

		<div class="tool-content">
			<div class="input-section">
				<label for="jwt">JWT Token</label>
				<textarea
					id="jwt"
					v-model="jwtInput"
					@input="decode"
					placeholder="Paste your JWT token here...
eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiIxMjM0NTY3ODkwIiwibmFtZSI6IkpvaG4gRG9lIiwiaWF0IjoxNTE2MjM5MDIyfQ.SflKxwRJSMeKKF2QT4fwpMeJf36POk6yJV_adQssw5c"
					spellcheck="false"
				></textarea>
			</div>

			<div v-if="decoded" class="decoded-section">
				<div class="jwt-parts">
					<div class="jwt-part header">
						<div class="part-header">
							<span class="part-name">🔴 Header</span>
							<span class="part-algo">{{ decoded.header.alg }}</span>
						</div>
						<pre class="part-content">{{
							JSON.stringify(decoded.header, null, 2)
						}}</pre>
					</div>

					<div class="jwt-part payload">
						<div class="part-header">
							<span class="part-name">🟣 Payload</span>
							<span class="part-size"
								>{{ Object.keys(decoded.payload).length }} claims</span
							>
						</div>
						<pre class="part-content">{{
							JSON.stringify(decoded.payload, null, 2)
						}}</pre>
					</div>

					<div class="jwt-part signature">
						<div class="part-header">
							<span class="part-name">🔵 Signature</span>
						</div>
						<div class="signature-content">
							<code>{{ decoded.signature }}</code>
						</div>
						<p class="signature-note">
							⚠️ Signature verification requires the secret key (not available
							in browser)
						</p>
					</div>
				</div>

				<div v-if="claims.length > 0" class="claims-section">
					<h3>📋 Standard Claims</h3>
					<div class="claims-grid">
						<div v-for="claim in claims" :key="claim.key" class="claim-item">
							<div class="claim-header">
								<span class="claim-name">{{ claim.fullName }}</span>
								<span class="claim-key">{{ claim.key }}</span>
							</div>
							<div class="claim-value" :class="{ expired: claim.isExpired }">
								{{ claim.displayValue }}
							</div>
						</div>
					</div>
				</div>

				<div
					v-if="tokenStatus"
					class="token-status"
					:class="tokenStatus.status"
				>
					<span class="status-icon">{{ tokenStatus.icon }}</span>
					<span class="status-text">{{ tokenStatus.message }}</span>
				</div>
			</div>

			<div v-if="error" class="error-message">⚠️ {{ error }}</div>

			<div class="info-box">
				<h3>📚 About JWT</h3>
				<p>
					JSON Web Token (JWT) is an open standard for securely transmitting
					information between parties as a JSON object. It consists of three
					parts:
				</p>
				<ul>
					<li>
						<strong>Header:</strong> Contains token type and signing algorithm
					</li>
					<li>
						<strong>Payload:</strong> Contains claims (statements about the
						user)
					</li>
					<li>
						<strong>Signature:</strong> Verifies the token hasn't been altered
					</li>
				</ul>
				<p class="security-note">
					🔒 <strong>Security Note:</strong> This tool only decodes tokens. It
					cannot verify signatures as that requires the secret key.
				</p>
			</div>

			<div class="privacy-note">
				<span class="icon">🔒</span>
				<span
					>JWT decoding happens entirely in your browser. Tokens are never sent
					to any server.</span
				>
			</div>
		</div>

		<DonateButton />
	</div>
</template>

<script setup>
import DonateButton from '@/components/DonateButton.vue'
import { computed, ref } from 'vue'

const jwtInput = ref('')
const decoded = ref(null)
const error = ref('')

const standardClaims = {
	iss: 'Issuer',
	sub: 'Subject',
	aud: 'Audience',
	exp: 'Expiration Time',
	nbf: 'Not Before',
	iat: 'Issued At',
	jti: 'JWT ID',
}

const claims = computed(() => {
	if (!decoded.value) return []

	const payload = decoded.value.payload
	const result = []

	for (const [key, fullName] of Object.entries(standardClaims)) {
		if (payload[key] !== undefined) {
			const value = payload[key]
			let displayValue = value
			let isExpired = false

			// Format timestamp claims
			if (['exp', 'nbf', 'iat'].includes(key) && typeof value === 'number') {
				const date = new Date(value * 1000)
				displayValue = date.toLocaleString()

				if (key === 'exp') {
					isExpired = date < new Date()
				}
			}

			result.push({
				key,
				fullName,
				value,
				displayValue,
				isExpired,
			})
		}
	}

	return result
})

const tokenStatus = computed(() => {
	if (!decoded.value) return null

	const payload = decoded.value.payload
	const now = Math.floor(Date.now() / 1000)

	if (payload.exp) {
		if (payload.exp < now) {
			return {
				status: 'expired',
				icon: '❌',
				message: 'Token has expired',
			}
		}

		const timeLeft = payload.exp - now
		if (timeLeft < 300) {
			// Less than 5 minutes
			return {
				status: 'warning',
				icon: '⚠️',
				message: `Token expires in ${Math.floor(timeLeft / 60)} minutes`,
			}
		}

		return {
			status: 'valid',
			icon: '✅',
			message: 'Token is not expired',
		}
	}

	return {
		status: 'info',
		icon: 'ℹ️',
		message: 'No expiration claim found',
	}
})

function decode() {
	error.value = ''
	decoded.value = null

	if (!jwtInput.value.trim()) return

	try {
		const parts = jwtInput.value.trim().split('.')

		if (parts.length !== 3) {
			error.value = 'Invalid JWT format. Expected 3 parts separated by dots.'
			return
		}

		const header = JSON.parse(base64UrlDecode(parts[0]))
		const payload = JSON.parse(base64UrlDecode(parts[1]))
		const signature = parts[2]

		decoded.value = {
			header,
			payload,
			signature,
		}
	} catch (e) {
		error.value = 'Failed to decode JWT: ' + e.message
	}
}

function base64UrlDecode(str) {
	// Replace URL-safe characters
	let base64 = str.replace(/-/g, '+').replace(/_/g, '/')

	// Add padding if needed
	while (base64.length % 4) {
		base64 += '='
	}

	return decodeURIComponent(
		atob(base64)
			.split('')
			.map(c => '%' + ('00' + c.charCodeAt(0).toString(16)).slice(-2))
			.join(''),
	)
}
</script>

<style lang="scss" scoped>
@use '@/assets/styles/variables' as *;

.tool-page {
	max-width: 1000px;
	margin: 0 auto;
}

.tool-header {
	margin-bottom: 2rem;

	h1 {
		font-size: 1.75rem;
		margin-bottom: 0.375rem;
	}

	p {
		color: var(--text-secondary);
		margin: 0;
	}
}

.back-link {
	display: inline-flex;
	align-items: center;
	gap: 0.375rem;
	font-size: 0.875rem;
	color: var(--text-secondary);
	margin-bottom: 1rem;

	&:hover {
		color: var(--accent);
	}
}

.input-section {
	margin-bottom: 2rem;

	label {
		display: block;
		margin-bottom: 0.5rem;
	}

	textarea {
		min-height: 120px;
		font-family: 'JetBrains Mono', monospace;
		font-size: 0.8125rem;
		line-height: 1.6;
		word-break: break-all;
	}
}

.decoded-section {
	margin-bottom: 2rem;
}

.jwt-parts {
	display: flex;
	flex-direction: column;
	gap: 1rem;
	margin-bottom: 2rem;
}

.jwt-part {
	padding: 1.25rem;
	border-radius: var(--radius-lg);
	border: 1px solid var(--border);

	&.header {
		background: rgba(239, 68, 68, 0.05);
		border-color: rgba(239, 68, 68, 0.3);
	}

	&.payload {
		background: rgba(139, 92, 246, 0.05);
		border-color: rgba(139, 92, 246, 0.3);
	}

	&.signature {
		background: rgba(59, 130, 246, 0.05);
		border-color: rgba(59, 130, 246, 0.3);
	}
}

.part-header {
	display: flex;
	justify-content: space-between;
	align-items: center;
	margin-bottom: 0.75rem;

	.part-name {
		font-weight: 600;
		color: var(--text-primary);
	}

	.part-algo,
	.part-size {
		font-size: 0.75rem;
		padding: 0.25rem 0.5rem;
		background: var(--bg-tertiary);
		border-radius: var(--radius-sm);
		color: var(--text-secondary);
	}
}

.part-content {
	font-family: 'JetBrains Mono', monospace;
	font-size: 0.8125rem;
	line-height: 1.6;
	margin: 0;
	padding: 1rem;
	background: var(--bg-secondary);
	border-radius: var(--radius-md);
	overflow-x: auto;
}

.signature-content {
	code {
		display: block;
		font-size: 0.75rem;
		word-break: break-all;
		padding: 0.75rem;
		background: var(--bg-secondary);
		border-radius: var(--radius-md);
	}
}

.signature-note {
	font-size: 0.8125rem;
	color: var(--text-tertiary);
	margin: 0.75rem 0 0 0;
}

.claims-section {
	margin-bottom: 2rem;

	h3 {
		font-size: 1rem;
		margin-bottom: 1rem;
	}
}

.claims-grid {
	display: grid;
	grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));
	gap: 1rem;
}

.claim-item {
	padding: 1rem;
	background: var(--bg-secondary);
	border: 1px solid var(--border);
	border-radius: var(--radius-md);
}

.claim-header {
	display: flex;
	justify-content: space-between;
	align-items: center;
	margin-bottom: 0.5rem;

	.claim-name {
		font-size: 0.875rem;
		font-weight: 600;
		color: var(--text-primary);
	}

	.claim-key {
		font-size: 0.75rem;
		font-family: 'JetBrains Mono', monospace;
		padding: 0.125rem 0.375rem;
		background: var(--bg-tertiary);
		border-radius: var(--radius-sm);
		color: var(--text-tertiary);
	}
}

.claim-value {
	font-size: 0.9375rem;
	color: var(--text-primary);
	word-break: break-all;

	&.expired {
		color: var(--error);
	}
}

.token-status {
	display: flex;
	align-items: center;
	gap: 0.75rem;
	padding: 1rem 1.25rem;
	border-radius: var(--radius-md);

	&.valid {
		background: rgba(34, 197, 94, 0.1);
		border: 1px solid rgba(34, 197, 94, 0.3);

		.status-text {
			color: #22c55e;
		}
	}

	&.expired {
		background: rgba(239, 68, 68, 0.1);
		border: 1px solid rgba(239, 68, 68, 0.3);

		.status-text {
			color: var(--error);
		}
	}

	&.warning {
		background: rgba(245, 158, 11, 0.1);
		border: 1px solid rgba(245, 158, 11, 0.3);

		.status-text {
			color: #f59e0b;
		}
	}

	&.info {
		background: var(--bg-tertiary);
		border: 1px solid var(--border);

		.status-text {
			color: var(--text-secondary);
		}
	}

	.status-icon {
		font-size: 1.25rem;
	}

	.status-text {
		font-weight: 500;
	}
}

.error-message {
	padding: 1rem 1.25rem;
	background: rgba(239, 68, 68, 0.1);
	border: 1px solid var(--error);
	border-radius: var(--radius-md);
	color: var(--error);
	margin-bottom: 2rem;
}

.info-box {
	padding: 1.25rem;
	background: var(--bg-tertiary);
	border-radius: var(--radius-md);
	margin-bottom: 2rem;

	h3 {
		font-size: 0.9375rem;
		margin-bottom: 0.75rem;
	}

	p {
		font-size: 0.875rem;
		line-height: 1.6;
		margin-bottom: 0.75rem;
	}

	ul {
		margin: 0.5rem 0 1rem 1.5rem;

		li {
			font-size: 0.875rem;
			margin: 0.25rem 0;
		}
	}

	.security-note {
		padding: 0.75rem;
		background: var(--bg-secondary);
		border-radius: var(--radius-sm);
		margin: 0;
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
