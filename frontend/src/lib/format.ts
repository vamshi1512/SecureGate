import dayjs from "dayjs";
import relativeTime from "dayjs/plugin/relativeTime";

dayjs.extend(relativeTime);

export function formatDateTime(value: string | null | undefined) {
  if (!value) {
    return "Never";
  }
  return dayjs(value).format("MMM D, HH:mm");
}

export function formatDate(value: string | null | undefined) {
  if (!value) {
    return "Never";
  }
  return dayjs(value).format("MMM D");
}

export function formatRelative(value: string | null | undefined) {
  if (!value) {
    return "Never";
  }
  return dayjs(value).fromNow();
}

export function formatCompactNumber(value: number) {
  return new Intl.NumberFormat("en-US", { notation: "compact", maximumFractionDigits: 1 }).format(value);
}

export function formatPercent(value: number) {
  return `${value.toFixed(0)}%`;
}
