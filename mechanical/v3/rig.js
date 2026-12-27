// Fenrir-V3 16-DOF QDD wheel-legged kinematics (Fenrir >> wolf stance + inward-facing 4-bar pushrods).
// mm, degrees; X forward, Y left, Z up. Flat row-major 4x4 transforms.
const rad = Math.PI / 180
const I = [1,0,0,0, 0,1,0,0, 0,0,1,0, 0,0,0,1]

function mul(...args) {
  return args.reduce((a, b) =>
    a.map((_, i) => [0,1,2,3].reduce((v, k) => v + a[(i & 12) + k] * b[4 * k + (i % 4)], 0))
  )
}
function T(x, y, z) { const m = I.slice(); m[3] = x; m[7] = y; m[11] = z; return m }
function R(axis, q) {
  const i = (axis + 1) % 3, j = (axis + 2) % 3, m = I.slice()
  m[i * 5] = m[j * 5] = Math.cos(q)
  m[i * 4 + j] = -Math.sin(q)
  m[j * 4 + i] = Math.sin(q)
  return m
}
function invPoint(m, p) {
  return [0,1,2].map(i => p.reduce((v, x, k) => v + (x - m[k * 4 + 3]) * m[k * 4 + i], 0))
}

function solve(P, [height, pitch, roll, lift, reach]) {
  const body = mul(T(0, 0, height), R(1, -pitch * rad), R(0, roll * rad))
  const M = { body }, angles = {}
  const Y = P.rollY, O = P.offset, u = P.thigh, v = P.shin, rWheel = P.wheel.radius
  const wOffY = P.wheelCenterYOffset
  const crankR = P.fourBar.crankRadius

  for (const f of [1, -1]) {
    for (const s of [1, -1]) {
      const n = (f > 0 ? 'F' : 'H') + (s > 0 ? 'L' : 'R')
      const anchor = mul(body, T(f * P.hipX, s * Y, 0))
      const up = n === 'FL' ? lift : 0
      // When lifting FL wheel (step pose), also reach FL forward like As2-W stepping onto a rock/stair!
      const ext = f > 0 ? reach + up * 0.72 : reach
      const legPlaneY = Y + O
      const target = [f * (P.hipX + ext), s * legPlaneY, rWheel + up]
      const [x, y, z] = invPoint(anchor, target)
      const d2 = y * y + z * z - O * O
      if (!(d2 > 1)) throw Error(n + ' 侧摆几何奇异')
      const d = Math.sqrt(d2)
      const a = Math.atan2(y, -z) - Math.atan2(s * O, d)
      const c = (x * x + d * d - u * u - v * v) / (2 * u * v)
      if (!(Math.abs(c) < 0.999)) throw Error(n + ' 轮心超出可达范围')

      // Classic Fenrir / Go2-W wolf stance (>> when nose faces left): all 4 knees bend toward -X (rear)!
      const k = -Math.acos(c)
      const h = Math.atan2(-x, d) - Math.atan2(v * Math.sin(k), u + v * Math.cos(k))

      M[n + 'roll'] = mul(anchor, R(0, a))
      M[n + 'upper'] = mul(M[n + 'roll'], T(0, s * O, 0), R(1, h))
      M[n + 'lower'] = mul(M[n + 'upper'], T(0, 0, -u), R(1, k))
      M[n + 'wheel'] = mul(M[n + 'lower'], T(0, s * wOffY, -v), R(1, -k - h))

      // Parallel 4-bar knee pushrod hugging the belly side of both front & rear thighs:
      // Front leg (f=+1): rocker extends +Z (+crankR) in lower frame -> sits at -X (inner belly side of front thigh)
      // Rear leg (f=-1): rocker extends -Z (-crankR) in lower frame -> sits at +X (inner belly side of rear thigh)
      const zLocal = f * crankR
      const crankX = Math.sin(k) * zLocal
      const crankZ = Math.cos(k) * zLocal
      M[n + 'crank'] = mul(M[n + 'upper'], R(1, k))
      M[n + 'rod'] = mul(M[n + 'upper'], T(crankX, 0, crankZ))

      angles[n] = [a, h, k].map(r => r / rad)
      const shinTip = mul(M[n + 'lower'], T(0, 0, -v))
      if (Math.hypot(...invPoint(shinTip, target)) > 1e-5) throw Error(n + ' 轮心逆解误差')
    }
  }
  return { M, angles }
}

if (typeof window === 'undefined') {
  const P = require('./params.json')
  for (const [name, pose] of Object.entries(P.poses)) {
    for (let t = 0; t <= 40; t++) {
      solve(P, pose.map((x, i) => P.poses.prowl[i] + (x - P.poses.prowl[i]) * t / 40))
    }
  }
  console.log(JSON.stringify(Object.fromEntries(Object.entries(P.poses).map(([n, q]) => [n, solve(P, q)]))))
}
