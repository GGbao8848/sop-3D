// Distances in metres, y points up. +z is the operator edge.
// EP04 reference dimensions, not an engineering drawing.
export const PALETTE = {
  cyan: 0x3fe0ff,
  green: 0x46e6a8,
  amber: 0xffb547,
  red: 0xff5f56,
  bench: 0x2b5f47,
};

export const layout = {
  bench: { width:3, depth:1.7, top:.86, thickness:.075 },
  part: { width:2.20, depth:.55, thickness:.035, base:.90, centerZ:.40 },
  studs: [[-.85,.15],[.85,.15],[.85,-.15],[-.85,-.15]],
  // Far side from the operator: bench back is z=-.85, desk front z=-.94.
  desk: [.46,0,-1.30],
  floorBin: null, // Optional [x,y,z]. Leave offstage for all EP04 shots.
  display: {yaw:-11,tilt:8}, // degrees, turns left towards operator, tilted up
  cam1: {position:[.15,2.27,-.12], aim:[.15,.85,.78]},
  // CAM 02: both the mast and the optical centre finish on the z=0 mid-plane.
  cam2: {from:[-1.25,1.1,.95], to:[-3.55,1.85,0], aim:[.15,.95,.35]},
  tool: {home:[0,.9,.72], restAngle:.18, pressAngle:.36, clearance:.110},
};

export const timeline = {
  duration:136.4, moveCamera:26, online:34, firstStud:98, step:2.5, hitDelay:.62,
};

// Preserve original EP04 camera cuts and composition.
export const SEGS = [
  { t0: 0, t1: 12, p: [2.90, 2.40, 3.40], q: [0.10, 1.00, 0.30], f: 40 },
  { t0: 12, t1: 26, p: [0.15, 3.45, 0.20], q: [0.10, 0.90, 0.35], f: 52, up: [0, 0, -1], feed: 'cam1' },
  { t0: 26, t1: 34, p: [2.60, 2.00, 3.00], q: [-1.80, 1.35, 0.30], f: 40 },
  { t0: 34, t1: 44, p: [-3.435, 1.822, 0], q: [-0.95, 1.02, 0.55], f: 22, feed: 'cam2' },
  { t0: 44, t1: 55, p: [-3.435, 1.822, 0], q: [-0.30, 1.05, 0.35], f: 26, feed: 'cam2' },
  { t0: 55, t1: 65, p: [-3.435, 1.822, 0], q: [0.00, 1.02, 0.30], f: 30, feed: 'cam2' },
  { t0: 65, t1: 80, p: [2.30, 2.50, 3.00], q: [0.00, 1.00, 0.30], f: 40 },
  { t0: 80, t1: 96, p: [-3.435, 1.822, 0], q: [-0.95, 1.05, 0.55], f: 22, feed: 'cam2' },
  { t0: 96, t1: 114, p: [-3.435, 1.822, 0], q: [0.00, 1.02, 0.30], f: 30, feed: 'cam2' },
  { t0: 114, t1: 119, p: [2.40, 2.60, 3.20], q: [0.00, 1.00, 0.30], f: 40 },
  { t0: 119, t1: 132, p: [2.90, 2.20, 3.60], q: [0.00, 1.05, 0.30], f: 40 },
  { t0: 132, t1: 136.4, p: [3.20, 2.40, 3.90], q: [0.00, 1.05, 0.30], f: 40 },
];
