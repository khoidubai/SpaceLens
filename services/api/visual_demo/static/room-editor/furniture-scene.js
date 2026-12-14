import * as THREE from 'three';
export function buildFurniture(item) {
  const g=new THREE.Group();g.name='furniture_'+item.id;
  g.userData={furniture_id:item.id,source:'user_defined',...item};
  const main=new THREE.MeshStandardMaterial({color:item.color,roughness:.7});
  const dark=new THREE.MeshStandardMaterial({color:0x252c36,roughness:.6});
  const light=new THREE.MeshStandardMaterial({color:0xe5dfcf,roughness:.9});
  function box(x,y,z,w,h,d,mat=main) { const m=new THREE.Mesh(new THREE.BoxGeometry(w,h,d),mat);m.position.set(x,y,z);g.add(m);return m; }
  function cylinder(x,y,z,r,h,mat=dark){const m=new THREE.Mesh(new THREE.CylinderGeometry(r,r,h,24),mat);m.position.set(x,y,z);g.add(m);return m;}
  const legs=(top=.9)=>{for(const x of [-.4,.4])for(const z of [-.38,.38])box(x,top/2,z,.055,top,.055,dark);};
  const k=item.kind;
  if(['desk','gaming-desk','dining-table','coffee-table','l-desk'].includes(k)){
    if(k==='l-desk'){box(0,.94,-.3,1,.12,.4);box(-.3,.94,.2,.4,.12,.6);}
    else box(0,.94,0,1,.12,1);
    legs();
    if(k==='gaming-desk'){box(0,1.005,-.46,.9,.015,.035,light);box(-.42,.62,0,.04,.5,.75);}
  }else if(['office-chair','gaming-chair','dining-chair','stool'].includes(k)){
    const seat=k==='stool'?.9:.43;box(0,seat,0,.9,.12,.85);legs(seat);
    if(k!=='stool')box(0,.75,.38,.86,.5,.12);
    if(k==='office-chair'||k==='gaming-chair')for(const x of [-.44,.44])box(x,.58,0,.08,.07,.65,dark);
    if(k==='gaming-chair') {box(0,.94,.38,.45,.12,.16,dark);box(0,.75,.3,.15,.4,.05,light);}
  }else if(k==='sofa'||k==='armchair'){
    box(0,.22,0,1,.32,1,dark);box(0,.48,-.06,.84,.22,.8);box(0,.77,.4,1,.46,.2);
    for(const x of [-.45,.45])box(x,.6,0,.1,.35,1);
    if(k==='sofa')box(0,.6,-.03,.015,.015,.7,dark);
  }else if(k==='bookshelf'||k==='wardrobe'||k==='cabinet'){
    box(0,.5,.46,1,1,.08);for(const x of [-.46,.46])box(x,.5,0,.08,1,1);
    for(const y of [0,.25,.5,.75,1])box(0,y,0,1,.035,1);
    if(k==='bookshelf')for(let i=0;i<9;i++)box(-.36+i*.09,.64,-.07,.06,.2,.55,i%2?main:light);
    else {for(const x of [-.25,.25]){box(x,.5,-.47,.48,.95,.06);box(x+(x<0?.17:-.17),.5,-.52,.025,.12,.03,dark);}}
  }else if(k.endsWith('bed')){
    box(0,.28,0,1,.18,1,dark);box(0,.58,0,.96,.4,.96);box(0,.8,.3,.9,.12,.25,light);
    if(k==='folding-bed'){legs(.28);box(0,.45,0,.025,.05,1,dark);}
    else box(0,.78,.46,1,.44,.08);
  }else if(k==='fan'){
    cylinder(0,.025,0,.42,.05);cylinder(0,.4,0,.035,.75);
    const ring=new THREE.Mesh(new THREE.TorusGeometry(.38,.025,8,40),dark);ring.position.set(0,.78,0);g.add(ring);
    const hub=cylinder(0,.78,0,.08,.1,main);hub.rotation.x=Math.PI/2;
    for(let i=0;i<3;i++){const blade=box(0,.78,0,.12,.65,.035);blade.rotation.z=i*Math.PI*2/3;}
  }else if(k==='air-conditioner'){
    box(0,.5,0,1,1,1);box(0,.18,-.51,.9,.16,.025,dark);
    for(let i=0;i<4;i++)box(0,.12+i*.06,-.53,.86,.015,.015);
  }else if(k==='painting'){
    box(0,.5,0,1,1,1,dark);box(0,.5,-.51,.88,.84,.02,main);
    box(-.14,.5,-.53,.22,.5,.02,light);box(.15,.3,-.54,.3,.2,.02);
  }
  const bounds=new THREE.Box3().setFromObject(g),size=bounds.getSize(new THREE.Vector3()),center=bounds.getCenter(new THREE.Vector3());
  for(const child of g.children)child.position.sub(new THREE.Vector3(center.x,bounds.min.y,center.z));
  g.scale.set(item.width/size.x,item.height/size.y,item.depth/size.z);g.position.set(item.position.x,item.position.y,item.position.z);
  g.rotation.y=item.rotation*Math.PI/180;return g;
}
