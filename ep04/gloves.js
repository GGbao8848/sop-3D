import * as T from 'three';

// A single continuous field per glove; no cylinder/overlay z-fighting.
// Dimensions here in mm. Built just once at construction, not per frame.
const sat=x=>Math.min(1,Math.max(0,x));
function smooth(a,b,t){t=sat((t-a)/(b-a));return t*t*(3-2*t)}
function union(a,b,k){const t=Math.max(0,k-Math.abs(b-a));return Math.min(a,b)-.25*t*t/k}

function field(grip) {
  const step=grip?1.69:2.1;
  const [X,Y,Z]=grip?[-54,-49,-50]:[-67,-25,-146];
  const [nx,ny,nz]=grip?[81,59,90]:[76,44,110];
  const slab=nx*ny;
  const d=new Float32Array(slab*nz).fill(1000);
  // Evaluate each form in its own narrow band.
  function stamp(cx,cy,cz,rx,ry,rz,blend,fn){
    const pad=blend+step*2;
    const bounds=(c,o,r,n)=>[Math.max(0,Math.floor((c-o-r-pad)/step)),Math.min(n,Math.ceil((c-o+r+pad)/step))];
    const [i0,i1]=bounds(cx,X,rx,nx),[j0,j1]=bounds(cy,Y,ry,ny),[k0,k1]=bounds(cz,Z,rz,nz);
    for(let k=k0;k<k1;k++)for(let j=j0;j<j1;j++)for(let i=i0;i<i1;i++){
      const idx=k*slab+j*nx+i;
      const v=fn(X+i*step,Y+j*step,Z+k*step);
      d[idx]=union(v,d[idx],blend);
    }
  }
  function mass(x,y,z,a,b,c,blend=7){
    stamp(x,y,z,a,b,c,blend,(u,v,w)=>
      Math.min(a,b,c)*(Math.sqrt(((u-x)/a)**2+((v-y)/b)**2+((w-z)/c)**2)-1));
  }
  function bone(a,b,blend=1){
    const [x,y,z,r]=a,[u,v,w,q]=b;
    const dx=u-x,dy=v-y,dz=w-z,L=dx*dx+dy*dy+dz*dz;
    const R=Math.max(q,r);
    stamp((x+u)/2,(y+v)/2,(z+w)/2,Math.abs(dx)/2+R,Math.abs(dy)/2+R,Math.abs(dz)/2+R,blend,
      (i,j,k)=>{
        const px=i-x,py=j-y,pz=k-z;
        const t=sat((px*dx+py*dy+pz*dz)/L);
        return Math.sqrt((px-t*dx)**2+(py-t*dy)**2+(pz-t*dz)**2)-r-t*(q-r);
      });
  }
  function digit(points,join=2){
    for(let i=1;i<points.length;i++)bone(points[i-1],points[i],i===1?join:1.15);
  }
  if(grip){
    // First web space, metacarpals, thumb mound and the sleeve-facing wrist.
    mass(37,0,16,18.4,37.8,31);
    mass(40,-1,39,24,34,33);
    mass(45,-3,61,27.8,31,27);
    mass(46,-4,72,26,30,21);
    mass(19,12,29,19,20,18);
    for(let i=0;i<4;i++){
      const height=[26.4,8,-9.5,-25.2][i],r=[8.4,8.2,7.6,7.1][i];
      const points=[[37-2*i,height*.88,16,11-.25*i],[33-1.5*i,height,1,r+.9]];
      // Distal tips taper and stop at slightly different azimuths.
      const end=[-3.36,-3.65,-3.55,-3.17][i];
      for(let j=1;j<=10;j++){
        const a=end*j/10;
        const radius=(18.75+r)+3.7*Math.max(0,1-j/3)+.55*Math.sin(j*1.6);
        const y=height+1.2*Math.sin(a)+.6*i*Math.cos(a)-Math.max(0,j-7)*.35;
        points.push([radius*Math.cos(a),y,radius*Math.sin(a),r+.57*Math.cos(j*1.55)-.4*Math.max(0,j-8)]);
      }
      digit(points,4);
    }
    digit([[36,10,42,16],[17,18,35,13.2],[-3,17,32.4,11.8],
      [-19,15,29.8,11.2],[-30.5,11.6,22,10.5],[-34.8,8.8,11.8,9.75]],4);
    // Subtract a bore so the glove never enters the 36 mm handle.
    for(let k=0;k<nz;k++)for(let j=0;j<ny;j++)for(let i=0;i<nx;i++){
      const l=k*slab+j*nx+i;
      const inner=18.55;
      d[l]=-union(-d[l],Math.hypot(X+i*step,Z+k*step)-inner,1.5);
    }
  }else{
    mass(0,10,31,32,18,44);
    mass(-1,13,-12,43,17.6,42);
    mass(21,9,-4,21,18,27);
    for(let i=0;i<4;i++){
      const x=(i-1.5)*20,z=[-89,-108,-114,-102][i],r=[8.1,9.3,9.6,9.3][i];
      digit([[x,13,-25,12],[x,13,-45,r+1.3],[1.07*x,9,z+30,r],
        [1.13*x,5,z+13,r-.65],[1.16*x,1,z,r-.65]],4);
    }
    digit([[24,12,12,16],[39,11,-9,13],[54,7,-31,11.6],[66,3,-55,10.5]],5);
  }
  // A checkerboard of signs across a voxel face would put four triangles
  // on the same edge. Resolve it at the least certain sample instead.
  const planes=[[1,nx],[1,slab],[nx,slab]];
  for(let pass=0;pass<3;pass++){
    let edits=0;
    for(let i=slab;i<d.length-slab-nx-1;i++){
      if(Math.abs(d[i])>step*1.5)continue;
      for(const [a,b] of planes){
        if((d[i]<0)===(d[i+a]<0)||(d[i]<0)===(d[i+b]<0)||(d[i]<0)!==(d[i+a+b]<0))continue;
        let m=i;
        for(const q of [i+a,i+b,i+a+b])if(Math.abs(d[q])<Math.abs(d[m]))m=q;
        d[m]=d[m]<0?.035:-.035;edits++;
      }
    }
    if(!edits)break;
  }
  return {X,Y,Z,nx,ny,nz,step,slab,d};
}

