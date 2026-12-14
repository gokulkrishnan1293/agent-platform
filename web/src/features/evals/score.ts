/** Scores are 0 to 1; shown with two decimals, `—` before they exist. */
export const formatScore = (value: number | null | undefined) =>
  value === null || value === undefined ? '—' : value.toFixed(2);

export const signed = (value: number, digits = 2) => `${value > 0 ? '+' : ''}${value.toFixed(digits)}`;
