import { useCallback, useEffect, useRef, useState } from "react";
import { errorMessage } from "../services/api";

/** Runs an async loader on mount (and when deps change) and tracks loading/error state. */
export function useAsync(loader, deps = []) {
  const [state, setState] = useState({ data: null, loading: true, error: "" });
  const alive = useRef(true);
  const run = useCallback(async () => {
    setState((s) => ({ ...s, loading: true, error: "" }));
    try {
      const data = await loader();
      if (alive.current) setState({ data, loading: false, error: "" });
    } catch (err) {
      if (alive.current) setState({ data: null, loading: false, error: errorMessage(err) });
    }
  }, deps); // eslint-disable-line react-hooks/exhaustive-deps
  useEffect(() => { alive.current = true; run(); return () => { alive.current = false; }; }, [run]);
  return { ...state, reload: run };
}

export function useDebounced(value, delay = 300) {
  const [debounced, setDebounced] = useState(value);
  useEffect(() => { const t = setTimeout(() => setDebounced(value), delay); return () => clearTimeout(t); }, [value, delay]);
  return debounced;
}
