const API_BASE = import.meta.env.VITE_API_BASE ?? "http://localhost:8000/api";

// Token refresh callback - will be set by App component
let tokenRefreshCallback = null;
let tokenUpdateCallback = null;

export function setTokenCallbacks(refreshCallback, updateCallback) {
  tokenRefreshCallback = refreshCallback;
  tokenUpdateCallback = updateCallback;
}

/**
 * Refresh the access token using the refresh token
 */
async function refreshAccessToken(refreshToken) {
  const res = await fetch(`${API_BASE}/auth/token/refresh/`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ refresh: refreshToken }),
  });

  const data = await res.json().catch(() => ({}));
  if (!res.ok) {
    throw new Error(data.detail ?? "Failed to refresh token");
  }
  return data;
}

/**
 * Verify if a token is valid
 */
export async function verifyToken(token) {
  const res = await fetch(`${API_BASE}/auth/token/verify/`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ token }),
  });

  const data = await res.json().catch(() => ({}));
  return res.ok && data.valid === true;
}

// Track if we're currently refreshing to prevent infinite loops
let isRefreshing = false;
let refreshPromise = null;

/**
 * Fetch with automatic token refresh on 401 errors
 */
export async function apiFetch(path, { method = "GET", body, token, skipAuth = false } = {}) {
  const headers = { "Content-Type": "application/json" };
  let currentToken = token;

  // Add authorization header if token is provided and is a string
  if (currentToken && typeof currentToken === "string" && currentToken.trim() && !skipAuth) {
    headers.Authorization = `Bearer ${currentToken}`;
  }

  let res = await fetch(`${API_BASE}${path}`, {
    method,
    headers,
    body: body ? JSON.stringify(body) : undefined,
  });

  // If we get a 401 and have a refresh callback, try to refresh the token
  if (res.status === 401 && tokenRefreshCallback && !skipAuth && path !== "/auth/token/refresh/") {
    // Prevent multiple simultaneous refresh attempts
    if (!isRefreshing) {
      isRefreshing = true;
      refreshPromise = (async () => {
        try {
          // Get refresh token from callback
          const refreshToken = tokenRefreshCallback();
          if (!refreshToken || typeof refreshToken !== "string") {
            throw new Error("No refresh token available");
          }
          
          // Refresh the access token
          const newTokens = await refreshAccessToken(refreshToken);
          
          // Validate new tokens are strings
          if (!newTokens.access || typeof newTokens.access !== "string") {
            throw new Error("Invalid token response from server");
          }
          
          // Update tokens via callback
          if (tokenUpdateCallback) {
            tokenUpdateCallback(newTokens);
          }
          
          return newTokens.access;
        } finally {
          isRefreshing = false;
          refreshPromise = null;
        }
      })();
    }
    
    // Wait for refresh to complete
    try {
      const newAccessToken = await refreshPromise;
      
      // Retry the original request with the new access token
      headers.Authorization = `Bearer ${newAccessToken}`;
      res = await fetch(`${API_BASE}${path}`, {
        method,
        headers,
        body: body ? JSON.stringify(body) : undefined,
      });
    } catch (refreshError) {
      // Refresh token invalid → force logout
      localStorage.removeItem("event_tokens");
      localStorage.removeItem("event_user");

      // Reload the page so App.jsx resets to logged-out state
      window.location.reload();

      throw new Error("Session expired. Please log in again.");
    }
  }

  const data = await res.json().catch(() => ({}));
  if (!res.ok) {
    let detail = data.detail ?? data.message ?? res.statusText;
    
    // Clean up error message if it's in array format
    if (typeof detail === "string") {
      if (detail.startsWith("['") && detail.endsWith("']")) {
        detail = detail.slice(2, -2);
      } else if (detail.startsWith('["') && detail.endsWith('"]')) {
        detail = detail.slice(2, -2);
      }
    }
    
    throw new Error(detail);
  }
  return data;
}

