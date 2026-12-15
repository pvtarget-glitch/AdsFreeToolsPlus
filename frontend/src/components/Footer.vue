<template>
	<footer class="footer">
		<div class="container">
			<div class="footer-content">
				<div class="footer-section">
					<h3>AdsFreeToolsPlus</h3>
					<p class="text-muted">
						Privacy-first toolkit.<br />
						No ads or analytics.
					</p>
				</div>

				<div class="footer-section">
					<h4>Links</h4>
					<ul>
						<li><router-link to="/">Tools</router-link></li>
						<li><router-link to="/about">About</router-link></li>
						<li><router-link to="/privacy">Privacy</router-link></li>
						<li><router-link to="/support">Support Us</router-link></li>
					</ul>
				</div>

				<div class="footer-section">
					<h4>Support</h4>
					<ul><li><a href="https://github.com/pvtarget-glitch/AdsFreeToolsPlus" target="_blank" rel="noopener noreferrer">Star on GitHub ↗</a></li></ul>
				</div>
			</div>

			<div class="footer-bottom">
				<p class="text-muted">
					🍪 This site has ZERO cookies | Made with ❤️ by privacy enthusiasts |
					<a href="https://github.com/pvtarget-glitch/AdsFreeToolsPlus" target="_blank" rel="noopener noreferrer"
						>Open Source</a
					>
				</p>
			</div>
		</div>
	</footer>
</template>

<style lang="scss" scoped>
@use '@/assets/styles/variables' as *;

.footer {
	background: var(--bg-secondary);
	border-top: 1px solid var(--border);
	padding: 3rem 0 1rem;
	margin-top: 4rem;
}

.footer-content {
	display: grid;
	grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
	gap: 2rem;
	margin-bottom: 2rem;

	@media (max-width: $mobile) {
		grid-template-columns: 1fr;
		gap: 1.5rem;
	}
}

.footer-section {
	h3,
	h4 {
		margin-bottom: 0.75rem;
		color: var(--text-primary);
	}

	ul {
		list-style: none;

		li {
			margin-bottom: 0.5rem;

			a {
				color: var(--text-secondary);

				&:hover {
					color: var(--accent);
				}
			}
		}
	}
}

.footer-bottom {
	text-align: center;
	padding-top: 2rem;
	border-top: 1px solid var(--border);

	p {
		margin: 0;
		font-size: 0.9rem;

		@media (max-width: $mobile) {
			font-size: 0.8rem;
		}
	}
}
</style>
