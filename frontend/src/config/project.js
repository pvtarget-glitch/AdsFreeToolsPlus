export const repositoryUrl = 'https://github.com/pvtarget-glitch/AdsFreeToolsPlus'
const candidate = (import.meta.env.VITE_USDT_TRC20_ADDRESS || '').trim()
export const usdtAddress = /^T[1-9A-HJ-NP-Za-km-z]{33}$/.test(candidate) ? candidate : ''
