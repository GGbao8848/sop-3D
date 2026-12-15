// Distances in metres, y points up. +z is the operator edge.
// Schematic EP06 coordinates, not an engineering drawing.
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
  studs: [[-0.545, 0.144], [-0.253, 0.144], [0.026, -0.078], [-0.95, -0.122], [-0.399, 0.004], [-0.566, -0.139], [-0.704, 0.123], [0.232, 0.147], [0.524, -0.135], [0.727, 0.108], [0.914, -0.117], [0.952, 0.169], [-0.95, 0.116], [-0.667, -0.09], [-0.248, -0.184], [-0.083, 0.11], [0.126, -0.148], [0.524, 0.121], [0.766, -0.141], [1.023, 0.012]],
  desk: [-2.30, 0, -.10],
  cam1: {position:[.15,2.27,-.12], aim:[.15,.85,.78]},
  cam2: {from:[-1.25,1.1,.95], to:[-3.55,1.85,.55], aim:[.15,.95,.35]},
  tool: {home:[0,.9,.72], restAngle:.18, pressAngle:.36, clearance:.110},
};

