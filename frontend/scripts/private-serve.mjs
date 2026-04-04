import { createReadStream, existsSync } from "node:fs"
import { readFile } from "node:fs/promises"
import { createServer } from "node:http"
import { extname, join, normalize } from "node:path"
import { isIP } from "node:net"

const host = process.env.PRIVATE_BIND_HOST || "127.0.0.1"
const port = Number(process.env.PRIVATE_PORT || "4180")
const distDir = join(process.cwd(), "dist")

if (!existsSync(distDir)) {
  console.error("Missing frontend/dist. Run `npm run build` first.")
  process.exit(1)
}

const allowlist = new Set(
  (process.env.AUTHORIZED_IPS || "127.0.0.1,::1")
    .split(",")
    .map((ip) => ip.trim())
    .filter(Boolean),
)
const authorizedNetworks = (process.env.AUTHORIZED_NETWORKS || "")
  .split(",")
  .map((network) => network.trim())
  .filter(Boolean)

const contentTypes = {
  ".css": "text/css; charset=utf-8",
  ".html": "text/html; charset=utf-8",
  ".js": "application/javascript; charset=utf-8",
  ".json": "application/json; charset=utf-8",
  ".svg": "image/svg+xml",
  ".woff": "font/woff",
  ".woff2": "font/woff2",
}

const normalizeIp = (value) => {
  if (!value) return ""
  if (value.startsWith("::ffff:")) return value.slice(7)
  return value
}

const ipv4ToInt = (ip) =>
  ip.split(".").reduce((value, part) => (value << 8) + Number.parseInt(part, 10), 0) >>> 0

const isIpv4InCidr = (ip, cidr) => {
  const [range, prefixLengthText] = cidr.split("/")
  const prefixLength = Number.parseInt(prefixLengthText, 10)
  if (isIP(ip) !== 4 || isIP(range) !== 4 || Number.isNaN(prefixLength)) return false
  const mask = prefixLength === 0 ? 0 : (0xffffffff << (32 - prefixLength)) >>> 0
  return (ipv4ToInt(ip) & mask) === (ipv4ToInt(range) & mask)
}

const isAuthorized = (ip) => {
  const normalized = normalizeIp(ip)
  if (allowlist.has(normalized)) return true
  return authorizedNetworks.some((cidr) => isIpv4InCidr(normalized, cidr))
}

const server = createServer(async (req, res) => {
  const remoteIp = normalizeIp(req.socket.remoteAddress)

  if (!isAuthorized(remoteIp)) {
    res.writeHead(403, { "Content-Type": "text/plain; charset=utf-8" })
    res.end("Forbidden: this Areda deployment only allows authorized business IPs.")
    return
  }

  const requestedPath = req.url === "/" ? "/index.html" : req.url || "/index.html"
  const cleanPath = normalize(requestedPath).replace(/^(\.\.[/\\])+/, "")
  const filePath = join(distDir, cleanPath)
  const safePath = filePath.startsWith(distDir) ? filePath : join(distDir, "index.html")

  try {
    const isHtmlFallback = !existsSync(safePath) || extname(safePath) === ""
    const finalPath = isHtmlFallback ? join(distDir, "index.html") : safePath
    const ext = extname(finalPath)
    const contentType = contentTypes[ext] || "application/octet-stream"

    if (ext === ".html") {
      const html = await readFile(finalPath)
      res.writeHead(200, { "Content-Type": contentType, "Cache-Control": "no-cache" })
      res.end(html)
      return
    }

    res.writeHead(200, { "Content-Type": contentType })
    createReadStream(finalPath).pipe(res)
  } catch (error) {
    res.writeHead(404, { "Content-Type": "text/plain; charset=utf-8" })
    res.end("Not found")
  }
})

server.listen(port, host, () => {
  console.log(`Areda private server listening on http://${host}:${port}`)
  console.log(`Authorized IPs: ${Array.from(allowlist).join(", ")}`)
  if (authorizedNetworks.length > 0) {
    console.log(`Authorized networks: ${authorizedNetworks.join(", ")}`)
  }
})
