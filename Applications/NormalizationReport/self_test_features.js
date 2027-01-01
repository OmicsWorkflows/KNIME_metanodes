/* Run with Node.js >= 16: node self_test_features.js
   Exercises the feature logic without a DOM or external dependencies. */
'use strict';
const fs=require('fs'),vm=require('vm'),assert=require('assert'),path=require('path');
const html=fs.readFileSync(path.join(__dirname,'report_template.html'),'utf8');
const source=html.slice(html.indexOf('// Feature analysis:'),html.lastIndexOf('</script>'));
let context=vm.createContext({console,performance,setTimeout,TextDecoder,Uint8Array,DataView,Map,Set,Array,Number,Math,Promise,assert,
  $:()=>({textContent:'fixture'}),dataFingerprint:s=>'id:'+s,binYield:()=>new Promise(r=>setTimeout(r,0)),schedulePrefs:()=>{},heatMetrics:[],enumPrefs:{},numberPrefs:{},v3state:{},clusterState:(metric,ctx)=>ctx?.clusters?.[metric]||{basis:"original",linkage:"average"},btoa:s=>Buffer.from(s,"binary").toString("base64")});
vm.runInContext(source+String.raw`
let featureState=featureDefaults(),featureSelection=new Set(),featureDataPromise;
const d={columns:['Protein IDs','Fasta headers','Genes'],keys:['R0','R1','R2','R3','R4'],rows:[['UPS1;P1','Homo sapiens','GENE1'],['UPS2','Yeast','GENE2'],['P2','Homo sapiens','GENE3'],['UPS3','Homo sapiens','GENE4'],['','Yeast',null]]};
function eq(a,b){assert.strictEqual(JSON.stringify(a),JSON.stringify(b))}
(async()=>{
  eq(featureRowsPassing(d),[0,1,2,3,4]);
  featureState.filters=[{}, {query:'UPS',op:'contains'}, {query:'homo',op:'contains'}];
  eq(featureRowsPassing(d),[0,3]);
  featureState.query='gene4';eq(featureRowsPassing(d),[3]);
  featureState.query='';featureState.filters[1]={query:'P1\nUPS3',op:'list'};eq(featureRowsPassing(d),[0,3]);
  featureState.filters[2]={query:'yeast',op:'not'};eq(featureRowsPassing(d),[0,3]);
  featureState.filters=[];featureState.only=true;featureSelection=new Set(['R1','R3']);eq(featureRowsPassing(d),[1,3]);
  featureState.only=false;featureState.sort=0;featureState.reverse=true;eq(featureRowsPassing(d),[4,3,2,1,0]);
  // Restore old single-column / list filter, named sets and overlay preferences.
  restoreFeaturePrefs({identity:featureIdentity(),query:'UPS1\nUPS3',field:'0',op:'list',selected:['R0','R3'],sets:[{name:'UPS',keys:['R0','R3']}],hover:[0],label:'0'});
  eq(featureRowsPassing(d),[0,3]);eq([...featureSelection],['R0','R3']);eq(featurePrefs().filters[1],{query:'UPS1\nUPS3',op:'list'});
  const round=JSON.parse(JSON.stringify(featurePrefs()));restoreFeaturePrefs(round);eq(featureRowsPassing(d),[0,3]);eq(featureState.hover,[0]);eq(featureState.sets[0].keys,['R0','R3']);
  restoreFeaturePrefs({identity:'different',selected:['R0']});assert.strictEqual(featureSelection.size,0);
  assert.strictEqual(featureTSV('=1+1'),"'=1+1");assert.strictEqual(featureTSV(-2.5),'-2.5');
  assert.strictEqual(featureTSV('a\tb'),'"a\tb"');assert.strictEqual(featureText('<img src=x>'),'&lt;img src=x&gt;');
  // Matrix value ordering is independent of annotation order. Both NPZ memory orders.
  const sourceRows=[[1,3,8],[2,4,NaN],[3,5,4],[4,NaN,2]],keys=['R3','R1','R0','R2'];
  let loadMatrix;
  for(let fortran of [false,true]){
    const buffer=new ArrayBuffer(8*12),view=new DataView(buffer);
    for(let i=0;i<4;i++)for(let j=0;j<3;j++)view.setFloat64(8*(fortran?j*4+i:i*3+j),sourceRows[i][j],true);
    loadMatrix=async()=>({a:{shape:[4,3],view,fortran,descr:'<f8'},names:['A','B','C'],rowKeys:keys});
    // vm global binding for featureMatrix()
    globalThis.loadMatrix=loadMatrix;
    const m=await featureMatrix({names:['B','A','C']});
    eq(m.row('R0'),[5,3,4]);eq(m.row('R3'),[3,1,8]);eq(m.row('missing'),[null,null,null]);assert(!m.has('missing'));
    const r={names:['B','A','C'],groups:['g','g','h'],settings:{design:'g,g,h'},subset:'all-samples'},sel=['R0','R1','R2','R3','missing'],active=()=>true,ctx={clusters:{},wholeOrder:true,universe:'all',diagnostics:{pca:'center',pcaTop:'0'}};
    let qc=metric=>selectedQCRecord(m,sel,r,metric,ctx,10,active,()=>{});
    let q=await qc('sample');eq(q.counts,[3,4,3]);assert.strictEqual(q.n,5);assert.strictEqual(q.mapped,4);eq(q.frequency,[1,0,2,2]);
    q=await qc('shared');eq(q.shared,[[3,3,2],[3,4,3],[2,3,3]]);
    q=await qc('pearson');assert(Math.abs(q.pearson[0][1]-1)<1e-12);assert(q.pearson[1][2]<-.99);assert.strictEqual(q.pearson[0][2],null);
    q=await qc('jaccard');eq(q.jaccard,[[1,.75,.5],[.75,1,.75],[.5,.75,1]]);
    q=await qc('box');assert.strictEqual(q.boxes[1].median,2.5);
    q=await qc('density');assert(Math.abs(q.density.curves[0].reduce((a,b)=>a+b,0)*(q.density.x[1]-q.density.x[0])-1)<1e-10);
    q=await qc('pca');assert.strictEqual(q.pca.center.n_complete,2);
    ctx.universe='present';q=await qc('sample');assert.strictEqual(q.n,4);eq(q.frequency,[0,0,2,2]);
    ctx.wholeOrder=false;ctx.clusters.jaccard={basis:'jaccard',linkage:'average'};q=await qc('jaccard');assert.strictEqual(q.clustering['jaccard-average'].branches.length,2);
    await assert.rejects(selectedQCRecord(m,sel,r,'shared',ctx,10,()=>false,()=>{}),/cancelled/);
  }
  let v={x:[1,2,3,4],y:[2,4,6,8],rows:[1,2,3,4],mean:[1.5,3,4.5,6],delta:[1,2,3,4]};
  let sub=featurePairSubset(v,{rowKeys:['A','B','C','D']},new Set(['B','C','D']));eq(sub.x,[2,3,4]);assert.strictEqual(featurePairPearson(sub),1);assert.strictEqual(featurePairPearson({x:[1,1,1],y:[1,2,3]}),null);
  console.log('Feature filtering, migration, TSV escaping, RowID linkage, selection-only pair and QC tests passed.');
})().catch(e=>{console.error(e);globalThis.failed=true})
`,context);
setTimeout(()=>{if(context.failed)process.exitCode=1},100);
