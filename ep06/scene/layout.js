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
  studs: [[-.545,.144],[-.253,.144],[-.253,-.112],[-.545,-.112],[-.399,.004],[-.659,-.126],[-.655,.124],[-.445,.099],[-.338,.096],[-.206,-.014],[-.157,.146],[-.307,-.158],[-.598,.018],[-.465,-.124]],
  desk: [-2.30, 0, -.10],
  cam1: {position:[.15,2.27,-.12], aim:[.15,.85,.78]},
  cam2: {from:[-1.25,1.1,.95], to:[-3.55,1.85,.55], aim:[.15,.95,.35]},
  tool: {home:[0,.9,.72], restAngle:.18, pressAngle:.36, clearance:.110},
};