// Surface nets: one smoothed vertex per crossed cell; quad across each
// sign-changing grid edge. Knit and nitrile share vertices and normals.
export function gloveMesh(grip,profile){
  const {X,Y,Z,nx,ny,nz,step,slab,d}=field(grip);
  const cell=new Int32Array(d.length).fill(-1);
  const corners=[0,1,nx,nx+1,slab,slab+1,slab+nx,slab+nx+1];
  const edges=[[0,1],[2,3],[4,5],[6,7],[0,2],[1,3],[4,6],[5,7],[0,4],[1,5],[2,6],[3,7]];
  const xyz=[],indices=[];
  for(let k=1;k<nz-1;k++)for(let j=1;j<ny-1;j++)for(let i=1;i<nx-1;i++){
    const l=k*slab+j*nx+i,inside=d[l]<0;
    if(Math.abs(d[l])>step*2.1)continue;
    let s=1;while(s<8&&(d[l+corners[s]]<0)===inside)s++;
    if(s===8)continue;
    let x=0,y=0,z=0,count=0;
    for(const [a,b] of edges){
      const u=d[l+corners[a]],v=d[l+corners[b]];
      if((u<0)===(v<0))continue;
      const t=u/(u-v),s=1-t;
      x+=s*(a&1)+t*(b&1);y+=s*((a>>1)&1)+t*((b>>1)&1);z+=s*(a>>2)+t*(b>>2);count++;
    }
    if(!count)continue;
    cell[l]=xyz.length/3;
    xyz.push(X+(i+x/count)*step,Y+(j+y/count)*step,Z+(k+z/count)*step);
    const emit=(e,s,t)=>{
      if(inside===(d[l+e]<0))return;
      const a=cell[l],b=cell[l-s],c=cell[l-s-t],f=cell[l-t];
      if(inside)indices.push(a,b,c,a,c,f);else indices.push(a,f,c,a,c,b);
    };
    emit(1,nx,slab);emit(nx,slab,1);emit(slab,1,nx);
  }
  const knit=new T.Color(profile.glove),pad=new T.Color(profile.palm);
  const col=[],uv=[];
  for(let i=0;i<xyz.length;i+=3){
    let x=xyz[i],y=xyz[i+1],z=xyz[i+2];
    let coating;
    if(grip){
      const r=Math.hypot(x,z),min=18.68+13.3*smooth(-27.8,-33,y);
      if(r<min){x*=min/r;z*=min/r}
      // Knit wraps the back; the rubber dip covers palm, thumb-tip and digits.
      coating=smooth(16,9,x+Math.max(z-16,0)*.44);
    }else{
      y=Math.max(-11.95,y);
      coating=smooth(6,1,y-.58*Math.max(0,-z-80)-.46*Math.max(0,x-50));
    }
    const color=knit.clone().lerp(pad,coating);
    col.push(color.r,color.g,color.b);uv.push((x+.53*z)*.01,(y+.33*z)*.01);
    xyz[i]=x*.001;xyz[i+1]=y*.001;xyz[i+2]=z*.001;
  }
  const geo=new T.BufferGeometry();
  geo.setIndex(indices);
  geo.setAttribute('position',new T.Float32BufferAttribute(xyz,3));
  geo.setAttribute('color',new T.Float32BufferAttribute(col,3));
  geo.setAttribute('uv',new T.Float32BufferAttribute(uv,2));
  geo.computeVertexNormals();
  return geo;
}
