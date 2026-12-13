// Scene coordinates are metres, Y up. +Z is the operator side; -X is the left side.
// The composition is illustrative, not a survey or a machine calibration.
export const layout = {
  size: { w: 2.3, h: 0.94, d: 1.05 },
  // P01–P04 relative to the fixture centre, [x,z].
  studs: [[-.27,.137],[-.27,-.137],[.27,-.137],[.27,.137]],
  bench: [0,0,0],
  fixture: [0,0,.028],
  cameras: {
    overhead: {position:[0,2.15,0],target:[0,1.045,0],fov:75},
    side: {position:[-3.15,1.8,0],target:[-.06,1.265,.026],fov:15.8},
    rearZ:-.46, showFov:false
  },
  // Studio materials, sRGB.
  colors: { enamel:0xf6f7f4, ink:0x192732, cabinet:0x224355, petrol:0x007579, orange:0xf46716 },
  light: { key:[-3.8,5.4,2.5], sky:.66, sunlight:2.68, environment:.64 },
  views: {
    overview: {eye:[-4.87,3.33,6.6],look:[-1.17,.99,0],fov:25.1},
    close: {eye:[-1.53,1.945,.95],look:[-.07,1.20,0],fov:31},
    bench: {eye:[1.5,2.14,3.15],look:[0,1.19,0],fov:30}
  }
};
