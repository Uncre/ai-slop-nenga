// Set absolute social preview URLs before a crawler receives the document.
export async function onRequest({ request, next }) {
  const response = await next()
  if (!response.headers.get("content-type")?.includes("text/html")) return response
  const origin = new URL(request.url).origin
  const absolute = {
    element(tag) {
      tag.setAttribute("content", new URL(tag.getAttribute("content"), origin).href)
    }
  }
  return new HTMLRewriter()
    .on('meta[property="og:url"]', absolute)
    .on('meta[property="og:image"]', absolute)
    .on('meta[name="twitter:image"]', absolute)
    .transform(response)
}
