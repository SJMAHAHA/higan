import {decode} from './model.js';
// Transfer the decoded buffers without copying the high-resolution mesh.
self.onmessage=({data})=>{
 const parts=decode(data);
 const buffers=new Set();
 for(const p of parts){
    for(const v of Object.values(p))if(ArrayBuffer.isView(v))buffers.add(v.buffer);
    if(p.blend)for(const v of Object.values(p.blend))buffers.add(v.buffer);
 }
 self.postMessage(parts,Array.from(buffers));
};
