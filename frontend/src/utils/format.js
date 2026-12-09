/** 金额、日期与风险评级的展示工具。 */

const WAN = 10_000
const YI = 100_000_000

/** 千分位数字，默认保留两位小数。 */
function formatNumber(value, digits = 2) {
  return value.toLocaleString('zh-CN', {
    minimumFractionDigits: digits,
    maximumFractionDigits: digits,
  })
}

/** 把“元”格式化为易读金额：≥1 亿显示亿，≥1 万显示万，否则显示元。 */
export function formatAum(value) {
  const amount = Number(value) || 0
  if (amount >= YI) {
    return `${formatNumber(amount / YI)} 亿`
  }
  if (amount >= WAN) {
    return `${formatNumber(amount / WAN)} 万`
  }
  return `${formatNumber(amount, 0)} 元`
}

/** 列表里统一按“万元”展示，保留两位小数。 */
export function formatWan(value) {
  const amount = Number(value) || 0
  return `${formatNumber(amount / WAN)} 万`
}

export function formatDate(value) {
  if (!value) return '—'
  const date = new Date(value)
  if (Number.isNaN(date.getTime())) return String(value)
  const pad = (number) => String(number).padStart(2, '0')
  return `${date.getFullYear()}-${pad(date.getMonth() + 1)}-${pad(date.getDate())}`
}

/** "稳健理财A,债券基金" → ["稳健理财A", "债券基金"] */
export function parseProducts(text) {
  if (!text) return []
  return String(text)
    .split(/[,，、;；]/)
    .map((item) => item.trim())
    .filter(Boolean)
}

export const RISK_LEVELS = ['保守型', '稳健型', '平衡型', '成长型', '进取型']

/** 风险评级对应的 Element Plus 标签颜色 */
export function riskTagType(level) {
  const map = {
    保守型: 'info',
    稳健型: 'success',
    平衡型: 'primary',
    成长型: 'warning',
    进取型: 'danger',
  }
  return map[level] || 'info'
}
