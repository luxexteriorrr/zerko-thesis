(function(){
var d=app.documents.itemByName("thesis96_webread.indd");
function q(s){s=String(s);var r='"';for(var i=0;i<s.length;i++){var c=s.charCodeAt(i);if(c==34||c==92)r+="\\"+s.charAt(i);else if(c<32||c>126){var h=c.toString(16);while(h.length<4)h="0"+h;r+="\\u"+h;}else r+=s.charAt(i);}return r+'"';}
function v(x){if(x===undefined||x===null)return "null";return typeof x=="number"?String(Math.round(x*1000)/1000):typeof x=="boolean"?String(x):q(x);}
function G(f){try{return v(f());}catch(e){return "null";}}
var old=app.scriptPreferences.measurementUnit;app.scriptPreferences.measurementUnit=MeasurementUnits.POINTS;
var J=[];
try{
for(var p=0;p<72;p++){if(p>26&&p<58)continue;(function(){var pg=d.pages[p];var ox=pg.bounds[1];var A=[];
 var a1=pg.allPageItems;for(var k=0;k<a1.length;k++)A.push([a1[k],0]);
 var mi=pg.masterPageItems;for(var k=0;k<mi.length;k++)A.push([mi[k],1]);
 var IT=[];
 for(var i=0;i<A.length;i++)(function(o,m){var t=o.constructor.name,g;try{g=o.geometricBounds;}catch(e){return;}
  var mx=0;if(m){mx=G(function(){return 0})*1;}
  var r='{"t":'+q(t)+',"m":'+m+',"b":['+[v(g[0]),v(g[1]-ox),v(g[2]),v(g[3]-ox)]+']';
  r+=',"id":'+o.id+',"rot":'+G(function(){return o.rotationAngle})+',"fill":'+G(function(){return o.fillColor.name})+',"tint":'+G(function(){return o.fillTint})+',"vis":'+G(function(){return o.itemLayer.visible});
  r+=',"link":'+G(function(){return o.itemLink.filePath})+',"lst":'+G(function(){return String(o.itemLink.status)})+',"ppi":'+G(function(){return String(o.effectivePpi)})+',"blend":'+G(function(){return String(o.transparencySettings.blendingSettings.blendMode)});
  if(t=="TextFrame"||t=="EndnoteTextFrame"){r+=',"cols":'+G(function(){return o.textFramePreferences.textColumnCount})+',"gut":'+G(function(){return o.textFramePreferences.textColumnGutter})+',"prev":'+G(function(){return o.previousTextFrame.id})+',"lines":[';
   var ln=[];try{ln=o.lines.everyItem().getElements();}catch(e){}var R=[];
   for(var a=0;a<ln.length;a++)(function(l){var pa=l.paragraphs[0],st=l.index,en=st+l.length;
    var x='{"c":'+q(l.contents)+',"i":'+st+',"pi":'+pa.index+',"ps":'+G(function(){return pa.appliedParagraphStyle.name})+',"j":'+G(function(){return String(pa.justification)})+',"bl":'+G(function(){return l.baseline})+',"x":'+G(function(){return l.horizontalOffset-ox})+',"x2":'+G(function(){return l.endHorizontalOffset-ox})+',"fi":'+G(function(){return pa.firstLineIndent})+',"li":'+G(function(){return pa.leftIndent})+',"seg":'+(function(){var c=l.contents;if(c.indexOf("\t")<0)return "null";var S=[];for(var w=0;w<c.length;w++)if(c.charAt(w)!="\t"&&c.charAt(w)!="\r"&&(w==0||c.charAt(w-1)=="\t"))S.push("["+w+","+G(function(){return l.characters[w].horizontalOffset-ox})+"]");return "["+S.join(",")+"]";})()+',"r":[';
    var tr=[];try{tr=l.textStyleRanges.everyItem().getElements();}catch(e){}var T=[];
    for(var b=0;b<tr.length;b++)(function(z){T.push('['+[Math.max(z.index,st),Math.min(z.index+z.length,en),G(function(){return z.pointSize}),G(function(){return z.leading==Leading.AUTO?0:z.leading}),G(function(){return z.fontStyle}),G(function(){return z.tracking}),G(function(){return z.fillColor.name}),G(function(){return z.fillTint}),G(function(){return String(z.position)}),G(function(){return z.skew}),G(function(){return String(z.capitalization)}),G(function(){return z.appliedLanguage.name}),G(function(){return z.otfStylisticSets}),G(function(){return z.horizontalScale}),G(function(){return z.baselineShift})]+']');})(tr[b]);
    R.push(x+T+']}');})(ln[a]);
   r+=R+']';}
  IT.push(r+'}');
 })(A[i][0],A[i][1]);
 J.push('{"page":'+q(pg.name)+',"items":['+IT.join(",")+']}');})();
}}finally{app.scriptPreferences.measurementUnit=old;}
var f=File("/private/tmp/claude-501/s/600899672542/scratchpad/rest.json");f.encoding="UTF-8";f.open("w");f.write("["+J.join(",\n")+"]");f.close();return J.length;
})();
