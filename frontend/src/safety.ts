/** Source age is measured in calendar months, with the day clamped for shorter months. */
export function sourceNeedsRechecking(lastVerified: string, now = new Date()): boolean {
  if (!/^\d{4}-\d{2}-\d{2}$/.test(lastVerified)) return true;
  const date = new Date(`${lastVerified}T00:00:00Z`);
  if (!Number.isFinite(date.getTime()) || date.toISOString().slice(0, 10) !== lastVerified)
    return true;
  const today = new Date(Date.UTC(now.getUTCFullYear(), now.getUTCMonth(), now.getUTCDate()));
  const monthStart = new Date(Date.UTC(today.getUTCFullYear(), today.getUTCMonth() - 6, 1));
  const lastDay = new Date(
    Date.UTC(monthStart.getUTCFullYear(), monthStart.getUTCMonth() + 1, 0),
  ).getUTCDate();
  const cutoff = new Date(
    Date.UTC(
      monthStart.getUTCFullYear(),
      monthStart.getUTCMonth(),
      Math.min(today.getUTCDate(), lastDay),
    ),
  );
  return date < cutoff || date > today;
}
