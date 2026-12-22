export function trackUmamiEvent(
  eventName: string,
  data?: Record<string, string | number | boolean>
) {
  if (typeof window === "undefined") return;
  const w = window as unknown as {
    umami?: { track?: (name: string, payload?: Record<string, string | number | boolean>) => void };
  };
  if (typeof w.umami?.track === "function") {
    w.umami.track(eventName, data);
  }
}
