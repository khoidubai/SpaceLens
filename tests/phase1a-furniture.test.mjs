import test from 'node:test';
import assert from 'node:assert/strict';
import {CATALOG,newFurniture,place,validFurniture,footprint} from '../services/api/visual_demo/static/room-editor/furniture.mjs';
import {createRoom,change,serialize,parseRoom} from '../services/api/visual_demo/static/room-editor/model.mjs';
const dimensions={name:'test',width:6,length:5,height:3,wall_thickness:.15};
test('all20catalog objects roundtrip alongside legacy structural elements',()=>{
  let room=createRoom(dimensions);assert.equal(CATALOG.length,20);
  room=change(room,d=>{d.furniture=CATALOG.map((c,i)=>newFurniture(c[0],dimensions,'f'+i,c[2]));
    d.elements.push({id:'door',type:'door',label:'Door',source:'user_defined',wall:'back',offset:0,width:.9,height:2});});
  assert.deepEqual(parseRoom(serialize(room)),room);
  assert.ok(parseRoom(serialize(createRoom(dimensions))).furniture===undefined);
});
test('rotated bounds and elevation reject invalid edits atomically',()=>{
  const original=change(createRoom(dimensions),d=>{d.furniture=[newFurniture('l-desk',dimensions,'desk','Desk')];});
  for(const mutate of [f=>f.position.x=0,f=>f.position.y=3,f=>f.rotation=NaN,f=>f.color='red',f=>f.id=123,f=>f.width=0]){
    assert.throws(()=>change(original,d=>mutate(d.furniture[0])));assert.equal(original.furniture[0].position.x,3);
  }
  const f={...original.furniture[0],rotation:90};assert.ok(Math.abs(footprint(f).x-.65)<1e-7);
  assert.ok(validFurniture(place(f,dimensions,-50,500),dimensions));
  assert.throws(()=>change(original,d=>{d.furniture.push({...d.furniture[0]});}));
  assert.throws(()=>change(original,d=>{d.room.width=.5;}));
});
test('catalog adapts to a small room and wall items retain explicit elevation',()=>{
  const room={...dimensions,width:.5,length:.5,height:.5};
  for(const c of CATALOG)assert.ok(validFurniture(newFurniture(c[0],room,c[0],c[2]),room),c[0]);
  assert.ok(newFurniture('air-conditioner',dimensions,'ac','AC').position.y>2);
});
