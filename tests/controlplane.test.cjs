const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');
const test = require('node:test');
const { webcrypto, createHash } = require('node:crypto');
const evidence = fs.readFileSync(path.join(__dirname,'../assets/controller-evidence.js'),'utf8');
function api(fetch) {
  const context = {window:{}, fetch, crypto:webcrypto, TextDecoder};
  vm.runInNewContext(evidence,context);
  return context.window.vllmHustControllerEvidence;
}
const source = fs.readFileSync(path.join(__dirname,'../assets/controlplane.js'),'utf8');
const validation = source.slice(source.indexOf('  function validate(value)'),source.indexOf('  function render()'));
function run(value) {
  const context={value,validateControllerRelease:api().validateControllerRelease,close:(a,b)=>Number.isFinite(a)&&Number.isFinite(b)&&Math.abs(a-b)<1e-5};
  vm.createContext(context);vm.runInContext(validation,context);return vm.runInContext('validate(value)',context);
}
function fixture() {
  const arm={tasks:2,completed_tasks:2,successful_requests:6,failed_requests:0,elapsed_seconds:10,input_tokens:100,output_tokens:20};
  const a={planned:2,successful:2,release_errors:0,elapsed_seconds:10};
  return {schema:'controller-product-results/v1',default_release:'fixture',releases:[{id:'fixture',repetitions_per_arm:1,result:{completed_pair:true,direct:arm,request_throttling_controller:{...arm,elapsed_seconds:8},time_reduction_percent:20},profiles:[{status:'complete',direct:a,controller:{...a,elapsed_seconds:12},time_reduction_percent:-20,same_client_request_bodies:true,same_per_case_engine_prompt_tokens:true},{status:'deferred'}],changelog:[]}]};
}
test('retain matched gains, negative dataset results and missing profiles',()=>assert.equal(run(fixture()).releases[0].profiles[0].time_reduction_percent,-20));
test('reject unmeasured or incomparable performance',()=>{
  for(const mutate of [
    d=>d.releases[0].result.direct.failed_requests=1,
    d=>d.releases[0].result.request_throttling_controller.input_tokens=99,
    d=>d.releases[0].result.request_throttling_controller.output_tokens=19,
    d=>d.releases[0].result.time_reduction_percent=90,
    d=>d.releases[0].profiles[0].same_client_request_bodies=false,
    d=>d.releases[0].profiles[0].same_per_case_engine_prompt_tokens=false,
    d=>d.releases[0].profiles[0].controller.release_errors=1,
    d=>d.releases[0].profiles[0].time_reduction_percent=20,
    d=>d.releases.push(d.releases[0])
  ]) { const d=fixture();mutate(d);assert.throws(()=>run(d)); }
});

// Synthetic consumer tests only. No measurement data is written to the website.
function streamedFixture() {
  const arm={tasks:112,completed_tasks:112,successful_requests:336,failed_requests:0,input_tokens:5992408,
    output_tokens:43516,cached_input_percent:20,elapsed_seconds:100};
  const entry={id:'r11',engine_release:'full-answer-b1-20261126-r11',report_path:'reports/controller-r11-test/README.md',
    max_num_seqs:36,state_resident_seats:54,repetitions_per_arm:1,profiles:[],changelog:[],
    result:{completed_pair:true,direct:arm,request_throttling_controller:{...arm,elapsed_seconds:110},time_reduction_percent:-10}};
  function timing(arm) {
    return {elapsed_seconds:arm.elapsed_seconds,cached_input_percent:arm.cached_input_percent,requests:336,
      input_tokens:arm.input_tokens,output_tokens:arm.output_tokens,output_tokens_per_second:arm.output_tokens/arm.elapsed_seconds,
      tpot_requests:335,mean_ttft_ms:30,mean_tpot_ms:6,ttft_p95_ms:45,ttft_p99_ms:62,tpot_p95_ms:8,tpot_p99_ms:10,
      end_to_end_p95_ms:500,end_to_end_p99_ms:600};
  }
  return {entry,record:{schema:'controller-r11-streamed-heavy-load/v1',engine_release:entry.engine_release,state_resident_seats:54,
    direct:timing(arm),controller:timing(entry.result.request_throttling_controller)}};
}
test('bind the R11 heavy load to the frozen population and release',()=>{
  const {entry}=streamedFixture();
  api().validateControllerRelease(entry);
  for(const mutate of [
    e=>e.engine_release='full-answer-b1-20261117-r8',
    e=>e.report_path='reports/controller-r8-test/README.md',
    e=>e.result.direct.successful_requests=335,
    e=>e.result.request_throttling_controller.input_tokens--,
    e=>e.result.direct.tasks=111
  ]){
    const {entry}=streamedFixture();mutate(entry);
    assert.throws(()=>api().validateControllerRelease(entry));
  }
});
test('R11 streaming rejects a different batch, incomplete tails and stale R8 sources',async()=>{
  const {entry,record}=streamedFixture();
  const {controllerStreamingPath:path}=api().controllerPaths('r11');
  const old=api().controllerPaths('r8').controllerStreamingPath;
  assert.notEqual(path,old);
  const missing=await api().loadControllerTimingSupplement({files:[{website_path:old}]},entry,path);
  assert.equal(missing,null);
  await assert.rejects(api().loadControllerTimingSupplement({files:[]},entry,old));
  async function read(row,corrupt=false){
    const bytes=Buffer.from(JSON.stringify(row));
    const file={website_path:path,bytes:bytes.length,sha256:createHash('sha256').update(bytes).digest('hex')};
    if(corrupt)bytes[10]^=1;
    return api(async url=>{
      assert.equal(url,'./'+path);
      return {ok:true,arrayBuffer:async()=>bytes};
    }).loadControllerTimingSupplement({files:[file]},entry,path);
  }
  assert.equal((await read(record)).controller.elapsed_seconds,110);
  await assert.rejects(read(record,true));
  for(const mutate of [
    v=>v.schema='controller-r8-streamed-heavy-load/v1',
    v=>v.engine_release='full-answer-b1-20261117-r8',
    v=>v.state_resident_seats=80,
    v=>v.direct.cached_input_percent++,
    v=>v.controller.input_tokens++,
    v=>delete v.direct.ttft_p99_ms,
    v=>v.controller.end_to_end_p95_ms=800,
    v=>{v.direct.elapsed_seconds++;v.direct.output_tokens_per_second=v.direct.output_tokens/v.direct.elapsed_seconds;}
  ]){
    const {record}=streamedFixture();mutate(record);
    await assert.rejects(read(record));
  }
});
