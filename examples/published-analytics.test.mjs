import assert from 'node:assert/strict';
import test from 'node:test';

const a = { ga4: 'G-TESTCASE1', metaPixel: '100000000001'};
const b = { ga4: 'G-TESTCASE2', metaPixel: '100000000002'};
const c = { ga4: 'G-TESTCASE3', metaPixel: '100000000003'};
function normalize(tags) {
  return { ga4: tags.ga4.trim().toUpperCase(), metaPixel: tags.metaPixel.trim()};
}
function publicationStatus(saved,liveVersion,deploys) {
  if (liveVersion===null) return 'unpublished';
  const published=deploys.get(liveVersion)?.analytics;
  if (published===undefined) return 'unknown';
  const current=normalize(saved);
  return current.ga4===published.ga4 && current.metaPixel===published.metaPixel
    ? 'matches built version' : 'publish required';
}
function buildReceipt(settings) {
  return {analytics:Object.freeze(normalize(settings))};
}
const v1=buildReceipt(a);
const v2=buildReceipt(b);
const deployments=new Map([[1,v1],[2,v2]]);

test('first publish is pending even though its settings are saved',()=>{
  assert.equal(publicationStatus(a,null,deployments),'unpublished');
});
test('a historical version with no analytics snapshot is unknown',()=>{
  assert.equal(publicationStatus(a,7,new Map([[7,{}]])),'unknown');
});
test('an in-flight build keeps the input that produced its HTML',()=>{
  const settings={...b};
  const receipt=buildReceipt(settings);
  Object.assign(settings,c);
  assert.deepEqual(receipt.analytics,b);
  assert.equal(publicationStatus(settings,2,new Map([[2,receipt]])),'publish required');
});
test('the version selected by the live pointer wins over a failed later build',()=>{
  const withFailed=new Map([...deployments,[3,{...buildReceipt(c),status:'failed'}]]);
  assert.equal(publicationStatus(c,2,withFailed),'publish required');
  assert.equal(publicationStatus(b,2,withFailed),'matches built version');
});
test('restoring an earlier version immediately compares with that version',()=>{
  assert.equal(publicationStatus(b,1,deployments),'publish required');
  assert.equal(publicationStatus(a,1,deployments),'matches built version');
});
test('clearing a live pixel is an edit until the no-pixel version is published',()=>{
  const cleared={...a, metaPixel: ''};
  assert.equal(publicationStatus(cleared,1,deployments),'publish required');
  const history=new Map([[1,v1],[4,buildReceipt(cleared)]]);
  assert.equal(publicationStatus(cleared,4,history),'matches built version');
  assert.equal(publicationStatus(cleared,1,history),'publish required');
});
test('the comparison uses normalized saved IDs, not a raw field spelling',()=>{
  assert.equal(publicationStatus({ ga4: ' g-testcase1 ', metaPixel: ' 100000000001 '},1,deployments),'matches built version');
});

test('release metadata and an observed public readback agree before verification',()=>{
  function confirmsHostedTags(receipt,served,hostsSynchronized) {
    return hostsSynchronized&&served!==null
      && receipt.ga4===served.ga4&&receipt.metaPixel===served.metaPixel;
  }
  assert.equal(confirmsHostedTags(v2.analytics,b,false),false);
  assert.equal(confirmsHostedTags(v2.analytics,null,true),false);
  assert.equal(confirmsHostedTags(v2.analytics,a,true),false);
  assert.equal(confirmsHostedTags(v2.analytics,b,true),true);
});
