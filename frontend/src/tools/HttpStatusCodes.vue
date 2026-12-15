<template>
	<div class="tool-page">
		<header class="tool-header">
			<router-link to="/" class="back-link"><span>←</span> Back</router-link>
			<h1>🌐 HTTP Status Codes</h1>
			<p>Reference guide for all HTTP response status codes</p>
		</header>

		<div class="tool-content">
			<div class="search-bar">
				<input
					v-model="search"
					placeholder="Search code or description (e.g. 404, Not Found)"
				/>
			</div>

			<div class="codes-list">
				<div
					v-for="code in filteredCodes"
					:key="code.code"
					class="code-card"
					:class="getClass(code.code)"
				>
					<div class="code-num">{{ code.code }}</div>
					<div class="code-info">
						<div class="code-title">{{ code.title }}</div>
						<div class="code-desc">{{ code.desc }}</div>
					</div>
				</div>
			</div>
		</div>
		<DonateButton />
	</div>
</template>

<script setup>
import DonateButton from '@/components/DonateButton.vue'
import { computed, ref } from 'vue'

const search = ref('')

const codes = [
	{
		code: 100,
		title: 'Continue',
		desc: 'The server has received the request headers and the client should proceed to send the request body.',
	},
	{ code: 200, title: 'OK', desc: 'The request succeeded.' },
	{
		code: 201,
		title: 'Created',
		desc: 'The request succeeded, and a new resource was created as a result.',
	},
	{
		code: 204,
		title: 'No Content',
		desc: 'There is no content to send for this request, but the headers may be useful.',
	},
	{
		code: 301,
		title: 'Moved Permanently',
		desc: 'The URL of the requested resource has been changed permanently.',
	},
	{
		code: 302,
		title: 'Found',
		desc: 'This response code means that the URI of requested resource has been changed temporarily.',
	},
	{
		code: 304,
		title: 'Not Modified',
		desc: 'Used for caching purposes. It tells the client that the response has not been modified.',
	},
	{
		code: 400,
		title: 'Bad Request',
		desc: 'The server could not understand the request due to invalid syntax.',
	},
	{
		code: 401,
		title: 'Unauthorized',
		desc: 'Although the HTTP standard specifies "unauthorized", semantically this response means "unauthenticated".',
	},
	{
		code: 403,
		title: 'Forbidden',
		desc: 'The client does not have access rights to the content.',
	},
	{
		code: 404,
		title: 'Not Found',
		desc: 'The server can not find the requested resource.',
	},
	{
		code: 405,
		title: 'Method Not Allowed',
		desc: 'The request method is known by the server but is not supported by the target resource.',
	},
	{
		code: 429,
		title: 'Too Many Requests',
		desc: 'The user has sent too many requests in a given amount of time ("rate limiting").',
	},
	{
		code: 500,
		title: 'Internal Server Error',
		desc: 'The server has encountered a situation it does not know how to handle.',
	},
	{
		code: 502,
		title: 'Bad Gateway',
		desc: 'This error response means that the server, while working as a gateway to get a response needed to handle the request, got an invalid response.',
	},
	{
		code: 503,
		title: 'Service Unavailable',
		desc: 'The server is not ready to handle the request.',
	},
	{
		code: 504,
		title: 'Gateway Timeout',
		desc: 'This error response is given when the server is acting as a gateway and cannot get a response in time.',
	},
]

const filteredCodes = computed(() => {
	const q = search.value.toLowerCase()
	return codes.filter(
		c =>
			c.code.toString().includes(q) ||
			c.title.toLowerCase().includes(q) ||
			c.desc.toLowerCase().includes(q),
	)
})

function getClass(code) {
	if (code >= 500) return 'server-error'
	if (code >= 400) return 'client-error'
	if (code >= 300) return 'redirect'
	if (code >= 200) return 'success'
	return 'info'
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

.search-bar {
	margin-bottom: 2rem;
	input {
		width: 100%;
		padding: 1rem;
		font-size: 1.1rem;
		border-radius: 8px;
		border: 1px solid var(--border);
		background: var(--bg-secondary);
		color: var(--text-primary);
	}
}

.codes-list {
	display: grid;
	gap: 1rem;
}

.code-card {
	display: flex;
	gap: 1.5rem;
	background: var(--bg-secondary);
	padding: 1.5rem;
	border-radius: var(--radius-md);
	border: 1px solid var(--border);
	align-items: flex-start;

	.code-num {
		font-size: 2rem;
		font-weight: 800;
		min-width: 80px;
	}
	.code-title {
		font-size: 1.2rem;
		font-weight: 700;
		margin-bottom: 0.5rem;
		color: var(--text-primary);
	}
	.code-desc {
		color: var(--text-secondary);
		line-height: 1.5;
	}

	&.info .code-num {
		color: var(--accent);
	}
	&.success .code-num {
		color: var(--success);
	}
	&.redirect .code-num {
		color: var(--warning);
	}
	&.client-error .code-num {
		color: var(--error);
	}
	&.server-error .code-num {
		color: var(--accent);
	}
}

@media (max-width: $mobile) {
	.code-card {
		flex-direction: column;
		gap: 0.5rem;

		.code-num {
			font-size: 1.5rem;
			min-width: unset;
		}
	}
}
</style>
