// Procedural design assets, not reconstructed objects or manufacturer models.
export const CATALOG = [
  ['desk','Bàn làm việc','Desk',1.4,.75,.7],['l-desk','Bàn chữ L','L desk',1.6,.75,1.3],
  ['gaming-desk','Bàn gaming','Gaming desk',1.6,.78,.8],['dining-table','Bàn ăn','Dining table',1.8,.75,.9],
  ['office-chair','Ghế văn phòng','Office chair',.6,1.1,.6],['gaming-chair','Ghế gaming','Gaming chair',.65,1.3,.65],
  ['dining-chair','Ghế ăn','Dining chair',.48,.95,.5],['stool','Ghế đôn','Stool',.4,.5,.4],
  ['sofa','Sofa','Sofa',2,.85,.85],['armchair','Ghế bành','Armchair',.85,.9,.85],
  ['bookshelf','Tủ sách','Bookshelf',.9,1.8,.35],['wardrobe','Tủ quần áo','Wardrobe',1.5,2,.6],
  ['cabinet','Tủ thấp','Cabinet',1.2,.8,.45],['single-bed','Giường đơn','Single bed',1, .65,2],
  ['double-bed','Giường đôi','Double bed',1.6,.65,2],['folding-bed','Giường gấp','Folding bed',.8,.45,1.9],
  ['fan','Quạt đứng','Standing fan',.5,1.3,.4],['air-conditioner','Máy lạnh','Air conditioner',.9,.3,.23],
  ['painting','Tranh treo','Wall art',.7,.6,.05],['coffee-table','Bàn trà','Coffee table',1,.42,.6]
];
export const catalogItem = kind => CATALOG.find(item => item[0] === kind);
export function footprint(item) {
  const a = item.rotation * Math.PI / 180;
  return {x:(Math.abs(Math.cos(a))*item.width+Math.abs(Math.sin(a))*item.depth)/2,
    z:(Math.abs(Math.sin(a))*item.width+Math.abs(Math.cos(a))*item.depth)/2};
}
export function place(item, room, x, z) {
  const half = footprint(item);
  return {...item, position:{...item.position,
    x:Math.max(half.x,Math.min(room.width-half.x,x)),
    z:Math.max(half.z,Math.min(room.length-half.z,z))}};
}
export function newFurniture(kind, room, id, label) {
  const c = catalogItem(kind); if (!c) throw new Error('Unknown furniture');
  const scale = Math.min(1,room.width/c[3],room.height/c[4],room.length/c[5]);
  const item = {id,kind,label,source:'user_defined',width:c[3]*scale,height:c[4]*scale,depth:c[5]*scale,
    rotation:0,color:'#8b735c',position:{x:room.width/2,y:kind==='painting'||kind==='air-conditioner'?Math.max(0,room.height-c[4]*scale-.15):0,z:room.length/2}};
  return place(item,room,item.position.x,item.position.z);
}
export function validFurniture(item, room) {
  if (!item || !catalogItem(item.kind) || typeof item.id!=='string' || !/^[a-zA-Z0-9_-]{1,80}$/.test(item.id)
    || item.source!=='user_defined' || typeof item.label!=='string' || item.label.length>80
    || !/^#[0-9a-fA-F]{6}$/.test(item.color)) return false;
  if (![item.width,item.height,item.depth].every(n=>Number.isFinite(n)&&n>=.02&&n<=50)
    || !Number.isFinite(item.rotation)||Math.abs(item.rotation)>360) return false;
  const p=item.position, h=footprint(item), eps=1e-7;
  return p && [p.x,p.y,p.z].every(Number.isFinite) && p.x-h.x>=-eps && p.x+h.x<=room.width+eps
    && p.z-h.z>=-eps && p.z+h.z<=room.length+eps && p.y>=0 && p.y+item.height<=room.height+eps;
}
