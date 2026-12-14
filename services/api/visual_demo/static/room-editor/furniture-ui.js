import {CATALOG,newFurniture,place} from './furniture.mjs';
import {change,RoomError} from './model.mjs?v=1';
export function setupFurniture(api) {
  const host=document.createElement('section');host.className='card furniture-card';
  document.querySelector('aside').children[0].after(host);
  let selected=null,dirty=false;
  const en=()=>api.language()==='en',word=(vi,eng)=>en()?eng:vi;
  function safe(fn){try{api.error();fn();}catch(e){api.error(e);}}
  function add(kind,point){safe(()=>{api.canEdit();const doc=api.room();if(!doc)throw new RoomError('photo_need_room');
    const c=CATALOG.find(c=>c[0]===kind);if(!c)return;
    let item=newFurniture(kind,doc.room,crypto.randomUUID(),c[en()?2:1]);
    if(point)item=place(item,doc.room,point.x,point.z);
    selected=item.id;dirty=false;api.apply(change(doc,d=>{(d.furniture||=[]).push(item);}));render();
  });}
  function select(id){if(dirty)throw new RoomError('apply_first');selected=id;render();}
  function render(){
    const doc=api.room(),items=doc?.furniture||[],item=items.find(f=>f.id===selected);
    if(!item)selected=null;
    if(dirty)return;
    host.innerHTML=`<div class="section-head"><h2>${word('Đồ vật & nội thất','Objects & furniture')}</h2><span class="badge">${items.length}/100</span></div>
      <p class="hint">${word('Kéo mẫu vào khung 3D hoặc bấm để thêm. Kéo đồ đã đặt để di chuyển; dùng góc nhìn từ trên để bố trí dễ hơn.','Drag a card into the 3D view or click to add. Drag placed objects to move; use Top view for easier placement.')}</p>
      <input id="furniture-search" placeholder="${word('Tìm đồ vật…','Search objects…')}" aria-label="${word('Tìm đồ vật','Search furniture')}">
      <div class="furniture-catalog"></div><div class="element-list furniture-list"></div>
      <form id="furniture-form" ${item?'':'hidden'}><h3>${word('Chỉnh đồ vật','Edit object')}</h3>
      <label>${word('Tên','Name')}<input name="label" maxlength="80" required></label><div class="fields">
      ${[['width',word('Rộng','Width')],['height',word('Cao','Height')],['depth',word('Sâu','Depth')],['x',word('X (tâm)','X (center)')],['y',word('Y (độ cao)','Y (elevation)')],['z',word('Z (tâm)','Z (center)')],['rotation',word('Xoay °','Rotation °')]].map(([key,label])=>`<label>${label}<input name="${key}" type="number" step="any" required></label>`).join('')}
      <label>${word('Màu','Color')}<input name="color" type="color"></label></div>
      <p class="hint">${word('Kích thước và vị trí dùng mét. Màu áp dụng cho phần chính của mẫu.','Dimensions and positions are meters. Color affects the main material.')}</p>
      <div class="form-actions"><button class="primary">${word('Áp dụng','Apply')}</button><button type="button" id="furniture-cancel">${word('Hủy sửa','Cancel')}</button><button type="button" id="furniture-delete" class="danger">${word('Xóa','Delete')}</button></div></form>`;
    const catalog=host.querySelector('.furniture-catalog');
    for(const c of CATALOG){const b=document.createElement('button');b.type='button';b.textContent=c[en()?2:1];b.draggable=!!doc;b.disabled=!doc;
      b.dataset.kind=c[0];b.onclick=()=>add(c[0]);b.ondragstart=e=>{e.dataTransfer.setData('application/x-spacelens-furniture',c[0]);e.dataTransfer.effectAllowed='copy';};catalog.append(b);}
    host.querySelector('#furniture-search').oninput=e=>{const q=e.target.value.toLocaleLowerCase();for(const b of catalog.children)b.hidden=!b.textContent.toLocaleLowerCase().includes(q);};
    for(const f of items){const b=document.createElement('button');b.type='button';b.textContent=f.label;b.dataset.furnitureId=f.id;b.classList.toggle('active',f.id===selected);b.onclick=()=>safe(()=>{api.canEdit();select(f.id);});host.querySelector('.furniture-list').append(b);}
    const form=host.querySelector('form');
    if(item){for(const key of ['label','width','height','depth','rotation','color'])form.elements[key].value=item[key];for(const key of ['x','y','z'])form.elements[key].value=item.position[key];api.viewer()?.select(item.id);}
    form.oninput=()=>{dirty=true;api.availability();};
    form.onsubmit=e=>{e.preventDefault();safe(()=>{api.canApply();const f={...item,position:{}};
      for(const key of ['width','height','depth','rotation'])f[key]=Number(form.elements[key].value);
      for(const key of ['x','y','z'])f.position[key]=Number(form.elements[key].value);
      f.color=form.elements.color.value;f.label=form.elements.label.value;
      const next=change(api.room(),d=>{d.furniture[d.furniture.findIndex(x=>x.id===item.id)]=f;});dirty=false;api.apply(next);render();});};
    host.querySelector('#furniture-cancel').onclick=()=>{dirty=false;api.error();render();api.availability();};
    host.querySelector('#furniture-delete').onclick=()=>safe(()=>{api.canApply();const next=change(api.room(),d=>{d.furniture=d.furniture.filter(x=>x.id!==selected);});dirty=false;selected=null;api.apply(next);});
  }
  const target=document.getElementById('viewer');
  target.addEventListener('dragover',e=>{if([...e.dataTransfer.types].includes('application/x-spacelens-furniture')){e.preventDefault();e.dataTransfer.dropEffect='copy';}});
  target.addEventListener('drop',e=>{const kind=e.dataTransfer.getData('application/x-spacelens-furniture');if(!kind)return;e.preventDefault();const p=api.viewer()?.floorPoint(e);if(p)add(kind,p);});
  return {render,select,pending:()=>dirty,clear:()=>{selected=null;dirty=false;render();},
    move:item=>safe(()=>{api.canEdit();selected=item.id;api.apply(change(api.room(),d=>{d.furniture[d.furniture.findIndex(f=>f.id===item.id)]=item;}));})};
}
