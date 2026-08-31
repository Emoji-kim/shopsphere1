const ACCESS_TOKEN_KEY = "shopsphere_access_token"
const REFRESH_TOKEN_KEY = "shopsphere_refresh_token"
const GUEST_CART_TOKEN_KEY = "shopsphere_guest_cart_token"

export const tokenStorage = {
  getAccessToken: () => localStorage.getItem(ACCESS_TOKEN_KEY),
  getRefreshToken: () => localStorage.getItem(REFRESH_TOKEN_KEY),
  setTokens: (access: string, refresh: string) => {
    localStorage.setItem(ACCESS_TOKEN_KEY, access)
    localStorage.setItem(REFRESH_TOKEN_KEY, refresh)
  },
  setAccessToken: (access: string) => {
    localStorage.setItem(ACCESS_TOKEN_KEY, access)
  },
  clear: () => {
    localStorage.removeItem(ACCESS_TOKEN_KEY)
    localStorage.removeItem(REFRESH_TOKEN_KEY)
  },
}

export const guestCartToken = {
  get: () => localStorage.getItem(GUEST_CART_TOKEN_KEY),
  set: (token: string) => localStorage.setItem(GUEST_CART_TOKEN_KEY, token),
  clear: () => localStorage.removeItem(GUEST_CART_TOKEN_KEY),
}
