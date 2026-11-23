import assert from 'node:assert/strict';
import {createHash} from 'node:crypto';
import {readFile} from 'node:fs/promises';
import {resolve} from 'node:path';
import {pathToFileURL} from 'node:url';
const from=pathToFileURL(resolve(process.env.THREE_ROOT,'examples/jsm/loaders/GLTFLoader.js')).href;
const {GLTFLoader}=await import(from);
const [before,after]=await Promise.all(process.argv.slice(2).map(async(path)=>{
  const file=await readFile(path);
  return (await new GLTFLoader().parseAsync(file.buffer.slice(file.byteOffset,file.byteOffset+file.byteLength),'')).scene.getObjectByName('ChibaTerrain').geometry;
}));
const checksum=(obj)=>createHash('sha256').update(Buffer.from(obj.array.buffer,obj.array.byteOffset,obj.array.byteLength)).digest('hex');
for (const [name,a,b] of [
  ['position',before.attributes.position,after.attributes.position],
  ['normal',before.attributes.normal,after.attributes.normal],
  ['index',before.index,after.index],
]) {
  assert.equal(checksum(a),checksum(b),name);
  console.log(name,checksum(b));
}
const original=checksum(before.attributes.color), now=checksum(after.attributes.color);
assert.notEqual(original,now);
console.log('class-informed color changed; no geometric change');
