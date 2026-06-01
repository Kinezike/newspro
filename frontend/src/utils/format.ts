/**
 * Format a number with thousand separators.
 * @param value - The number to format
 * @param decimals - Number of decimal places (default: 2)
 * @returns Formatted number string
 */
export function formatNumber(value: number | null | undefined, decimals: number = 2): string {
  if (value === null || value === undefined) return "--";
  return value.toLocaleString("zh-CN", {
    minimumFractionDigits: decimals,
    maximumFractionDigits: decimals,
  });
}

/**
 * Format a number as a percentage.
 * @param value - The percentage value (e.g., 5.23 means 5.23%)
 * @param decimals - Number of decimal places (default: 2)
 * @returns Formatted percentage string with sign
 */
export function formatPercent(value: number | null | undefined, decimals: number = 2): string {
  if (value === null || value === undefined) return "--";
  const sign = value > 0 ? "+" : "";
  return `${sign}${value.toFixed(decimals)}%`;
}

/**
 * Format a date string to Chinese format.
 * @param dateStr - ISO date string or Date object
 * @param includeTime - Whether to include time (default: false)
 * @returns Formatted date string (e.g., "2024-01-15" or "2024-01-15 14:30")
 */
export function formatDate(
  dateStr: string | Date | null | undefined,
  includeTime: boolean = false
): string {
  if (!dateStr) return "--";
  const date = typeof dateStr === "string" ? new Date(dateStr) : dateStr;

  if (isNaN(date.getTime())) return "--";

  const year = date.getFullYear();
  const month = String(date.getMonth() + 1).padStart(2, "0");
  const day = String(date.getDate()).padStart(2, "0");

  if (!includeTime) return `${year}-${month}-${day}`;

  const hours = String(date.getHours()).padStart(2, "0");
  const minutes = String(date.getMinutes()).padStart(2, "0");
  return `${year}-${month}-${day} ${hours}:${minutes}`;
}

/**
 * Format a large monetary amount in Chinese units (万/亿).
 * @param value - Amount in yuan
 * @param decimals - Number of decimal places (default: 2)
 * @returns Formatted amount string
 */
export function formatAmount(value: number | null | undefined, decimals: number = 2): string {
  if (value === null || value === undefined) return "--";

  const absValue = Math.abs(value);
  const sign = value < 0 ? "-" : "";

  if (absValue >= 1e8) {
    return `${sign}${(absValue / 1e8).toFixed(decimals)}亿`;
  }
  if (absValue >= 1e4) {
    return `${sign}${(absValue / 1e4).toFixed(decimals)}万`;
  }
  return `${sign}${absValue.toFixed(decimals)}`;
}

/**
 * Get CSS class for positive/negative values (for color coding).
 * @param value - The numeric value
 * @returns Tailwind color class string
 */
export function getChangeColor(value: number | null | undefined): string {
  if (value === null || value === undefined || value === 0) return "text-text-secondary";
  return value > 0 ? "text-success" : "text-danger";
}
