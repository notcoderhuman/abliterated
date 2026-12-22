import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { assess, cacheBytes, rank, bestPerModel, compatibleCategories, GiB } from '../src/engine/index.ts';
import type { Model, Variant, Profile } from '../src/engine/index.ts';
const models: Model[] = JSON.parse(readFileSync(new URL('../data/models/catalogue.json', import.meta.url), 'utf8'));
const variants: Variant[] = JSON.parse(readFileSync(new URL('../data/quantizations/variants.json', import.meta.url), 'utf8'));
const model = models.find(m => m.id === 'failspy/Llama-3-8B-Instruct-abliterated')!;
const variant = variants.find(v => v.checkpoint_id === model.id && v.precision.value === 'Q4_K_M')!;
const base: Profile = {os:'linux',cpuArchitecture:'x86_64',ramGiB:32,storageGiB:100,mode:'dedicated',backend:'cuda',runtime:'llama.cpp',gpus:[{manufacturer:'NVIDIA',vramGiB:24}],context:4096,preference:'balanced',backendConfirmed:true,multiGpuConfirmed:false,osReserveGiB:4,gpuReserveGiB:1};
test('GQA F16 KV formula has known 512 MiB result',()=>assert.equal(cacheBytes(model,4096),512*1024**2));
test('explicit Qwen3 head dimension overrides hidden/head division',()=>{
 const m=models.find(m=>m.family.value==='qwen3')!; const d=m.dimensions.value!;
 assert.equal(cacheBytes(m,1000),2*d.num_hidden_layers!*1000*d.num_key_value_heads!*d.head_dim!*2);
});
test('GPU headroom gives Good, never an unmeasured Optimal',()=>assert.equal(assess(model,variant,base).status,'Good'));
test('CPU-only fit gives Workable with no VRAM',()=>{const r=assess(model,variant,{...base,mode:'cpu'});assert.equal(r.status,'Workable');assert.equal(r.vramGiB,0);});
test('low-memory CPU fails',()=>assert.equal(assess(model,variant,{...base,mode:'cpu',ramGiB:2,osReserveGiB:1}).status,'Incompatible'));
test('unknown architecture and multimodal do not use language formula',()=>{for(const change of [{family:{...model.family,value:'unknown'}},{model_type:{...model.model_type,value:'vision-language'}}])assert.equal(assess({...model,...change},variant,base).status,'Unknown');});
test('context and storage limits are enforced',()=>{
 assert.equal(assess(model,variant,{...base,context:100000}).status,'Incompatible');
 assert.equal(assess(model,variant,{...base,storageGiB:0}).status,'Incompatible');
 assert.equal(assess(model,variant,{...base,storageGiB:null}).status,'Unknown');
});
test('malformed hardware cannot yield compatibility',()=>{for(const ramGiB of [NaN,Infinity,-1,0])assert.equal(assess(model,variant,{...base,ramGiB}).status,'Unknown');});
test('unsupported formats and runtimes remain unknown',()=>{
 assert.equal(assess(model,{...variant,format:'MLX'},base).status,'Unknown');
 assert.equal(assess(model,variant,{...base,runtime:'other'}).status,'Unknown');
});
test('NVIDIA and OS backend compatibility is checked',()=>{
 assert.equal(assess(model,variant,{...base,gpus:[{manufacturer:'AMD',vramGiB:24}]}).status,'Incompatible');
 assert.equal(assess(model,variant,{...base,os:'macos'}).status,'Incompatible');
 assert.equal(assess(model,variant,{...base,backendConfirmed:false}).status,'Unknown');
});
test('unified pool is never doubled',()=>{
 const p={...base,mode:'unified' as const,os:'macos',cpuArchitecture:'arm64',backend:'metal',ramGiB:8,osReserveGiB:4};
 assert.equal(assess(model,variant,p).status,'Incompatible');
 assert.equal(assess(model,variant,{...p,ramGiB:32}).status,'Good');
});
test('offloading is conservative and explicit',()=>{const r=assess(model,variant,{...base,gpus:[{manufacturer:'NVIDIA',vramGiB:4}]});assert.equal(r.status,'Workable');assert.equal(r.offloading,true);assert.equal(r.vramGiB,null);});
test('multi-GPU does not pool without confirmed layer splitting',()=>{const p={...base,gpus:[{manufacturer:'NVIDIA',vramGiB:6},{manufacturer:'NVIDIA',vramGiB:6}]};assert.equal(assess(model,variant,p).status,'Unknown');const r=assess(model,variant,{...p,multiGpuConfirmed:true});assert.equal(r.status,'Workable');assert.ok(r.perDeviceGiB.every(n=>n<=6));assert.equal(assess(model,variant,{...p,multiGpuConfirmed:true,gpus:[{manufacturer:'NVIDIA',vramGiB:2},{manufacturer:'NVIDIA',vramGiB:2}]}).status,'Unknown');});
test('MoE keeps total file weights resident',()=>{const m=models.find(m=>m.density.value==='moe')!;const v=variants.find(v=>v.checkpoint_id===m.id&&v.format==='GGUF')!;const r=assess(m,v,{...base,ramGiB:256,storageGiB:1000,mode:'cpu'});assert.equal(r.weightGiB,v.weight_size_bytes.value!/GiB);});
test('exact boundary includes runtime and OS allowances',()=>{const r=assess(model,variant,{...base,mode:'cpu'});const minimum=r.ramGiB!;assert.equal(assess(model,variant,{...base,mode:'cpu',ramGiB:minimum-0.001}).status,'Incompatible');assert.equal(assess(model,variant,{...base,mode:'cpu',ramGiB:minimum+0.001}).status,'Workable');});
test('rank only actual compatible variants, group checkpoints and filter categories',()=>{
 const all=rank(models,variants,base);assert.ok(all.length);assert.ok(all.every(r=>variants.some(v=>v.id===r.variant.id)));
 const best=bestPerModel(all);assert.equal(new Set(best.map(r=>r.model.id)).size,best.length);
 assert.ok(!compatibleCategories(all).includes('audio-ai'));
 assert.ok(rank(models,variants,base,'coding').every(r=>r.model.capabilities.some(c=>c.category==='coding')));
});
test('preferences select different real precision tradeoffs',()=>{
 const group=variants.filter(v=>v.checkpoint_id===model.id);
 const quality=rank([model],group,{...base,preference:'quality',gpus:[{manufacturer:'NVIDIA',vramGiB:80}]})[0];
 const speed=rank([model],group,{...base,preference:'speed',gpus:[{manufacturer:'NVIDIA',vramGiB:80}]})[0];
 assert.notEqual(quality.variant.id,speed.variant.id);assert.equal(quality.assessment.tokensPerSecond,null);
});
