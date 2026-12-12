import { useCallback, useEffect, useRef, useState } from "react";

import { searchEvents } from "../api/client.js";

export function useEvents() {
  const [events, setEvents] = useState([]);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState("");
  const latestRequest = useRef(0);

  const search = useCallback(async (filters = {}) => {
    const requestNumber = ++latestRequest.current;
    setIsLoading(true);
    setError("");
    try {
      const results = await searchEvents(filters);
      if (requestNumber === latestRequest.current) setEvents(results);
      return results;
    } catch (requestError) {
      if (requestNumber === latestRequest.current) setError(requestError.message);
      throw requestError;
    } finally {
      if (requestNumber === latestRequest.current) setIsLoading(false);
    }
  }, []);

  useEffect(() => {
    search({}).catch(() => {});
  }, [search]);

  return { events, isLoading, error, search };
}
